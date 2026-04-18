from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.common import IDMixin, TimestampMixin


class ProjectScan(Base, IDMixin, TimestampMixin):
    __tablename__ = "project_scans"

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    scan_type: Mapped[str] = mapped_column(String, nullable=False, default="full")
    status: Mapped[str] = mapped_column(String, nullable=False, default="queued")
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    source_hash: Mapped[str | None] = mapped_column(String, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary_json_path: Mapped[str | None] = mapped_column(String, nullable=True)

    project = relationship("Project", back_populates="scans")
