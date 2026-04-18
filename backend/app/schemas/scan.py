from app.schemas.common import ORMModel


class ScanResponse(ORMModel):
    project_id: str
    scan_id: str
    status: str
    file_count: int
    screen_count: int
    edge_count: int

