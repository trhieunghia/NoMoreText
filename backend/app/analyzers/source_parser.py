from __future__ import annotations

import re
from pathlib import Path

from app.analyzers.models import ActionCandidate, ScreenCandidate
from app.analyzers.utils import snake_case_from_camel


CLASS_RE = re.compile(r"\bclass\s+(\w+)\s*(?::\s*([^\{]+)|extends\s+([^\{]+))?")
SET_CONTENT_VIEW_RE = re.compile(r"setContentView\s*\(\s*R\.layout\.([A-Za-z0-9_]+)\s*\)")
INFLATE_LAYOUT_RE = re.compile(r"inflate\s*\(\s*R\.layout\.([A-Za-z0-9_]+)\s*[,)]")
VIEW_BINDING_RE = re.compile(r"(\w+)Binding")
NAVIGATE_RE = re.compile(r"navigate\s*\(\s*R\.(?:id|navigation)\.([A-Za-z0-9_]+)\s*\)")
START_ACTIVITY_RE = re.compile(r"startActivity\s*\(\s*Intent\([^\)]*?([A-Z][A-Za-z0-9_]+)\s*::class\.java")
COMPOSABLE_RE = re.compile(r"@Composable\s+fun\s+(\w+)\s*\(")
CLICKABLE_RE = re.compile(r"Modifier\.clickable")
KOTLIN_CLICK_LISTENER_RE = re.compile(
    r"(?P<selector>[A-Za-z0-9_\.]+)\.setOnClickListener\s*\{\s*(?P<body>.*?)\n\s*\}",
    re.S,
)
KOTLIN_LONG_CLICK_LISTENER_RE = re.compile(
    r"(?P<selector>[A-Za-z0-9_\.]+)\.setOnLongClickListener\s*\{\s*(?P<body>.*?)\n\s*\}",
    re.S,
)
FRAGMENT_REPLACE_RE = re.compile(
    r"(?:replace|add)\s*\(\s*[^,]+,\s*([A-Z][A-Za-z0-9_]+)\s*\(\s*\)\s*\)"
)
FRAGMENT_SHOW_RE = re.compile(r"\b([A-Z][A-Za-z0-9_]+DialogFragment)\s*\(\s*\)\.show\(")
COMPOSE_NAV_ROUTE_RE = re.compile(r"navigate\s*\(\s*\"([^\"]+)\"\s*\)")


def _class_kind(superclass: str | None) -> str | None:
    if not superclass:
        return None
    lowered = superclass.lower()
    if "activity" in lowered:
        return "activity"
    if "fragment" in lowered:
        return "fragment"
    if "dialog" in lowered:
        return "dialog"
    return None


class SourceParser:
    def parse(self, file_path: Path, package_name: str | None = None) -> tuple[list[ScreenCandidate], list[ActionCandidate]]:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        screens: list[ScreenCandidate] = []
        actions: list[ActionCandidate] = []

        if file_path.suffix.lower() == ".kt":
            screens.extend(self._parse_kotlin(file_path, text, package_name))
            actions.extend(self._parse_kotlin_actions(file_path, text))
        elif file_path.suffix.lower() == ".java":
            screens.extend(self._parse_java(file_path, text, package_name))
            actions.extend(self._parse_java_actions(file_path, text))

        return screens, self._dedupe_actions(actions)

    def _parse_kotlin(self, file_path: Path, text: str, package_name: str | None) -> list[ScreenCandidate]:
        screens: list[ScreenCandidate] = []
        for match in CLASS_RE.finditer(text):
            class_name = match.group(1)
            superclass = match.group(2) or match.group(3)
            kind = _class_kind(superclass)
            if kind is None:
                continue

            layout_path = self._infer_layout_path(file_path, class_name, text)
            screen = ScreenCandidate(
                type=kind,
                name=class_name,
                class_name=self._class_name_with_package(package_name, file_path, class_name),
                file_path=str(file_path),
                layout_path=layout_path,
                confidence=0.7,
            )
            if "Activity" in class_name:
                screen.entry_point = False
            screens.append(screen)

        composable_screens = self._parse_compose_screens(file_path, text, package_name)
        screens.extend(composable_screens)
        return screens

    def _parse_java(self, file_path: Path, text: str, package_name: str | None) -> list[ScreenCandidate]:
        screens: list[ScreenCandidate] = []
        for match in re.finditer(r"\bclass\s+(\w+)\s+extends\s+([A-Za-z0-9_\.]+)", text):
            class_name = match.group(1)
            superclass = match.group(2)
            kind = _class_kind(superclass)
            if kind is None:
                continue
            screen = ScreenCandidate(
                type=kind,
                name=class_name,
                class_name=self._class_name_with_package(package_name, file_path, class_name),
                file_path=str(file_path),
                layout_path=self._infer_layout_path(file_path, class_name, text),
                confidence=0.7,
            )
            screens.append(screen)
        return screens

    def _parse_compose_screens(self, file_path: Path, text: str, package_name: str | None) -> list[ScreenCandidate]:
        if "@Composable" not in text and "setContent(" not in text and "NavHost" not in text:
            return []

        screens: list[ScreenCandidate] = []
        for match in COMPOSABLE_RE.finditer(text):
            class_name = match.group(1)
            screen = ScreenCandidate(
                type="compose",
                name=class_name,
                class_name=self._class_name_with_package(package_name, file_path, class_name),
                file_path=str(file_path),
                confidence=0.6,
                layout_path=None,
            )
            screens.append(screen)
        return screens

    def _parse_kotlin_actions(self, file_path: Path, text: str) -> list[ActionCandidate]:
        actions: list[ActionCandidate] = []
        source_class = file_path.stem
        actions.extend(self._parse_click_listener_actions(file_path, text, source_class))
        actions.extend(self._parse_direct_navigation_actions(file_path, text, source_class))
        actions.extend(self._parse_intent_actions(file_path, text, source_class))
        actions.extend(self._parse_fragment_actions(file_path, text, source_class))
        actions.extend(self._parse_compose_actions(file_path, text, source_class))
        return actions

    def _parse_java_actions(self, file_path: Path, text: str) -> list[ActionCandidate]:
        actions: list[ActionCandidate] = []
        source_class = file_path.stem
        actions.extend(self._parse_intent_actions(file_path, text, source_class))
        actions.extend(self._parse_click_listener_actions(file_path, text, source_class))
        return actions

    def _parse_click_listener_actions(self, file_path: Path, text: str, source_class: str) -> list[ActionCandidate]:
        actions: list[ActionCandidate] = []
        for match in KOTLIN_CLICK_LISTENER_RE.finditer(text):
            selector = match.group("selector").split(".")[-1]
            body = match.group("body")
            line = self._line_number(text, match.start())
            action = self._build_action_from_body(file_path, source_class, selector, body, line, trigger_type="click")
            if action:
                actions.append(action)

        for match in KOTLIN_LONG_CLICK_LISTENER_RE.finditer(text):
            selector = match.group("selector").split(".")[-1]
            body = match.group("body")
            line = self._line_number(text, match.start())
            action = self._build_action_from_body(file_path, source_class, selector, body, line, trigger_type="long_click")
            if action:
                actions.append(action)
        return actions

    def _build_action_from_body(
        self,
        file_path: Path,
        source_class: str,
        selector: str | None,
        body: str,
        line: int | None,
        trigger_type: str,
    ) -> ActionCandidate | None:
        nav_match = NAVIGATE_RE.search(body) or COMPOSE_NAV_ROUTE_RE.search(body)
        if nav_match:
            target = nav_match.group(1)
            return ActionCandidate(
                from_class=source_class,
                trigger_type=trigger_type,
                trigger_selector=selector,
                trigger_label=selector,
                to_class=target,
                description=f"Navigate to {target}",
                confidence=0.82,
                source_file_path=str(file_path),
                source_line_start=line,
                source_line_end=line,
            )

        intent_match = START_ACTIVITY_RE.search(body)
        if intent_match:
            target = intent_match.group(1)
            return ActionCandidate(
                from_class=source_class,
                trigger_type=trigger_type,
                trigger_selector=selector,
                trigger_label=selector,
                to_class=target,
                description=f"Open {target} via intent",
                confidence=0.8,
                source_file_path=str(file_path),
                source_line_start=line,
                source_line_end=line,
            )

        fragment_match = FRAGMENT_REPLACE_RE.search(body) or FRAGMENT_SHOW_RE.search(body)
        if fragment_match:
            target = fragment_match.group(1)
            return ActionCandidate(
                from_class=source_class,
                trigger_type=trigger_type,
                trigger_selector=selector,
                trigger_label=selector,
                to_class=target,
                description=f"Open {target}",
                confidence=0.7,
                source_file_path=str(file_path),
                source_line_start=line,
                source_line_end=line,
            )

        if "click" in body.lower() or "show" in body.lower():
            return ActionCandidate(
                from_class=source_class,
                trigger_type=trigger_type,
                trigger_selector=selector,
                trigger_label=selector,
                description="Interactive handler",
                confidence=0.5,
                source_file_path=str(file_path),
                source_line_start=line,
                source_line_end=line,
            )

        return None

    def _parse_direct_navigation_actions(self, file_path: Path, text: str, source_class: str) -> list[ActionCandidate]:
        actions: list[ActionCandidate] = []
        for match in NAVIGATE_RE.finditer(text):
            line = self._line_number(text, match.start())
            actions.append(
                ActionCandidate(
                    from_class=source_class,
                    trigger_type="navigate",
                    trigger_selector=match.group(1),
                    trigger_label=match.group(1),
                    to_class=match.group(1),
                    description=f"Navigate to {match.group(1)}",
                    confidence=0.75,
                    source_file_path=str(file_path),
                    source_line_start=line,
                    source_line_end=line,
                )
            )
        return actions

    def _parse_intent_actions(self, file_path: Path, text: str, source_class: str) -> list[ActionCandidate]:
        actions: list[ActionCandidate] = []
        for match in START_ACTIVITY_RE.finditer(text):
            line = self._line_number(text, match.start())
            actions.append(
                ActionCandidate(
                    from_class=source_class,
                    trigger_type="click",
                    trigger_label=match.group(1),
                    to_class=match.group(1),
                    description=f"Open {match.group(1)} via intent",
                    confidence=0.75,
                    source_file_path=str(file_path),
                    source_line_start=line,
                    source_line_end=line,
                )
            )
        return actions

    def _parse_fragment_actions(self, file_path: Path, text: str, source_class: str) -> list[ActionCandidate]:
        actions: list[ActionCandidate] = []
        for match in FRAGMENT_REPLACE_RE.finditer(text):
            line = self._line_number(text, match.start())
            target = match.group(1)
            actions.append(
                ActionCandidate(
                    from_class=source_class,
                    trigger_type="click",
                    trigger_label=target,
                    to_class=target,
                    description=f"Open {target}",
                    confidence=0.72,
                    source_file_path=str(file_path),
                    source_line_start=line,
                    source_line_end=line,
                )
            )
        for match in FRAGMENT_SHOW_RE.finditer(text):
            line = self._line_number(text, match.start())
            target = match.group(1)
            actions.append(
                ActionCandidate(
                    from_class=source_class,
                    trigger_type="click",
                    trigger_label=target,
                    to_class=target,
                    description=f"Show {target}",
                    confidence=0.68,
                    source_file_path=str(file_path),
                    source_line_start=line,
                    source_line_end=line,
                )
            )
        return actions

    def _parse_compose_actions(self, file_path: Path, text: str, source_class: str) -> list[ActionCandidate]:
        actions: list[ActionCandidate] = []
        if not CLICKABLE_RE.search(text):
            return actions

        for match in COMPOSE_NAV_ROUTE_RE.finditer(text):
            line = self._line_number(text, match.start())
            actions.append(
                ActionCandidate(
                    from_class=source_class,
                    trigger_type="click",
                    trigger_label=match.group(1),
                    trigger_selector=match.group(1),
                    to_class=match.group(1),
                    description=f"Navigate to {match.group(1)}",
                    confidence=0.65,
                    source_file_path=str(file_path),
                    source_line_start=line,
                    source_line_end=line,
                )
            )

        if not actions:
            actions.append(
                ActionCandidate(
                    from_class=source_class,
                    trigger_type="click",
                    trigger_label="Modifier.clickable",
                    description="Compose clickable interaction",
                    confidence=0.5,
                    source_file_path=str(file_path),
                )
            )
        return actions

    def _infer_layout_path(self, file_path: Path, class_name: str, text: str) -> str | None:
        match = SET_CONTENT_VIEW_RE.search(text) or INFLATE_LAYOUT_RE.search(text)
        if match:
            return f"res/layout/{match.group(1)}.xml"

        binding_match = VIEW_BINDING_RE.search(text)
        if binding_match:
            base = snake_case_from_camel(class_name.removesuffix("Activity").removesuffix("Fragment"))
            if not base:
                return None
            if class_name.endswith("Activity"):
                return f"res/layout/activity_{base}.xml"
            if class_name.endswith("Fragment"):
                return f"res/layout/fragment_{base}.xml"

        base = snake_case_from_camel(class_name.removesuffix("Activity").removesuffix("Fragment"))
        if class_name.endswith("Activity"):
            return f"res/layout/activity_{base}.xml"
        if class_name.endswith("Fragment"):
            return f"res/layout/fragment_{base}.xml"
        return None

    def _class_name_with_package(self, package_name: str | None, file_path: Path, class_name: str) -> str:
        if package_name:
            return f"{package_name}.{class_name}"
        return class_name

    def _line_number(self, text: str, index: int) -> int:
        return text.count("\n", 0, index) + 1

    def _dedupe_actions(self, actions: list[ActionCandidate]) -> list[ActionCandidate]:
        seen: dict[tuple, ActionCandidate] = {}
        for action in actions:
            signature = (
                action.from_class,
                action.to_class,
                action.trigger_type,
                action.source_file_path,
            )
            existing = seen.get(signature)
            if existing is None:
                seen[signature] = action
                continue
            if self._action_score(action) > self._action_score(existing):
                seen[signature] = action
        return list(seen.values())

    def _action_score(self, action: ActionCandidate) -> tuple[int, int, int]:
        selector_score = 1 if action.trigger_selector else 0
        label_score = 1 if action.trigger_label else 0
        line_score = 1 if action.source_line_start is not None else 0
        return selector_score, label_score, line_score
