import uuid

from sqlalchemy import select

from app.db import async_session_factory
from app.models import RunResult, TestCase
from app.orchestrator.state import GraphState


async def run_executor(state: GraphState) -> dict:
    """Milestone 1 stub: no real Redis dispatch/worker fleet yet (Milestone 3).
    Fakes a run of every test case in the approved suite, deliberately failing
    one so Milestone 1's Validator stub has something real to triage.
    """
    suite_id = uuid.UUID(state["test_suite_ref"])
    run_id = uuid.UUID(state["run_id"])

    async with async_session_factory() as session:
        result = await session.execute(select(TestCase).where(TestCase.suite_id == suite_id))
        test_cases = result.scalars().all()

        run_results = []
        for i, tc in enumerate(test_cases):
            failed = tc.title.startswith("GET /api/internal/debug")
            run_results.append(
                RunResult(
                    run_id=run_id,
                    test_case_id=tc.id,
                    status="failed" if failed else "passed",
                    payload={
                        "expected": "401 Unauthorized" if failed else "assertion met",
                        "actual": "200 OK, debug data exposed" if failed else "assertion met",
                        "retries": 3 if failed else 0,
                    },
                )
            )
        session.add_all(run_results)
        await session.commit()

    return {
        "current_agent": "executor",
        "progress": {**state["progress"], "executor": 100},
    }
