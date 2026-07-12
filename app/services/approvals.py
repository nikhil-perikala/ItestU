from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Approval, Run
from app.services import persistence


class InvalidApprovalError(Exception):
    pass


async def record_approval(session: AsyncSession, run: Run, step_name: str, status: str, payload: dict) -> Approval:
    if run.pending_checkpoint != step_name:
        raise InvalidApprovalError(
            f"Run is not awaiting a decision for '{step_name}' (pending_checkpoint={run.pending_checkpoint!r})"
        )
    return await persistence.create_approval(session, run.id, step_name, status, payload)
