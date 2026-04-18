from __future__ import annotations

from collections import defaultdict

from app.analyzers.models import ActionCandidate, ScreenCandidate


class GraphBuilder:
    def build(self, screens: list[ScreenCandidate], actions: list[ActionCandidate]) -> tuple[list[ScreenCandidate], list[ActionCandidate]]:
        by_simple_name = {screen.name: screen for screen in screens}
        by_class_name = {screen.class_name.split(".")[-1]: screen for screen in screens}

        for action in actions:
            if action.to_class and action.to_class in by_simple_name:
                continue
            if action.to_class and action.to_class in by_class_name:
                continue

        for screen in screens:
            if screen.type == "activity" and screen.name.lower().endswith("activity"):
                if not screen.entry_point:
                    screen.entry_point = False

        return screens, actions

