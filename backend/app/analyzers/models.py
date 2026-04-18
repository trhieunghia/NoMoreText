from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class FileRecord:
    path: str
    file_type: str
    hash: str
    size_bytes: int


@dataclass
class ViewCandidate:
    view_type: str
    resource_id: str | None = None
    text: str | None = None
    hint: str | None = None
    content_description: str | None = None
    clickable: bool = False
    long_clickable: bool = False
    swipeable: bool = False
    inputable: bool = False
    focusable: bool = False
    enabled: bool = True
    visibility: str | None = None
    source_file_path: str | None = None
    source_line_start: int | None = None
    source_line_end: int | None = None
    selector_priority: int = 0
    behavior_summary: str | None = None
    metadata_json: str | None = None


@dataclass
class ScreenCandidate:
    type: str
    name: str
    class_name: str
    file_path: str
    layout_path: str | None = None
    navigation_graph_path: str | None = None
    module_name: str | None = None
    description: str | None = None
    short_label: str | None = None
    confidence: float = 0.5
    entry_point: bool = False
    is_launcher: bool = False
    metadata_json: str | None = None
    source_ref_json: str | None = None
    views: list[ViewCandidate] = field(default_factory=list)


@dataclass
class ActionCandidate:
    from_class: str
    trigger_type: str
    trigger_selector: str | None = None
    trigger_label: str | None = None
    description: str | None = None
    to_class: str | None = None
    confidence: float = 0.4
    source_file_path: str | None = None
    source_line_start: int | None = None
    source_line_end: int | None = None
    metadata_json: str | None = None


@dataclass
class ScanResult:
    package_name: str | None
    launcher_activity: str | None
    files: list[FileRecord]
    screens: list[ScreenCandidate]
    actions: list[ActionCandidate]
