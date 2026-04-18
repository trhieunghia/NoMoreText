from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.flow_run import FlowRun
from app.repositories.base import BaseRepository


class RunRepository(BaseRepository[FlowRun]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, FlowRun)

    def list_by_project(self, project_id: str, limit: int = 100, offset: int = 0) -> list[FlowRun]:
        stmt = select(FlowRun).where(FlowRun.project_id == project_id).limit(limit).offset(offset)
        return list(self.db.scalars(stmt).all())

    def update_status(self, run_id: str, status: str, error_message: str | None = None) -> FlowRun | None:
        run = self.get(run_id)
        if run is None:
            return None
        run.status = status
        run.error_message = error_message
        self.db.commit()
        self.db.refresh(run)
        return run
