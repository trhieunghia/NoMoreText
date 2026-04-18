from __future__ import annotations

import json
from ast import literal_eval
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.analyzers.project_scanner import ProjectScanner
from app.core.config import settings
from app.db.models.flow_run import FlowRun
from app.db.models.graph_snapshot import GraphSnapshot
from app.db.models.project_scan import ProjectScan
from app.db.models.screen import Screen
from app.db.models.source_file import SourceFile
from app.db.models.view_component import ViewComponent
from app.db.models.action_edge import ActionEdge
from app.repositories.edge_repository import EdgeRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.screen_repository import ScreenRepository
from app.repositories.source_file_repository import SourceFileRepository
from app.repositories.view_repository import ViewRepository
from app.repositories.project_scan_repository import ProjectScanRepository

class ScanService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def scan_project(self, project_id: str) -> dict[str, object]:
        project_repo = ProjectRepository(self.db)
        screen_repo = ScreenRepository(self.db)
        edge_repo = EdgeRepository(self.db)
        source_repo = SourceFileRepository(self.db)
        project = project_repo.get(project_id)
        if project is None:
            raise ValueError(f"Project not found: {project_id}")

        scan = ProjectScan(
            project_id=project_id,
            scan_type="full",
            status="running",
            started_at=datetime.now(timezone.utc),
        )
        self.db.add(scan)
        self.db.commit()
        self.db.refresh(scan)

        try:
            source_repo.delete_by_project(project_id)
            edge_repo.delete_by_project(project_id)
            screen_repo.delete_by_project(project_id)

            scanner = ProjectScanner()
            result = scanner.scan(project.root_path)

            source_models = [
                SourceFile(
                    project_id=project_id,
                    file_path=file_record.path,
                    file_type=file_record.file_type,
                    hash=file_record.hash,
                    size_bytes=file_record.size_bytes,
                    last_modified_at=None,
                    parsed_at=datetime.now(timezone.utc),
                    parse_status="parsed",
                )
                for file_record in result.files
            ]
            self.db.add_all(source_models)
            self.db.commit()

            screen_models: list[Screen] = []
            screen_index: dict[str, str] = {}
            for candidate in result.screens:
                screen = Screen(
                    project_id=project_id,
                    scan_id=scan.id,
                    type=candidate.type,
                    name=candidate.name,
                    class_name=candidate.class_name,
                    module_name=candidate.module_name,
                    file_path=candidate.file_path,
                    layout_path=candidate.layout_path,
                    navigation_graph_path=candidate.navigation_graph_path,
                    description=candidate.description
                    or f"{candidate.type.title()} screen: {candidate.name}",
                    short_label=candidate.short_label or candidate.name,
                    confidence=candidate.confidence,
                    entry_point=candidate.entry_point,
                    is_launcher=candidate.is_launcher,
                    has_screenshot=False,
                    screenshot_status="pending",
                    status="active",
                    source_ref_json=candidate.source_ref_json,
                    metadata_json=self._build_screen_metadata_json(candidate),
                )
                self.db.add(screen)
                self.db.flush()
                screen_models.append(screen)
                screen_index[candidate.name] = screen.id
                screen_index[candidate.class_name] = screen.id
                screen_index[candidate.class_name.split(".")[-1]] = screen.id

                view_models = [
                    ViewComponent(
                        screen_id=screen.id,
                        view_type=view.view_type,
                        resource_id=view.resource_id,
                        text=view.text,
                        hint=view.hint,
                        content_description=view.content_description,
                        clickable=view.clickable,
                        long_clickable=view.long_clickable,
                        swipeable=view.swipeable,
                        inputable=view.inputable,
                        focusable=view.focusable,
                        enabled=view.enabled,
                        visibility=view.visibility,
                        behavior_summary=view.behavior_summary
                        or ("Clickable view" if view.clickable else "Static view"),
                        source_file_path=view.source_file_path,
                        source_line_start=view.source_line_start,
                        source_line_end=view.source_line_end,
                        selector_priority=view.selector_priority,
                        metadata_json=view.metadata_json,
                    )
                    for view in candidate.views
                ]
                if view_models:
                    self.db.add_all(view_models)

            self.db.commit()

            edge_models: list[ActionEdge] = []
            for action in result.actions:
                from_screen_id = screen_index.get(action.from_class) or screen_index.get(action.from_class.split(".")[-1])
                to_screen_id = None
                if action.to_class:
                    to_screen_id = (
                        screen_index.get(action.to_class)
                        or screen_index.get(action.to_class.split(".")[-1])
                    )

                if from_screen_id is None:
                    continue

                edge_models.append(
                    ActionEdge(
                        project_id=project_id,
                        from_screen_id=from_screen_id,
                        to_screen_id=to_screen_id,
                        trigger_type=action.trigger_type,
                        trigger_selector=action.trigger_selector,
                        trigger_label=action.trigger_label,
                        description=action.description,
                        confidence=action.confidence,
                        is_verified=False,
                        source_file_path=action.source_file_path,
                        source_line_start=action.source_line_start,
                        source_line_end=action.source_line_end,
                        metadata_json=action.metadata_json,
                    )
                )

            if edge_models:
                self.db.add_all(edge_models)
                self.db.commit()

            summary = {
                "project_id": project_id,
                "scan_id": scan.id,
                "file_count": len(result.files),
                "screen_count": len(screen_models),
                "edge_count": len(edge_models),
                "package_name": result.package_name,
                "launcher_activity": result.launcher_activity,
            }

            runtime_dir = Path(settings.runtime_dir) / "projects" / project_id / "scans"
            runtime_dir.mkdir(parents=True, exist_ok=True)
            summary_path = runtime_dir / f"{scan.id}.json"
            summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

            self.db.add(
                GraphSnapshot(
                    project_id=project_id,
                    scan_id=scan.id,
                    version=self._next_graph_version(project_id),
                    graph_json_path=str(summary_path),
                    node_count=len(screen_models),
                    edge_count=len(edge_models),
                )
            )

            scan.status = "success"
            scan.finished_at = datetime.now(timezone.utc)
            scan.summary_json_path = str(summary_path)
            scan.source_hash = self._build_source_hash(result.files)
            project.package_name = result.package_name or project.package_name
            project.last_scan_at = datetime.now(timezone.utc)
            self.db.commit()
            self.db.refresh(scan)
            return summary | {"status": scan.status}
        except Exception as exc:
            scan.status = "failed"
            scan.error_message = str(exc)
            scan.finished_at = datetime.now(timezone.utc)
            project.last_scan_at = datetime.now(timezone.utc)
            self.db.commit()
            raise

    def _build_source_hash(self, files) -> str:
        import hashlib

        digest = hashlib.sha256()
        for file_record in sorted(files, key=lambda item: item.path):
            digest.update(file_record.hash.encode("utf-8"))
        return digest.hexdigest()

    def _next_graph_version(self, project_id: str) -> int:
        stmt = select(func.max(GraphSnapshot.version)).where(GraphSnapshot.project_id == project_id)
        current = self.db.scalar(stmt)
        return int(current or 0) + 1

    def _build_screen_metadata_json(self, candidate) -> str | None:
        metadata: dict[str, object] = {}

        if candidate.metadata_json:
            parsed = self._parse_metadata_json(candidate.metadata_json)
            if isinstance(parsed, dict):
                metadata.update(parsed)
            else:
                metadata["source_metadata"] = parsed

        metadata["tags"] = self._derive_screen_tags(candidate)
        metadata["source_type"] = candidate.type
        if candidate.layout_path:
            metadata["has_layout"] = True
        if candidate.views:
            metadata["has_views"] = True

        return json.dumps(metadata, ensure_ascii=False)

    def _derive_screen_tags(self, candidate) -> list[str]:
        tags = {candidate.type}
        if candidate.is_launcher:
            tags.add("launcher")
        if candidate.entry_point:
            tags.add("entry-point")
        if candidate.layout_path:
            tags.add("layout-bound")
        if candidate.navigation_graph_path:
            tags.add("navigation-graph")
        if candidate.views:
            tags.add("has-views")
        if candidate.layout_path and candidate.layout_path.endswith(".xml"):
            tags.add("xml-layout")
        if "compose" in candidate.file_path.lower():
            tags.add("compose")
        return sorted(tags)

    def _parse_metadata_json(self, value: str) -> object:
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            try:
                return literal_eval(value)
            except (ValueError, SyntaxError):
                return value
