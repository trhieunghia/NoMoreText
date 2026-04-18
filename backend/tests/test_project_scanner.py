from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.analyzers.project_scanner import ProjectScanner  # noqa: E402
from tests.fixtures.android_project import build_sample_android_project  # noqa: E402


class ProjectScannerTests(unittest.TestCase):
    def test_scanner_detects_launcher_activity_and_layout_views(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = build_sample_android_project(Path(tmp))
            result = ProjectScanner().scan(root)

        screen_names = {screen.name for screen in result.screens}
        self.assertIn("MainActivity", screen_names)
        self.assertIn("DetailActivity", screen_names)

        launcher = next(screen for screen in result.screens if screen.name == "MainActivity")
        self.assertTrue(launcher.is_launcher)
        self.assertTrue(launcher.entry_point)
        self.assertEqual(launcher.layout_path, "res/layout/activity_main.xml")
        self.assertGreaterEqual(len(launcher.views), 1)
        self.assertIsNotNone(launcher.metadata_json)
        metadata = json.loads(launcher.metadata_json or "{}")
        self.assertIn("tags", metadata)
        self.assertIn("launcher", metadata["tags"])

    def test_scanner_extracts_click_navigation_edge(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = build_sample_android_project(Path(tmp))
            result = ProjectScanner().scan(root)

        edges = [action for action in result.actions if action.from_class == "MainActivity"]
        self.assertEqual(len(edges), 1)
        edge = edges[0]
        self.assertEqual(edge.to_class, "DetailActivity")
        self.assertEqual(edge.trigger_type, "click")
        self.assertEqual(edge.trigger_selector, "buttonOpen")
        self.assertGreaterEqual(edge.confidence, 0.75)

    def test_scanner_reads_navigation_graph_and_marks_entry_point(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = build_sample_android_project(Path(tmp))
            result = ProjectScanner().scan(root)

        detail = next(screen for screen in result.screens if screen.name == "DetailActivity")
        self.assertEqual(detail.navigation_graph_path, str(root / "app" / "src" / "main" / "res" / "navigation" / "nav_graph.xml"))
        self.assertFalse(detail.entry_point)

        actions = [action for action in result.actions if action.trigger_type == "navigate"]
        self.assertTrue(any(action.trigger_selector == "action_homeFragment_to_detailActivity" for action in actions))
        self.assertTrue(any(action.to_class.endswith("DetailActivity") for action in actions))


if __name__ == "__main__":
    unittest.main()
