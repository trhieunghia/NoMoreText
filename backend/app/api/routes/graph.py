from fastapi import APIRouter, Depends
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.edge_repository import EdgeRepository
from app.repositories.screen_repository import ScreenRepository
from app.schemas.graph import GraphRead, GraphRouteRequest, GraphRouteResponse

router = APIRouter(prefix="/graph", tags=["graph"])


@router.get("", response_model=GraphRead)
def get_graph(project_id: str, db: Session = Depends(get_db)) -> GraphRead:
    screen_repo = ScreenRepository(db)
    edge_repo = EdgeRepository(db)
    return GraphRead(
        project_id=project_id,
        nodes=screen_repo.list_by_project(project_id, limit=1000),
        edges=edge_repo.list_by_project(project_id, limit=2000),
    )


@router.post("/route", response_model=GraphRouteResponse)
def find_route(payload: GraphRouteRequest, db: Session = Depends(get_db)) -> GraphRouteResponse:
    return GraphRouteResponse(steps=[])
