from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.screen_repository import ScreenRepository
from app.schemas.screen import ScreenRead, ScreenUpdate
from app.schemas.view import ViewRead

router = APIRouter(prefix="/screens", tags=["screens"])


@router.get("", response_model=list[ScreenRead])
def list_screens(project_id: str | None = None, db: Session = Depends(get_db)) -> list[ScreenRead]:
    repo = ScreenRepository(db)
    if project_id is None:
        return repo.list(limit=500)
    return repo.list_by_project(project_id, limit=1000)


@router.get("/{screen_id}", response_model=ScreenRead)
def get_screen(screen_id: str, db: Session = Depends(get_db)) -> ScreenRead:
    repo = ScreenRepository(db)
    screen = repo.get(screen_id)
    if screen is None:
        raise HTTPException(status_code=404, detail=f"Screen not found: {screen_id}")
    return screen


@router.get("/{screen_id}/views", response_model=list[ViewRead])
def list_screen_views(screen_id: str, db: Session = Depends(get_db)) -> list[ViewRead]:
    repo = ScreenRepository(db)
    return repo.list_views(screen_id)


@router.patch("/{screen_id}", response_model=ScreenRead)
def update_screen(screen_id: str, payload: ScreenUpdate, db: Session = Depends(get_db)) -> ScreenRead:
    repo = ScreenRepository(db)
    screen = repo.update(screen_id, **payload.model_dump(exclude_unset=True))
    if screen is None:
        raise HTTPException(status_code=404, detail=f"Screen not found: {screen_id}")
    return screen


@router.delete("/{screen_id}")
def delete_screen(screen_id: str, db: Session = Depends(get_db)) -> dict[str, bool]:
    repo = ScreenRepository(db)
    deleted = repo.delete(screen_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Screen not found: {screen_id}")
    return {"deleted": True}
