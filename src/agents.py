"""Agent node functions for the LangGraph pipeline."""
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from .state import AgentState
from .tools import search_web
from .prompts import (
    RESEARCH_PROMPT,
    WRITER_PROMPT,
    REVIEWER_PROMPT,
    FEEDBACK_SECTION_TEMPLATE,
)

load_dotenv()

# LLM singleton — initialised once, reused across all nodes
_llm: ChatGoogleGenerativeAI | None = None


def _get_llm() -> ChatGoogleGenerativeAI:
    global _llm
    if _llm is None:
        _llm = ChatGoogleGenerativeAI(
            model="gemini-3.6-flash",
            google_api_key=os.getenv("GOOGLE_API_KEY"),
            temperature=0.7,
        )
    return _llm


def _to_str(content) -> str:
    """Normalise LLM response content to plain string.

    Newer Gemini models may return a list of content parts instead of a string.
    """
    if isinstance(content, str):
        return content
    return " ".join(p if isinstance(p, str) else p.get("text", "") for p in content)


# ── NODE 1: Research ───────────────────────────────────────────
def research_node(state: AgentState) -> dict:
    """Search the web and synthesise information about the topic."""
    topic = state["topic"]
    raw_results = search_web(topic)
    prompt = RESEARCH_PROMPT.format(topic=topic, search_results=raw_results)
    summary = _to_str(_get_llm().invoke(prompt).content)
    return {
        "search_results": summary,
        "messages": [{"role": "research", "content": f"Research complete for: {topic}"}],
    }


# ── NODE 2: Writer ─────────────────────────────────────────────
def writer_node(state: AgentState) -> dict:
    """Write a structured report based on research results."""
    iteration = state.get("iteration", 0) + 1
    feedback = state.get("review_feedback", "")
    feedback_section = (
        FEEDBACK_SECTION_TEMPLATE.format(feedback=feedback) if feedback else ""
    )
    prompt = WRITER_PROMPT.format(
        topic=state["topic"],
        research_summary=state["search_results"],
        feedback_section=feedback_section,
    )
    draft = _to_str(_get_llm().invoke(prompt).content)
    return {
        "draft_report": draft,
        "iteration": iteration,
        "messages": [{"role": "writer", "content": f"Draft written (iteration {iteration})"}],
    }


# ── NODE 3: Reviewer ───────────────────────────────────────────
def reviewer_node(state: AgentState) -> dict:
    """Evaluate report quality and decide APPROVED or REVISE."""
    prompt = REVIEWER_PROMPT.format(
        topic=state["topic"],
        iteration=state.get("iteration", 1),
        draft_report=state["draft_report"],
    )
    response = _to_str(_get_llm().invoke(prompt).content)

    decision = "APPROVED"
    feedback = response
    for line in response.splitlines():
        if line.startswith("DECISION:"):
            decision = line.replace("DECISION:", "").strip()
        elif line.startswith("FEEDBACK:"):
            feedback = line.replace("FEEDBACK:", "").strip()

    return {
        "review_decision": decision,
        "review_feedback": feedback,
        "messages": [{"role": "reviewer", "content": f"Review decision: {decision}"}],
    }


# ── NODE 4: Human Approval (interrupt point) ───────────────────
def human_approval_node(state: AgentState) -> dict:
    """Interrupt node — LangGraph pauses here for human input.

    On resume, the caller sets human_approved=True/False in state.
    """
    return {}


# ── NODE 5: Save Report ────────────────────────────────────────
def save_report_node(state: AgentState) -> dict:
    """Persist the approved report as a Markdown file in reports/."""
    import re
    from datetime import datetime
    from pathlib import Path

    report_dir = Path(__file__).parent.parent / "reports"
    report_dir.mkdir(exist_ok=True)

    safe_topic = re.sub(r"[^\w\s-]", "", state["topic"]).strip().replace(" ", "_")[:50]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = report_dir / f"{timestamp}_{safe_topic}.md"

    filepath.write_text(state["draft_report"], encoding="utf-8")

    return {
        "final_report": state["draft_report"],
        "messages": [{"role": "system", "content": f"Report saved: {filepath.name}"}],
    }
