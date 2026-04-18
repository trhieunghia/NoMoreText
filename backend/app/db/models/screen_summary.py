from sqlalchemy import Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.common import IDMixin, TimestampMixin


class ScreenSummary(Base, IDMixin, TimestampMixin):
    __tablename__ = "screen_summaries"

    screen_id: Mapped[str] = mapped_column(ForeignKey("screens.id"), nullable=False, index=True)
    ai_job_id: Mapped[str | None] = mapped_column(ForeignKey("ai_jobs.id"), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    functional_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    view_summary_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    action_summary_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    route_hint_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    provider: Mapped[str] = mapped_column(String, nullable=False)
    model_name: Mapped[str | None] = mapped_column(String, nullable=True)
    prompt_version: Mapped[str | None] = mapped_column(String, nullable=True)

    screen = relationship("Screen")
    ai_job = relationship("AIJob")

