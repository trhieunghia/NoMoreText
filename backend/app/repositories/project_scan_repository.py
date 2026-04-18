from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.project_scan import ProjectScan
from app.repositories.base import BaseRepository


class ProjectScanRepository(BaseRepository[ProjectScan]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, ProjectScan)

    def list_by_project(self, project_id: str, limit: int = 100, offset: int = 0) -> list[ProjectScan]:
        stmt = select(ProjectScan).where(ProjectScan.project_id == project_id).limit(limit).offset(offset)
        return list(self.db.scalars(stmt).all())

