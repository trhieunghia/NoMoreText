from sqlalchemy import select
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.db.models.view_component import ViewComponent
from app.repositories.base import BaseRepository


class ViewRepository(BaseRepository[ViewComponent]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, ViewComponent)

    def list_by_screen(self, screen_id: str) -> list[ViewComponent]:
        stmt = select(ViewComponent).where(ViewComponent.screen_id == screen_id)
        return list(self.db.scalars(stmt).all())

    def delete_by_screen_ids(self, screen_ids: list[str]) -> None:
        if not screen_ids:
            return
        self.db.execute(delete(ViewComponent).where(ViewComponent.screen_id.in_(screen_ids)))
        self.db.commit()
