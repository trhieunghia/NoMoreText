from pathlib import Path

from sqlalchemy import create_engine

from app.core.config import settings
from app.db.base import Base
from app.db.models import (
    AIJob,
    ActionEdge,
    FlowRun,
    GraphSnapshot,
    ManualOverride,
    Project,
    ProjectScan,
    RunStep,
    Screen,
    ScreenSummary,
    Screenshot,
    Setting,
    SourceFile,
    ViewComponent,
)


def init_db() -> None:
    Path(settings.runtime_dir).mkdir(parents=True, exist_ok=True)
    engine = create_engine(
        settings.database_url,
        connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
    )
    Base.metadata.create_all(bind=engine)
