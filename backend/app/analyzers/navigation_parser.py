from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET


ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
APP_NS = "{http://schemas.android.com/apk/res-auto}"


class NavigationParser:
    def parse(self, navigation_path: Path) -> dict:
        try:
            root = ET.parse(navigation_path).getroot()
        except ET.ParseError:
            return {"destinations": [], "actions": [], "start_destination": None}

        destinations: list[dict] = []
        actions: list[dict] = []
        destination_by_id: dict[str, dict] = {}

        start_destination = root.attrib.get(f"{APP_NS}startDestination") or root.attrib.get("startDestination")
        if start_destination:
            start_destination = _strip_resource_prefix(start_destination)

        for child in root:
            tag = child.tag.split("}", 1)[-1]
            if tag in {"fragment", "activity", "dialog"}:
                destination_id = _strip_resource_prefix(_get_attr(child, "id"))
                destination_name = _get_attr(child, "name")
                destination = {
                    "id": destination_id,
                    "name": destination_name,
                    "label": _get_attr(child, "label"),
                }
                destinations.append(destination)
                if destination_id:
                    destination_by_id[destination_id] = destination

                for action in child.findall("action"):
                    actions.append(
                        {
                            "id": _strip_resource_prefix(_get_attr(action, "id")),
                            "from_id": destination_id,
                            "from_name": destination_name,
                            "destination": _strip_resource_prefix(_get_attr(action, "destination")),
                            "label": _get_attr(action, "label"),
                        }
                    )

        return {"destinations": destinations, "actions": actions, "start_destination": start_destination}


def _strip_resource_prefix(value: str | None) -> str | None:
    if value is None:
        return None
    return value.split("/", 1)[-1] if "/" in value else value


def _get_attr(element: ET.Element, local_name: str) -> str | None:
    for key, value in element.attrib.items():
        if key == local_name or key.endswith(f"}}{local_name}"):
            return value
    return None
