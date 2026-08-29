"""Central state definition for the LangGraph pipeline."""
from typing import TypedDict, Annotated
import operator


class AgentState(TypedDict):
    topic: str                          # Research topic entered by the user
    search_results: str                 # Synthesized text from web search
    draft_report: str                   # Draft report from the Writer Agent
    review_feedback: str                # Feedback from the Reviewer Agent
    review_decision: str                # "APPROVED" or "REVISE"
    iteration: int                      # Number of write iterations so far
    max_iterations: int                 # Revision cap (default: 3)
    final_report: str                   # Approved final report
    human_approved: bool                # True once the human approves
    messages: Annotated[list, operator.add]  # Step log for the UI
