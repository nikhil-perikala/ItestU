import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AppModel, Approval, Bug, Project, Run, RunResult, TestCase, TestSuite


async def create_project(session: AsyncSession, name: str) -> Project:
    project = Project(name=name)
    session.add(project)
    await session.commit()
    await session.refresh(project)
    return project


async def get_project(session: AsyncSession, project_id: uuid.UUID) -> Project | None:
    return await session.get(Project, project_id)


async def list_projects(session: AsyncSession) -> list[Project]:
    result = await session.execute(select(Project).order_by(Project.created_at.desc()))
    return list(result.scalars().all())


async def create_run(session: AsyncSession, project_id: uuid.UUID, auto_approve: bool) -> Run:
    run = Run(project_id=project_id, workflow_status="created", auto_approve=auto_approve)
    session.add(run)
    await session.commit()
    await session.refresh(run)
    return run


async def get_run(session: AsyncSession, run_id: uuid.UUID) -> Run | None:
    return await session.get(Run, run_id)


async def sync_run_from_state(session: AsyncSession, run: Run, state: dict) -> Run:
    """Mirror the subset of graph state that the `runs` table carries. The
    Postgres checkpointer remains the source of truth for the full state."""
    run.workflow_status = state["workflow_status"]
    run.pending_checkpoint = state["pending_checkpoint"]
    run.current_agent = state["current_agent"]
    run.progress = state["progress"]
    run.errors = state["errors"]
    if state.get("app_model_ref"):
        run.app_model_ref = uuid.UUID(state["app_model_ref"])
    if state.get("test_suite_ref"):
        run.test_suite_ref = uuid.UUID(state["test_suite_ref"])
    await session.commit()
    await session.refresh(run)
    return run


async def create_approval(session: AsyncSession, run_id: uuid.UUID, step_name: str, status: str, payload: dict) -> Approval:
    approval = Approval(run_id=run_id, step_name=step_name, status=status, payload=payload or {})
    session.add(approval)
    await session.commit()
    await session.refresh(approval)
    return approval


async def get_app_model(session: AsyncSession, app_model_id: uuid.UUID) -> AppModel | None:
    return await session.get(AppModel, app_model_id)


async def get_test_suite_with_cases(session: AsyncSession, suite_id: uuid.UUID) -> tuple[TestSuite | None, list[TestCase]]:
    suite = await session.get(TestSuite, suite_id)
    result = await session.execute(select(TestCase).where(TestCase.suite_id == suite_id))
    return suite, list(result.scalars().all())


async def list_bugs_for_run(session: AsyncSession, run_id: uuid.UUID) -> list[Bug]:
    result = await session.execute(select(Bug).where(Bug.run_id == run_id))
    return list(result.scalars().all())


async def list_run_results_for_run(session: AsyncSession, run_id: uuid.UUID) -> list[RunResult]:
    result = await session.execute(select(RunResult).where(RunResult.run_id == run_id))
    return list(result.scalars().all())
