"""LangGraph StateGraph — wires the full research pipeline."""
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from .state import AgentState
from .agents import (
    research_node,
    writer_node,
    reviewer_node,
    human_approval_node,
    save_report_node,
)


# ── Conditional routing ────────────────────────────────────────
def should_revise(state: AgentState) -> str:
    """Route to writer (revise) or human_approval (done)."""
    if state.get("review_decision") == "APPROVED":
        return "human_approval"
    if state.get("iteration", 0) >= state.get("max_iterations", 3):
        # Max iterations reached — force human review regardless
        return "human_approval"
    return "writer"


def should_save(state: AgentState) -> str:
    """Save report if human approved, otherwise discard."""
    return "save" if state.get("human_approved", False) else END


# ── Build graph ────────────────────────────────────────────────
def build_graph() -> StateGraph:
    builder = StateGraph(AgentState)

    builder.add_node("research", research_node)
    builder.add_node("writer", writer_node)
    builder.add_node("reviewer", reviewer_node)
    builder.add_node("human_approval", human_approval_node)
    builder.add_node("save", save_report_node)

    builder.set_entry_point("research")

    builder.add_edge("research", "writer")
    builder.add_edge("writer", "reviewer")

    builder.add_conditional_edges(
        "reviewer",
        should_revise,
        {"writer": "writer", "human_approval": "human_approval"},
    )

    builder.add_conditional_edges(
        "human_approval",
        should_save,
        {"save": "save", END: END},
    )

    builder.add_edge("save", END)

    # MemorySaver enables interrupt/resume for HITL
    memory = MemorySaver()
    return builder.compile(
        checkpointer=memory,
        interrupt_before=["human_approval"],
    )


# Singleton — imported by app.py and main.py
graph = build_graph()
