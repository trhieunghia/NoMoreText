from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.run_repository import RunRepository
from app.schemas.run import FlowRunRead, FlowRunUpdate

router = APIRouter(prefix="/runs", tags=["runs"])


@router.get("/{run_id}", response_model=FlowRunRead)
def get_run(run_id: str, db: Session = Depends(get_db)) -> FlowRunRead:
    repo = RunRepository(db)
    run = repo.get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail=f"Run not found: {run_id}")
    return run


@router.get("", response_model=list[FlowRunRead])
def list_runs(project_id: str, db: Session = Depends(get_db)) -> list[FlowRunRead]:
    repo = RunRepository(db)
    return repo.list_by_project(project_id)


@router.patch("/{run_id}", response_model=FlowRunRead)
def update_run(run_id: str, payload: FlowRunUpdate, db: Session = Depends(get_db)) -> FlowRunRead:
    repo = RunRepository(db)
    run = repo.update(run_id, **payload.model_dump(exclude_unset=True))
    if run is None:
        raise HTTPException(status_code=404, detail=f"Run not found: {run_id}")
    return run
