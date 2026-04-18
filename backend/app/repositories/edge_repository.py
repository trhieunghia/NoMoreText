from sqlalchemy import select
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.db.models.action_edge import ActionEdge
from app.repositories.base import BaseRepository


class EdgeRepository(BaseRepository[ActionEdge]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, ActionEdge)

    def list_by_project(self, project_id: str, limit: int = 500, offset: int = 0) -> list[ActionEdge]:
        stmt = select(ActionEdge).where(ActionEdge.project_id == project_id).limit(limit).offset(offset)
        return list(self.db.scalars(stmt).all())

    def list_outgoing(self, screen_id: str) -> list[ActionEdge]:
        stmt = select(ActionEdge).where(ActionEdge.from_screen_id == screen_id)
        return list(self.db.scalars(stmt).all())

    def find_route_edges(self, from_screen_id: str, to_screen_id: str) -> list[ActionEdge]:
        stmt = select(ActionEdge).where(
            ActionEdge.from_screen_id == from_screen_id,
            ActionEdge.to_screen_id == to_screen_id,
        )
        return list(self.db.scalars(stmt).all())

    def delete_by_project(self, project_id: str) -> None:
        self.db.execute(delete(ActionEdge).where(ActionEdge.project_id == project_id))
        self.db.commit()
