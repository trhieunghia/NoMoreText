from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.common import IDMixin, TimestampMixin


class Screenshot(Base, IDMixin, TimestampMixin):
    __tablename__ = "screenshots"

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    screen_id: Mapped[str] = mapped_column(ForeignKey("screens.id"), nullable=False, index=True)
    flow_run_id: Mapped[str | None] = mapped_column(ForeignKey("flow_runs.id"), nullable=True, index=True)
    run_step_id: Mapped[str | None] = mapped_column(ForeignKey("run_steps.id"), nullable=True, index=True)
    file_path: Mapped[str] = mapped_column(String, nullable=False)
    thumb_path: Mapped[str | None] = mapped_column(String, nullable=True)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source: Mapped[str] = mapped_column(String, nullable=False, default="maestro")
    captured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    metadata_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    screen = relationship("Screen")
    flow_run = relationship("FlowRun", back_populates="screenshots")
