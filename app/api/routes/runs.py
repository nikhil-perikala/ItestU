import uuid

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.schemas.run import RunCreate, RunOut
from app.services import persistence, workflow

router = APIRouter(tags=["runs"])


def get_graph(request: Request):
    return request.app.state.graph


@router.post("/projects/{project_id}/runs", response_model=RunOut)
async def create_run(project_id: uuid.UUID, body: RunCreate, db: AsyncSession = Depends(get_db)):
    project = await persistence.get_project(db, project_id)
    if not project:
        raise HTTPException(404, "Project not found")
    return await workflow.create_run(db, project_id, body.auto_approve)


@router.get("/runs/{run_id}", response_model=RunOut)
async def get_run(run_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    run = await persistence.get_run(db, run_id)
    if not run:
        raise HTTPException(404, "Run not found")
    return run


@router.post("/runs/{run_id}/start", response_model=RunOut)
async def start_run(run_id: uuid.UUID, db: AsyncSession = Depends(get_db), graph=Depends(get_graph)):
    run = await persistence.get_run(db, run_id)
    if not run:
        raise HTTPException(404, "Run not found")
    if run.workflow_status != "created":
        raise HTTPException(409, f"Run already {run.workflow_status}")
    return await workflow.start_run(graph, db, run)


@router.post("/runs/{run_id}/resume", response_model=RunOut)
async def resume_run(run_id: uuid.UUID, db: AsyncSession = Depends(get_db), graph=Depends(get_graph)):
    run = await persistence.get_run(db, run_id)
    if not run:
        raise HTTPException(404, "Run not found")
    return await workflow.resume_run(graph, db, run)
