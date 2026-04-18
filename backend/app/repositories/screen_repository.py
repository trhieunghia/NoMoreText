from sqlalchemy import select
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.db.models.screen import Screen
from app.repositories.base import BaseRepository
from app.repositories.view_repository import ViewRepository


class ScreenRepository(BaseRepository[Screen]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Screen)

    def list_by_project(self, project_id: str, limit: int = 200, offset: int = 0) -> list[Screen]:
        stmt = select(Screen).where(Screen.project_id == project_id).limit(limit).offset(offset)
        return list(self.db.scalars(stmt).all())

    def get_by_project_and_class(self, project_id: str, class_name: str) -> Screen | None:
        stmt = select(Screen).where(Screen.project_id == project_id, Screen.class_name == class_name)
        return self.db.scalars(stmt).first()

    def list_views(self, screen_id: str) -> list:
        return ViewRepository(self.db).list_by_screen(screen_id)

    def delete_by_project(self, project_id: str) -> None:
        self.db.execute(delete(Screen).where(Screen.project_id == project_id))
        self.db.commit()
