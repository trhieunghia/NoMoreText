from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db.models.source_file import SourceFile
from app.repositories.base import BaseRepository


class SourceFileRepository(BaseRepository[SourceFile]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, SourceFile)

    def list_by_project(self, project_id: str) -> list[SourceFile]:
        stmt = select(SourceFile).where(SourceFile.project_id == project_id)
        return list(self.db.scalars(stmt).all())

    def delete_by_project(self, project_id: str) -> None:
        self.db.execute(delete(SourceFile).where(SourceFile.project_id == project_id))
        self.db.commit()

