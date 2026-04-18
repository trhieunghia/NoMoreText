from sqlalchemy import Boolean, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.common import IDMixin, TimestampMixin


class Screen(Base, IDMixin, TimestampMixin):
    __tablename__ = "screens"

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    scan_id: Mapped[str | None] = mapped_column(ForeignKey("project_scans.id"), nullable=True)
    type: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    class_name: Mapped[str] = mapped_column(String, nullable=False)
    module_name: Mapped[str | None] = mapped_column(String, nullable=True)
    file_path: Mapped[str] = mapped_column(String, nullable=False, index=True)
    layout_path: Mapped[str | None] = mapped_column(String, nullable=True)
    navigation_graph_path: Mapped[str | None] = mapped_column(String, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    short_label: Mapped[str | None] = mapped_column(String, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    entry_point: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_launcher: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    has_screenshot: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    screenshot_status: Mapped[str] = mapped_column(String, nullable=False, default="pending")
    status: Mapped[str] = mapped_column(String, nullable=False, default="active")
    metadata_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_ref_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    project = relationship("Project", back_populates="screens")
    views = relationship("ViewComponent", back_populates="screen", cascade="all, delete-orphan")
    outgoing_edges = relationship(
        "ActionEdge",
        back_populates="from_screen",
        foreign_keys="ActionEdge.from_screen_id",
        cascade="all, delete-orphan",
    )
    incoming_edges = relationship(
        "ActionEdge",
        back_populates="to_screen",
        foreign_keys="ActionEdge.to_screen_id",
    )

