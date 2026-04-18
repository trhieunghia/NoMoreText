from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.common import IDMixin, TimestampMixin


class ActionEdge(Base, IDMixin, TimestampMixin):
    __tablename__ = "action_edges"

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    from_screen_id: Mapped[str] = mapped_column(ForeignKey("screens.id"), nullable=False, index=True)
    to_screen_id: Mapped[str | None] = mapped_column(ForeignKey("screens.id"), nullable=True, index=True)
    trigger_type: Mapped[str] = mapped_column(String, nullable=False)
    trigger_selector: Mapped[str | None] = mapped_column(String, nullable=True)
    trigger_label: Mapped[str | None] = mapped_column(String, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    source_file_path: Mapped[str | None] = mapped_column(String, nullable=True)
    source_line_start: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_line_end: Mapped[int | None] = mapped_column(Integer, nullable=True)
    metadata_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    from_screen = relationship("Screen", foreign_keys=[from_screen_id], back_populates="outgoing_edges")
    to_screen = relationship("Screen", foreign_keys=[to_screen_id], back_populates="incoming_edges")
