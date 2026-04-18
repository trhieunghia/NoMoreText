from app.schemas.common import ORMModel
from app.schemas.edge import EdgeRead
from app.schemas.screen import ScreenRead


class GraphRouteRequest(ORMModel):
    project_id: str
    from_screen_id: str
    to_screen_id: str


class GraphRouteStep(ORMModel):
    screen_id: str
    action_edge_id: str | None = None
    trigger_type: str | None = None
    description: str | None = None


class GraphRouteResponse(ORMModel):
    steps: list[GraphRouteStep]


class GraphRead(ORMModel):
    project_id: str
    nodes: list[ScreenRead]
    edges: list[EdgeRead]
