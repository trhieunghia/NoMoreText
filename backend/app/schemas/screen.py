from app.schemas.common import IDSchema, ORMModel


class ScreenRead(IDSchema):
    project_id: str
    scan_id: str | None = None
    type: str
    name: str
    class_name: str
    module_name: str | None = None
    file_path: str
    layout_path: str | None = None
    navigation_graph_path: str | None = None
    description: str | None = None
    short_label: str | None = None
    confidence: float
    entry_point: bool
    is_launcher: bool
    has_screenshot: bool
    screenshot_status: str
    status: str
    metadata_json: str | None = None


class ScreenUpdate(ORMModel):
    description: str | None = None
    short_label: str | None = None
    confidence: float | None = None
