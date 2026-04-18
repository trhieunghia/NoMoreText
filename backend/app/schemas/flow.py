from app.schemas.common import ORMModel


class FlowGenerateRequest(ORMModel):
    project_id: str
    flow_type: str
    screen_ids: list[str] = []


class FlowGenerateResponse(ORMModel):
    run_id: str
    yaml_path: str | None = None

