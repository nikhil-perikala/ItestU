import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class RunCreate(BaseModel):
    auto_approve: bool = False


class RunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    workflow_status: str
    pending_checkpoint: Optional[str]
    auto_approve: bool
    app_model_ref: Optional[uuid.UUID]
    test_suite_ref: Optional[uuid.UUID]
    current_agent: Optional[str]
    progress: dict
    errors: list
    created_at: datetime
    updated_at: datetime
