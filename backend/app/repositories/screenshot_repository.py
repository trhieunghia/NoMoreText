from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.screenshot import Screenshot
from app.repositories.base import BaseRepository


class ScreenshotRepository(BaseRepository[Screenshot]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Screenshot)

    def list_by_screen(self, screen_id: str) -> list[Screenshot]:
        stmt = select(Screenshot).where(Screenshot.screen_id == screen_id)
        return list(self.db.scalars(stmt).all())

    def list_by_run(self, flow_run_id: str) -> list[Screenshot]:
        stmt = select(Screenshot).where(Screenshot.flow_run_id == flow_run_id)
        return list(self.db.scalars(stmt).all())
