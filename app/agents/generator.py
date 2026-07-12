import uuid

from app.db import async_session_factory
from app.models import TestCase, TestSuite
from app.orchestrator.state import GraphState


async def run_generator(state: GraphState) -> dict:
    """Milestone 1 stub: no real functional/negative/API generation yet (Milestone 3).
    Writes a small fake, traceable test suite off the approved Application Model.
    """
    feedback = state.get("rejection_feedback")
    app_model_id = uuid.UUID(state["app_model_ref"])

    async with async_session_factory() as session:
        suite = TestSuite(
            project_id=state["project_id"],
            app_model_id=app_model_id,
            version=1,
            approved=False,
        )
        session.add(suite)
        await session.flush()

        cases = [
            TestCase(
                suite_id=suite.id,
                module="auth",
                type="functional",
                priority="P1",
                title="Login with valid credentials succeeds",
                steps=[{"step": 1, "action": "open /login"}, {"step": 2, "action": "submit valid creds"}],
                executable_spec={"kind": "playwright", "url": "/login"},
                traces_to={"app_model_id": str(app_model_id), "requirement_ids": []},
            ),
            TestCase(
                suite_id=suite.id,
                module="auth",
                type="negative_edge",
                priority="P2",
                title="Login with invalid password is rejected",
                steps=[{"step": 1, "action": "open /login"}, {"step": 2, "action": "submit bad password"}],
                executable_spec={"kind": "playwright", "url": "/login"},
                traces_to={"app_model_id": str(app_model_id), "requirement_ids": []},
            ),
            TestCase(
                suite_id=suite.id,
                module="dashboard",
                type="api",
                priority="P1",
                title="GET /api/internal/debug rejects unauthenticated requests",
                steps=[{"step": 1, "action": "call GET /api/internal/debug with no auth header"}],
                executable_spec={"kind": "http", "method": "GET", "path": "/api/internal/debug"},
                traces_to={"app_model_id": str(app_model_id), "open_question_id": "oq-2"},
            ),
        ]
        if feedback:
            cases.append(
                TestCase(
                    suite_id=suite.id,
                    module="dashboard",
                    type="functional",
                    priority="P2",
                    title="Extra case generated from reviewer feedback",
                    steps=[{"step": 1, "action": f"cover feedback: {feedback}"}],
                    executable_spec={"kind": "playwright", "url": "/dashboard/home"},
                    traces_to={"app_model_id": str(app_model_id)},
                )
            )
        session.add_all(cases)
        await session.commit()
        await session.refresh(suite)

    updates = {
        "test_suite_ref": str(suite.id),
        "current_agent": "generator",
        "progress": {**state["progress"], "generator": 100},
    }
    if state["auto_approve"]:
        updates["pending_checkpoint"] = None
        updates["workflow_status"] = "running"
    else:
        updates["pending_checkpoint"] = "suite"
        updates["workflow_status"] = "paused"
    return updates
