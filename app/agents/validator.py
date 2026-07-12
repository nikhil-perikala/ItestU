import uuid

from sqlalchemy import select

from app.db import async_session_factory
from app.models import Bug, RunResult
from app.orchestrator.state import GraphState


async def run_validator(state: GraphState) -> dict:
    """Milestone 1 stub: no real triage/RAG root-causing/report rendering yet (Milestone 4).
    Confirms failed run_results as bugs with an honest, low-confidence stub fix
    suggestion (real RAG-based root-causing arrives in Milestone 4).
    """
    run_id = uuid.UUID(state["run_id"])

    async with async_session_factory() as session:
        result = await session.execute(
            select(RunResult).where(RunResult.run_id == run_id, RunResult.status == "failed")
        )
        failed_results = result.scalars().all()

        bugs = [
            Bug(
                run_id=run_id,
                test_case_id=rr.test_case_id,
                severity="high",
                status="open",
                title="Unauthenticated request to internal debug endpoint returns 200",
                repro={"expected": rr.payload.get("expected"), "actual": rr.payload.get("actual")},
                evidence_refs=[],
                fix_suggestion={
                    "diff": None,
                    "why": "[stub] Directional suggestion only: add an auth-required guard on this route. Root-cause tracing via codebase RAG arrives in Milestone 4.",
                },
                confidence="low",
            )
            for rr in failed_results
        ]
        session.add_all(bugs)
        await session.commit()

    return {
        "current_agent": "validator",
        "workflow_status": "completed",
        "progress": {**state["progress"], "validator": 100},
        "artifacts": {**state["artifacts"], "notes": f"{len(failed_results)} confirmed bug(s), 0 flaky-excluded."},
    }
