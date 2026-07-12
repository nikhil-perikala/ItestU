from langgraph.types import Command
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Run
from app.orchestrator.graph import run_config
from app.orchestrator.state import new_state
from app.services import approvals, persistence


async def create_run(session: AsyncSession, project_id, auto_approve: bool = False) -> Run:
    return await persistence.create_run(session, project_id, auto_approve)


async def start_run(graph, session: AsyncSession, run: Run) -> Run:
    config = run_config(str(run.id))
    state = new_state(project_id=str(run.project_id), run_id=str(run.id), auto_approve=run.auto_approve)
    result = await graph.ainvoke(state, config)
    return await persistence.sync_run_from_state(session, run, result)


async def submit_approval(graph, session: AsyncSession, run: Run, step_name: str, status: str, payload: dict) -> Run:
    await approvals.record_approval(session, run, step_name, status, payload)
    config = run_config(str(run.id))
    result = await graph.ainvoke(Command(resume={"status": status, "payload": payload}), config)
    return await persistence.sync_run_from_state(session, run, result)


async def resume_run(graph, session: AsyncSession, run: Run) -> Run:
    """Reconnects to the checkpointer and confirms the run's state as durably
    persisted there — used after a crash/restart, before any new decision is
    supplied. Does not advance the graph; `submit_approval` does that."""
    config = run_config(str(run.id))
    snapshot = await graph.aget_state(config)
    if not snapshot.values:
        return run
    return await persistence.sync_run_from_state(session, run, snapshot.values)
