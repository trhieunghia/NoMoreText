from app.schemas.common import IDSchema
from app.schemas.common import ORMModel


class FlowRunRead(IDSchema):
    project_id: str
    flow_type: str
    status: str
    name: str | None = None
    yaml_path: str | None = None
    log_path: str | None = None
    error_message: str | None = None


class FlowRunUpdate(ORMModel):
    status: str | None = None
    name: str | None = None
    yaml_path: str | None = None
    log_path: str | None = None
    error_message: str | None = None
