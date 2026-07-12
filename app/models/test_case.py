import uuid

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class TestCase(Base):
    __tablename__ = "test_cases"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    suite_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("test_suites.id"), nullable=False)
    module: Mapped[str | None] = mapped_column(String, nullable=True)
    type: Mapped[str] = mapped_column(String, nullable=False)  # functional | negative_edge | api
    priority: Mapped[str] = mapped_column(String, nullable=False)  # P1 | P2 | P3
    title: Mapped[str] = mapped_column(String, nullable=False)
    steps: Mapped[list] = mapped_column(JSONB, nullable=False, default=list, server_default="[]")
    executable_spec: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict, server_default="{}")
    traces_to: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict, server_default="{}")
