from typing import Literal

from pydantic import BaseModel


class ApprovalCreate(BaseModel):
    step_name: Literal["understanding", "suite"]
    status: Literal["approved", "rejected"]
    payload: dict = {}
