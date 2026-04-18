from app.schemas.common import IDSchema
from app.schemas.common import ORMModel


class EdgeRead(IDSchema):
    project_id: str
    from_screen_id: str
    to_screen_id: str | None = None
    trigger_type: str
    trigger_selector: str | None = None
    trigger_label: str | None = None
    description: str | None = None
    confidence: float
    is_verified: bool
    source_file_path: str | None = None
    source_line_start: int | None = None
    source_line_end: int | None = None


class EdgeUpdate(ORMModel):
    to_screen_id: str | None = None
    trigger_type: str | None = None
    trigger_selector: str | None = None
    trigger_label: str | None = None
    description: str | None = None
    confidence: float | None = None
    is_verified: bool | None = None
