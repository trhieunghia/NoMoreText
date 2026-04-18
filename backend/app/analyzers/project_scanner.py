from __future__ import annotations

import json
from pathlib import Path

from app.analyzers.file_indexer import FileIndexer
from app.analyzers.manifest_parser import ManifestParser
from app.analyzers.models import ActionCandidate, FileRecord, ScanResult, ScreenCandidate
from app.analyzers.graph_builder import GraphBuilder
from app.analyzers.navigation_parser import NavigationParser
from app.analyzers.source_parser import SourceParser
from app.analyzers.xml_layout_parser import XmlLayoutParser


class ProjectScanner:
    def __init__(self) -> None:
        self.file_indexer = FileIndexer()
        self.manifest_parser = ManifestParser()
        self.source_parser = SourceParser()
        self.layout_parser = XmlLayoutParser()
        self.navigation_parser = NavigationParser()
        self.graph_builder = GraphBuilder()

    def scan(self, root_path: str | Path) -> ScanResult:
        root = Path(root_path)
        files = self.file_indexer.index(root)

        package_name = None
        launcher_activity = None
        source_screens: list[ScreenCandidate] = []
        source_actions: list[ActionCandidate] = []
        layout_views: dict[str, list] = {}
        nav_graphs: list[tuple[Path, dict]] = []

        manifest_file = self._find_manifest(root)
        if manifest_file:
            manifest = self.manifest_parser.parse(manifest_file)
            package_name = manifest.get("package_name")
            launcher_activity = manifest.get("launcher_activity")

        for file_record in files:
            path = Path(file_record.path)
            if file_record.file_type in {"kotlin", "java"}:
                screens, actions = self.source_parser.parse(path, package_name)
                source_screens.extend(screens)
                source_actions.extend(actions)
            elif file_record.file_type == "layout":
                layout_views[path.name] = self.layout_parser.parse(path)
            elif file_record.file_type == "navigation":
                nav_graphs.append((path, self.navigation_parser.parse(path)))

        screens = self._attach_layout_views(source_screens, layout_views)
        self._attach_navigation_graphs(screens, nav_graphs, source_actions)
        self._mark_launcher(screens, launcher_activity)
        self._attach_screen_metadata(screens)
        screens, source_actions = self.graph_builder.build(screens, source_actions)
        return ScanResult(
            package_name=package_name,
            launcher_activity=launcher_activity,
            files=files,
            screens=screens,
            actions=source_actions,
        )

    def _find_manifest(self, root: Path) -> Path | None:
        candidates = list(root.rglob("AndroidManifest.xml"))
        return candidates[0] if candidates else None

    def _attach_layout_views(self, screens: list[ScreenCandidate], layout_views: dict[str, list]) -> list[ScreenCandidate]:
        for screen in screens:
            if not screen.layout_path:
                continue
            layout_key = self._resolve_layout_key(screen.layout_path)
            views = layout_views.get(layout_key, [])
            screen.views = views
        return screens

    def _resolve_layout_key(self, layout_path: str) -> str:
        return Path(layout_path).name

    def _mark_launcher(self, screens: list[ScreenCandidate], launcher_activity: str | None) -> None:
        if not launcher_activity:
            return
        launcher_simple = launcher_activity.split(".")[-1]
        for screen in screens:
            if screen.name == launcher_simple or screen.class_name.endswith(launcher_simple):
                screen.is_launcher = True
                screen.entry_point = True
                screen.confidence = max(screen.confidence, 0.95)

    def _attach_screen_metadata(self, screens: list[ScreenCandidate]) -> None:
        for screen in screens:
            metadata = {
                "tags": self._derive_screen_tags(screen),
                "source_type": screen.type,
                "has_layout": bool(screen.layout_path),
                "has_views": bool(screen.views),
                "has_navigation_graph": bool(screen.navigation_graph_path),
            }
            screen.metadata_json = json.dumps(metadata)

    def _attach_navigation_graphs(
        self,
        screens: list[ScreenCandidate],
        nav_graphs: list[tuple[Path, dict]],
        source_actions: list[ActionCandidate],
    ) -> None:
        screen_index = self._screen_index(screens)
        for nav_path, nav in nav_graphs:
            for destination in nav.get("destinations", []):
                destination_name = destination.get("name")
                target_screen = self._match_screen(screen_index, destination_name)
                if target_screen is not None:
                    target_screen.navigation_graph_path = str(nav_path)
                    target_screen.confidence = max(target_screen.confidence, 0.78)
                    if nav.get("start_destination") and destination.get("id") == nav.get("start_destination"):
                        target_screen.entry_point = True

            for action in nav.get("actions", []):
                from_name = action.get("from_name")
                target_id = action.get("destination")
                if not from_name or not target_id:
                    continue
                target_screen = self._match_screen(screen_index, target_id)
                source_actions.append(
                    ActionCandidate(
                        from_class=from_name,
                        trigger_type="navigate",
                        trigger_selector=action.get("id") or target_id,
                        trigger_label=action.get("label") or target_id,
                        to_class=target_screen.class_name if target_screen else target_id,
                        description=f"Navigate from {from_name} to {target_id}",
                        confidence=0.78 if target_screen else 0.55,
                        metadata_json=json.dumps({"nav_path": str(nav_path)}),
                    )
                )

    def _screen_index(self, screens: list[ScreenCandidate]) -> dict[str, ScreenCandidate]:
        index: dict[str, ScreenCandidate] = {}
        for screen in screens:
            index[screen.name] = screen
            index[screen.class_name] = screen
            index[screen.class_name.split(".")[-1]] = screen
        return index

    def _match_screen(self, index: dict[str, ScreenCandidate], name: str | None) -> ScreenCandidate | None:
        if not name:
            return None
        simple = name.split(".")[-1]
        direct = index.get(name) or index.get(simple)
        if direct is not None:
            return direct

        normalized = self._normalize_nav_key(name)
        for screen in index.values():
            if self._normalize_nav_key(screen.name) == normalized:
                return screen
            if self._normalize_nav_key(screen.class_name) == normalized:
                return screen
        return None

    def _normalize_nav_key(self, value: str) -> str:
        lowered = value.split(".")[-1].lower()
        for prefix in ("fragment_", "activity_", "dialog_", "screen_", "page_"):
            if lowered.startswith(prefix):
                lowered = lowered[len(prefix) :]
        for suffix in ("fragment", "activity", "dialog", "screen", "page"):
            if lowered.endswith(suffix):
                lowered = lowered[: -len(suffix)]
        return lowered.replace("_", "")

    def _derive_screen_tags(self, screen: ScreenCandidate) -> list[str]:
        tags = {screen.type}
        if screen.is_launcher:
            tags.add("launcher")
        if screen.entry_point:
            tags.add("entry-point")
        if screen.layout_path:
            tags.add("layout-bound")
        if screen.views:
            tags.add("has-views")
        if screen.navigation_graph_path:
            tags.add("navigation-graph")
        if screen.layout_path and screen.layout_path.endswith(".xml"):
            tags.add("xml-layout")
        if "compose" in screen.file_path.lower():
            tags.add("compose")
        return sorted(tags)
