import uuid

import pytest
from langgraph.types import Command
from sqlalchemy import select

from app.db import async_session_factory
from app.models import Bug, Project, Run
from app.orchestrator.checkpointer import get_checkpointer, setup_checkpointer
from app.orchestrator.graph import build_graph, run_config
from app.orchestrator.state import new_state

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def _make_project_and_run(auto_approve: bool = False):
    async with async_session_factory() as session:
        project = Project(name=f"test-{uuid.uuid4()}")
        session.add(project)
        await session.commit()
        await session.refresh(project)

        run = Run(project_id=project.id, workflow_status="created", auto_approve=auto_approve)
        session.add(run)
        await session.commit()
        await session.refresh(run)
    return project, run


@pytest.fixture(scope="module", autouse=True)
async def _ensure_checkpoint_tables():
    await setup_checkpointer()


async def test_pauses_at_understanding_checkpoint():
    project, run = await _make_project_and_run()
    async with get_checkpointer() as checkpointer:
        graph = build_graph(checkpointer)
        config = run_config(str(run.id))
        state = new_state(project_id=str(project.id), run_id=str(run.id), auto_approve=False)

        result = await graph.ainvoke(state, config)

        assert result["workflow_status"] == "paused"
        assert result["pending_checkpoint"] == "understanding"
        assert result["app_model_ref"] is not None
        assert len(result["open_questions"]) >= 2

        snapshot = await graph.aget_state(config)
        assert snapshot.next == ("understanding_checkpoint",)


async def test_rejection_feedback_passed_to_reinvoked_node():
    project, run = await _make_project_and_run()
    async with get_checkpointer() as checkpointer:
        graph = build_graph(checkpointer)
        config = run_config(str(run.id))
        state = new_state(project_id=str(project.id), run_id=str(run.id), auto_approve=False)
        await graph.ainvoke(state, config)

        result = await graph.ainvoke(
            Command(resume={"status": "rejected", "payload": {"answer": "re-check pricing page"}}), config
        )

        # rejected -> explorer re-ran (consuming the feedback) and re-paused at the same gate
        assert result["pending_checkpoint"] == "understanding"
        assert "re-check pricing page" in result["artifacts"]["summary"]


async def test_approve_understanding_then_pauses_at_suite():
    project, run = await _make_project_and_run()
    async with get_checkpointer() as checkpointer:
        graph = build_graph(checkpointer)
        config = run_config(str(run.id))
        state = new_state(project_id=str(project.id), run_id=str(run.id), auto_approve=False)
        await graph.ainvoke(state, config)

        result = await graph.ainvoke(Command(resume={"status": "approved"}), config)

        assert result["pending_checkpoint"] == "suite"
        assert result["workflow_status"] == "paused"
        assert result["test_suite_ref"] is not None


async def test_full_pipeline_completes_and_creates_bug():
    project, run = await _make_project_and_run()
    async with get_checkpointer() as checkpointer:
        graph = build_graph(checkpointer)
        config = run_config(str(run.id))
        state = new_state(project_id=str(project.id), run_id=str(run.id), auto_approve=False)
        await graph.ainvoke(state, config)
        await graph.ainvoke(Command(resume={"status": "approved"}), config)
        result = await graph.ainvoke(Command(resume={"status": "approved"}), config)

        assert result["workflow_status"] == "completed"
        assert result["progress"] == {"explorer": 100, "generator": 100, "executor": 100, "validator": 100}

    async with async_session_factory() as session:
        bugs = (await session.execute(select(Bug).where(Bug.run_id == run.id))).scalars().all()
        assert len(bugs) == 1
        assert bugs[0].confidence == "low"  # honest confidence label, per spec


async def test_auto_approve_skips_both_interrupts():
    project, run = await _make_project_and_run(auto_approve=True)
    async with get_checkpointer() as checkpointer:
        graph = build_graph(checkpointer)
        config = run_config(str(run.id))
        state = new_state(project_id=str(project.id), run_id=str(run.id), auto_approve=True)

        result = await graph.ainvoke(state, config)

        assert result["workflow_status"] == "completed"
        assert result["pending_checkpoint"] is None


async def test_state_survives_new_checkpointer_connection():
    """Simulates a process restart: a brand-new checkpointer/graph instance,
    connected fresh to Postgres, must see the exact paused state."""
    project, run = await _make_project_and_run()
    config = run_config(str(run.id))

    async with get_checkpointer() as checkpointer:
        graph = build_graph(checkpointer)
        state = new_state(project_id=str(project.id), run_id=str(run.id), auto_approve=False)
        await graph.ainvoke(state, config)

    async with get_checkpointer() as checkpointer2:
        graph2 = build_graph(checkpointer2)
        snapshot = await graph2.aget_state(config)

        assert snapshot.next == ("understanding_checkpoint",)
        assert snapshot.values["pending_checkpoint"] == "understanding"
        assert snapshot.tasks[0].interrupts[0].value["checkpoint"] == "understanding"
