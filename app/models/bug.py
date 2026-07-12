import uuid

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Bug(Base):
    __tablename__ = "bugs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("runs.id"), nullable=False)
    test_case_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("test_cases.id"), nullable=True)
    severity: Mapped[str] = mapped_column(String, nullable=False)  # critical|high|medium|low
    status: Mapped[str] = mapped_column(String, nullable=False, default="open")
    title: Mapped[str] = mapped_column(String, nullable=False)
    repro: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict, server_default="{}")
    evidence_refs: Mapped[list] = mapped_column(JSONB, nullable=False, default=list, server_default="[]")
    fix_suggestion: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict, server_default="{}")
    confidence: Mapped[str | None] = mapped_column(String, nullable=True)  # high|medium|low
