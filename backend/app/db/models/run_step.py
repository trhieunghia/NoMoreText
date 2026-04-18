from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.common import IDMixin, TimestampMixin


class RunStep(Base, IDMixin, TimestampMixin):
    __tablename__ = "run_steps"

    flow_run_id: Mapped[str] = mapped_column(ForeignKey("flow_runs.id"), nullable=False, index=True)
    step_index: Mapped[int] = mapped_column(Integer, nullable=False)
    step_type: Mapped[str] = mapped_column(String, nullable=False)
    screen_id: Mapped[str | None] = mapped_column(ForeignKey("screens.id"), nullable=True, index=True)
    action_edge_id: Mapped[str | None] = mapped_column(ForeignKey("action_edges.id"), nullable=True, index=True)
    selector: Mapped[str | None] = mapped_column(String, nullable=True)
    expected_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String, nullable=False, default="queued")
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    screenshot_path: Mapped[str | None] = mapped_column(String, nullable=True)
    log_line_start: Mapped[int | None] = mapped_column(Integer, nullable=True)
    log_line_end: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    metadata_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    flow_run = relationship("FlowRun", back_populates="steps")
