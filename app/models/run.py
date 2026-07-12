import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Run(Base):
    __tablename__ = "runs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    workflow_status: Mapped[str] = mapped_column(String, nullable=False)  # created|running|paused|completed|failed
    pending_checkpoint: Mapped[str | None] = mapped_column(String, nullable=True)  # understanding|suite|NULL
    auto_approve: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    app_model_ref: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("app_models.id"), nullable=True)
    test_suite_ref: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("test_suites.id"), nullable=True)
    current_agent: Mapped[str | None] = mapped_column(String, nullable=True)
    progress: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict, server_default="{}")
    errors: Mapped[list] = mapped_column(JSONB, nullable=False, default=list, server_default="[]")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )
