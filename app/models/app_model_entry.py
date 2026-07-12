import uuid

from pgvector.sqlalchemy import Vector
from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class AppModelEntry(Base):
    __tablename__ = "app_model_entries"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    app_model_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("app_models.id"), nullable=False)
    entry_type: Mapped[str] = mapped_column(String, nullable=False)  # page | flow | behavior | endpoint
    module: Mapped[str | None] = mapped_column(String, nullable=True)
    content: Mapped[dict] = mapped_column(JSONB, nullable=False)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(1536), nullable=True)
