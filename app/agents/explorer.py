from app.db import async_session_factory
from app.models import AppModel
from app.orchestrator.state import GraphState


async def run_explorer(state: GraphState) -> dict:
    """Milestone 1 stub: no real crawl/static-analysis/PRD extraction yet (Milestone 2).
    Writes a small fake Application Model so the understanding checkpoint has
    something real to pause on and the API/demo have real rows to show.
    """
    feedback = state.get("rejection_feedback")

    summary = "[stub] Explored 2 modules, 3 pages. Reconciled live crawl, code routes, and PRD requirements."
    if feedback:
        summary += f" Re-explored per reviewer feedback: {feedback}."

    async with async_session_factory() as session:
        app_model = AppModel(
            project_id=state["project_id"],
            version=1,
            summary=summary,
            module_map=[
                {"module": "auth", "pages": ["login", "signup"], "exploration_pct": 100},
                {"module": "dashboard", "pages": ["home"], "exploration_pct": 80},
            ],
            flows=[{"name": "login_flow", "path": ["login", "dashboard/home"]}],
            open_questions=[
                {
                    "id": "oq-1",
                    "question": "Should the admin role be explored in this run?",
                    "options": ["yes", "no"],
                },
                {
                    "id": "oq-2",
                    "question": "/api/internal/debug was found in code but never reached by crawl or PRD — expected?",
                    "options": ["expected, exclude", "flag as bug"],
                },
            ],
        )
        session.add(app_model)
        await session.commit()
        await session.refresh(app_model)

    updates = {
        "app_model_ref": str(app_model.id),
        "open_questions": app_model.open_questions,
        "current_agent": "explorer",
        "progress": {**state["progress"], "explorer": 100},
        "artifacts": {**state["artifacts"], "summary": summary},
    }
    if state["auto_approve"]:
        updates["pending_checkpoint"] = None
        updates["workflow_status"] = "running"
    else:
        updates["pending_checkpoint"] = "understanding"
        updates["workflow_status"] = "paused"
    return updates
