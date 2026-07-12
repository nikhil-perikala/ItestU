import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes.runs import get_graph
from app.db import get_db
from app.schemas.approval import ApprovalCreate
from app.schemas.run import RunOut
from app.services import persistence, workflow
from app.services.approvals import InvalidApprovalError

router = APIRouter(tags=["approvals"])


@router.post("/runs/{run_id}/approvals", response_model=RunOut)
async def submit_approval(
    run_id: uuid.UUID, body: ApprovalCreate, db: AsyncSession = Depends(get_db), graph=Depends(get_graph)
):
    run = await persistence.get_run(db, run_id)
    if not run:
        raise HTTPException(404, "Run not found")
    try:
        return await workflow.submit_approval(graph, db, run, body.step_name, body.status, body.payload)
    except InvalidApprovalError as e:
        raise HTTPException(409, str(e))
