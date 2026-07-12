from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from app.agents.executor import run_executor
from app.agents.explorer import run_explorer
from app.agents.generator import run_generator
from app.agents.validator import run_validator
from app.orchestrator.state import GraphState


async def understanding_checkpoint_node(state: GraphState) -> dict:
    # Only ever entered when explorer_node decided to pause (see route_after_explorer),
    # so it is safe to call interrupt() as the first statement: nothing here runs
    # before the pause, so nothing is lost if this node is replayed on resume.
    decision = interrupt({"checkpoint": "understanding", "app_model_ref": state["app_model_ref"]})
    entry = {"checkpoint": "understanding", "status": decision["status"]}
    if decision["status"] == "approved":
        return {
            "pending_checkpoint": None,
            "workflow_status": "running",
            "rejection_feedback": None,
            "human_interrupts": [*state["human_interrupts"], entry],
        }
    return {
        "pending_checkpoint": None,
        "workflow_status": "running",
        "rejection_feedback": decision.get("payload", {}),
        "human_interrupts": [*state["human_interrupts"], entry],
    }


async def suite_checkpoint_node(state: GraphState) -> dict:
    decision = interrupt({"checkpoint": "suite", "test_suite_ref": state["test_suite_ref"]})
    entry = {"checkpoint": "suite", "status": decision["status"]}
    if decision["status"] == "approved":
        return {
            "pending_checkpoint": None,
            "workflow_status": "running",
            "rejection_feedback": None,
            "human_interrupts": [*state["human_interrupts"], entry],
        }
    return {
        "pending_checkpoint": None,
        "workflow_status": "running",
        "rejection_feedback": decision.get("payload", {}),
        "human_interrupts": [*state["human_interrupts"], entry],
    }


def route_after_explorer(state: GraphState) -> str:
    return "understanding_checkpoint" if state["pending_checkpoint"] == "understanding" else "generator"


def route_after_understanding_checkpoint(state: GraphState) -> str:
    return "explorer" if state.get("rejection_feedback") is not None else "generator"


def route_after_generator(state: GraphState) -> str:
    return "suite_checkpoint" if state["pending_checkpoint"] == "suite" else "executor"


def route_after_suite_checkpoint(state: GraphState) -> str:
    return "generator" if state.get("rejection_feedback") is not None else "executor"


def build_graph(checkpointer):
    graph = StateGraph(GraphState)

    graph.add_node("explorer", run_explorer)
    graph.add_node("understanding_checkpoint", understanding_checkpoint_node)
    graph.add_node("generator", run_generator)
    graph.add_node("suite_checkpoint", suite_checkpoint_node)
    graph.add_node("executor", run_executor)
    graph.add_node("validator", run_validator)

    graph.add_edge(START, "explorer")
    graph.add_conditional_edges("explorer", route_after_explorer, ["understanding_checkpoint", "generator"])
    graph.add_conditional_edges(
        "understanding_checkpoint", route_after_understanding_checkpoint, ["explorer", "generator"]
    )
    graph.add_conditional_edges("generator", route_after_generator, ["suite_checkpoint", "executor"])
    graph.add_conditional_edges("suite_checkpoint", route_after_suite_checkpoint, ["generator", "executor"])
    graph.add_edge("executor", "validator")
    graph.add_edge("validator", END)

    return graph.compile(checkpointer=checkpointer)


def run_config(run_id: str) -> dict:
    return {"configurable": {"thread_id": run_id}}
