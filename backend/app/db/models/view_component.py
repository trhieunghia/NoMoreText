from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.common import IDMixin, TimestampMixin


class ViewComponent(Base, IDMixin, TimestampMixin):
    __tablename__ = "view_components"

    screen_id: Mapped[str] = mapped_column(ForeignKey("screens.id"), nullable=False, index=True)
    view_type: Mapped[str] = mapped_column(String, nullable=False)
    resource_id: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    text: Mapped[str | None] = mapped_column(Text, nullable=True, index=True)
    hint: Mapped[str | None] = mapped_column(Text, nullable=True)
    content_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    clickable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    long_clickable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    swipeable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    inputable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    focusable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    visibility: Mapped[str | None] = mapped_column(String, nullable=True)
    behavior_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_file_path: Mapped[str | None] = mapped_column(String, nullable=True)
    source_line_start: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_line_end: Mapped[int | None] = mapped_column(Integer, nullable=True)
    selector_priority: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    metadata_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    screen = relationship("Screen", back_populates="views")

