from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET

from app.analyzers.models import ViewCandidate
from app.analyzers.utils import xml_local_name


ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


class XmlLayoutParser:
    def parse(self, layout_path: Path) -> list[ViewCandidate]:
        try:
            root = ET.parse(layout_path).getroot()
        except ET.ParseError:
            return []

        views: list[ViewCandidate] = []
        for element in root.iter():
            tag = xml_local_name(element.tag)
            resource_id = element.attrib.get(f"{ANDROID_NS}id")
            if resource_id:
                resource_id = resource_id.split("/", 1)[-1]

            text = element.attrib.get(f"{ANDROID_NS}text")
            hint = element.attrib.get(f"{ANDROID_NS}hint")
            content_desc = element.attrib.get(f"{ANDROID_NS}contentDescription")
            clickable = element.attrib.get(f"{ANDROID_NS}clickable") == "true"
            long_clickable = element.attrib.get(f"{ANDROID_NS}longClickable") == "true"
            enabled = element.attrib.get(f"{ANDROID_NS}enabled", "true") == "true"
            focusable = element.attrib.get(f"{ANDROID_NS}focusable") == "true"
            inputable = tag in {"EditText", "TextInputEditText"}

            if tag in {"LinearLayout", "ConstraintLayout", "FrameLayout", "RelativeLayout", "ScrollView", "androidx.constraintlayout.widget.ConstraintLayout"}:
                continue

            views.append(
                ViewCandidate(
                    view_type=tag,
                    resource_id=resource_id,
                    text=text,
                    hint=hint,
                    content_description=content_desc,
                    clickable=clickable,
                    long_clickable=long_clickable,
                    inputable=inputable,
                    focusable=focusable,
                    enabled=enabled,
                    visibility=element.attrib.get(f"{ANDROID_NS}visibility"),
                    selector_priority=1 if clickable or inputable else 0,
                )
            )
        return views

