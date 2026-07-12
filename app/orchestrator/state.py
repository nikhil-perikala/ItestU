from typing import Literal, Optional, TypedDict

AgentName = Literal["explorer", "generator", "executor", "validator"]
WorkflowStatus = Literal["created", "running", "paused", "completed", "failed"]
CheckpointName = Literal["understanding", "suite"]


class GraphState(TypedDict):
    project_id: str
    run_id: str
    current_agent: Optional[AgentName]
    workflow_status: WorkflowStatus
    auto_approve: bool
    pending_checkpoint: Optional[CheckpointName]
    app_model_ref: Optional[str]
    test_suite_ref: Optional[str]
    open_questions: list
    human_interrupts: list
    progress: dict
    artifacts: dict
    errors: list
    # Not in the original state spec (Section 3). Added per explicit approval:
    # carries a rejected checkpoint's feedback/answers into the re-invoked
    # agent node as input, rather than only logging it to `approvals`.
    rejection_feedback: Optional[dict]


def new_state(project_id: str, run_id: str, auto_approve: bool = False) -> GraphState:
    return GraphState(
        project_id=project_id,
        run_id=run_id,
        current_agent=None,
        workflow_status="created",
        auto_approve=auto_approve,
        pending_checkpoint=None,
        app_model_ref=None,
        test_suite_ref=None,
        open_questions=[],
        human_interrupts=[],
        progress={"explorer": 0, "generator": 0, "executor": 0, "validator": 0},
        artifacts={"summary": None, "notes": None},
        errors=[],
        rejection_feedback=None,
    )
