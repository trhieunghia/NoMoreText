from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET


ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


class ManifestParser:
    def parse(self, manifest_path: Path) -> dict:
        root = ET.parse(manifest_path).getroot()
        package_name = root.attrib.get("package")
        activities: list[dict] = []
        launcher_activity: str | None = None

        for activity in root.findall(".//activity") + root.findall(".//activity-alias"):
            name = activity.attrib.get(f"{ANDROID_NS}name")
            if not name:
                continue
            entry = {
                "name": name,
                "exported": activity.attrib.get(f"{ANDROID_NS}exported") == "true",
            }
            activities.append(entry)

            for intent_filter in activity.findall("intent-filter"):
                has_main = any(action.attrib.get(f"{ANDROID_NS}name") == "android.intent.action.MAIN" for action in intent_filter.findall("action"))
                has_launcher = any(category.attrib.get(f"{ANDROID_NS}name") == "android.intent.category.LAUNCHER" for category in intent_filter.findall("category"))
                if has_main and has_launcher:
                    launcher_activity = name

        return {
            "package_name": package_name,
            "activities": activities,
            "launcher_activity": launcher_activity,
        }

