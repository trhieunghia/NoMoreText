from app.schemas.common import IDSchema


class ViewRead(IDSchema):
    screen_id: str
    view_type: str
    resource_id: str | None = None
    text: str | None = None
    hint: str | None = None
    content_description: str | None = None
    clickable: bool
    long_clickable: bool
    swipeable: bool
    inputable: bool
    focusable: bool
    enabled: bool
    visibility: str | None = None
    behavior_summary: str | None = None
    source_file_path: str | None = None
    source_line_start: int | None = None
    source_line_end: int | None = None
    selector_priority: int

