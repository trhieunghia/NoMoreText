from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.project import Project
from app.repositories.base import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Project)

    def get_by_root_path(self, root_path: str) -> Project | None:
        stmt = select(Project).where(Project.root_path == root_path)
        return self.db.scalars(stmt).first()
