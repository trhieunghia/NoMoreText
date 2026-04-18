from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.common import IDMixin, TimestampMixin


class FlowRun(Base, IDMixin, TimestampMixin):
    __tablename__ = "flow_runs"

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    flow_type: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False, default="queued")
    name: Mapped[str | None] = mapped_column(String, nullable=True)
    entry_screen_id: Mapped[str | None] = mapped_column(ForeignKey("screens.id"), nullable=True)
    target_screen_id: Mapped[str | None] = mapped_column(ForeignKey("screens.id"), nullable=True)
    selected_screen_ids_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    yaml_path: Mapped[str | None] = mapped_column(String, nullable=True)
    log_path: Mapped[str | None] = mapped_column(String, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    device_name: Mapped[str | None] = mapped_column(String, nullable=True)
    device_type: Mapped[str | None] = mapped_column(String, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    project = relationship("Project", back_populates="runs")
    steps = relationship("RunStep", back_populates="flow_run", cascade="all, delete-orphan")
    screenshots = relationship("Screenshot", back_populates="flow_run")
