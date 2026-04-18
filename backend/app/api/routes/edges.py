from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.edge_repository import EdgeRepository
from app.schemas.edge import EdgeRead, EdgeUpdate

router = APIRouter(prefix="/edges", tags=["edges"])


@router.get("", response_model=list[EdgeRead])
def list_edges(project_id: str, db: Session = Depends(get_db)) -> list[EdgeRead]:
    repo = EdgeRepository(db)
    return repo.list_by_project(project_id)


@router.get("/{edge_id}", response_model=EdgeRead)
def get_edge(edge_id: str, db: Session = Depends(get_db)) -> EdgeRead:
    repo = EdgeRepository(db)
    edge = repo.get(edge_id)
    if edge is None:
        raise HTTPException(status_code=404, detail=f"Edge not found: {edge_id}")
    return edge


@router.patch("/{edge_id}", response_model=EdgeRead)
def update_edge(edge_id: str, payload: EdgeUpdate, db: Session = Depends(get_db)) -> EdgeRead:
    repo = EdgeRepository(db)
    edge = repo.update(edge_id, **payload.model_dump(exclude_unset=True))
    if edge is None:
        raise HTTPException(status_code=404, detail=f"Edge not found: {edge_id}")
    return edge


@router.delete("/{edge_id}")
def delete_edge(edge_id: str, db: Session = Depends(get_db)) -> dict[str, bool]:
    repo = EdgeRepository(db)
    deleted = repo.delete(edge_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Edge not found: {edge_id}")
    return {"deleted": True}
