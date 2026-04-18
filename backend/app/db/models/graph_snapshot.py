from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.models.common import IDMixin, TimestampMixin


class GraphSnapshot(Base, IDMixin, TimestampMixin):
    __tablename__ = "graph_snapshots"

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    scan_id: Mapped[str | None] = mapped_column(ForeignKey("project_scans.id"), nullable=True, index=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    graph_json_path: Mapped[str] = mapped_column(String, nullable=False)
    node_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    edge_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
