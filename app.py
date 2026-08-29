"""Streamlit Web UI for the Agentic Market Research System."""
import uuid
import streamlit as st
from src.graph import graph

# ── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="Agentic Market Research",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── CSS ────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

*, *::before, *::after { box-sizing: border-box; }
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    min-height: 100vh;
}

h1 { color: #e2e8f0 !important; }
h2, h3 { color: #cbd5e1 !important; }
p, li, label { color: #94a3b8 !important; }

.hero-title {
    font-size: 2.8rem;
    font-weight: 700;
    background: linear-gradient(90deg, #818cf8, #c084fc, #fb7185);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.25rem;
}
.hero-sub {
    color: #64748b !important;
    font-size: 1.05rem;
    margin-bottom: 2rem;
}

.step-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin: 0.5rem 0;
    backdrop-filter: blur(8px);
    transition: all 0.3s ease;
}
.step-card.active {
    border-color: #818cf8;
    background: rgba(129,140,248,0.1);
    box-shadow: 0 0 20px rgba(129,140,248,0.2);
}
.step-card.done {
    border-color: #34d399;
    background: rgba(52,211,153,0.07);
}
.step-icon { font-size: 1.3rem; margin-right: 0.5rem; }
.step-label { font-weight: 600; color: #e2e8f0 !important; font-size: 0.95rem; }
.step-detail { color: #64748b !important; font-size: 0.82rem; margin-top: 0.2rem; }

.report-container {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 2rem;
    max-height: 70vh;
    overflow-y: auto;
}

.status-badge {
    display: inline-block;
    padding: 0.2rem 0.75rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
}
.badge-running { background: rgba(251,191,36,0.15); color: #fbbf24; border: 1px solid #fbbf24; }
.badge-done    { background: rgba(52,211,153,0.15); color: #34d399; border: 1px solid #34d399; }
.badge-waiting { background: rgba(129,140,248,0.15); color: #818cf8; border: 1px solid #818cf8; }
</style>
""", unsafe_allow_html=True)


# ── Session state ──────────────────────────────────────────────
def _init_session():
    defaults = {
        "thread_id": None,
        "stage": "input",       # input | running | hitl | done | cancelled
        "draft_report": "",
        "review_decision": "",
        "iteration": 0,
        "step_logs": [],
        "topic": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init_session()


# ── Resume helper — must be defined before any widget renders ──
def _do_resume(approved: bool):
    config = {"configurable": {"thread_id": st.session_state.thread_id}}
    graph.update_state(config, {"human_approved": approved}, as_node="human_approval")
    for _ in graph.stream(None, config, stream_mode="updates"):
        pass
    st.session_state.stage = "done" if approved else "cancelled"
    st.rerun()


# ── Step card renderer ─────────────────────────────────────────
def render_steps(active_step: str, logs: list):
    steps = [
        ("🔍", "Research Agent",   "Search & synthesise web information"),
        ("✍️",  "Writer Agent",    "Draft the research report"),
        ("🔎", "Reviewer Agent",  "Evaluate and provide feedback"),
        ("✋", "Human Approval",  "You review and decide"),
    ]
    order = ["research", "writer", "reviewer", "hitl"]
    active_idx = order.index(active_step) if active_step in order else -1

    for i, (icon, label, detail) in enumerate(steps):
        if i < active_idx:
            css_class, badge = "done", '<span class="status-badge badge-done">Done</span>'
        elif i == active_idx:
            css_class, badge = "active", '<span class="status-badge badge-running">Running...</span>'
        else:
            css_class, badge = "", ""

        log_line = f'<div class="step-detail">{logs[i]}</div>' if logs and i < len(logs) else ""

        st.markdown(f"""
        <div class="step-card {css_class}">
            <div>
                <span class="step-icon">{icon}</span>
                <span class="step-label">{label}</span> {badge}
            </div>
            {log_line}
        </div>
        """, unsafe_allow_html=True)


# ── Header ─────────────────────────────────────────────────────
st.markdown('<div class="hero-title">Agentic Market Research</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">Multi-agent pipeline: Research → Write → Review → Human Approval</div>', unsafe_allow_html=True)
st.divider()

col_left, col_right = st.columns([1, 1.6], gap="large")

# ── LEFT: Controls & Steps ─────────────────────────────────────
with col_left:
    stage = st.session_state.stage

    if stage == "input":
        st.markdown("### Enter Research Topic")
        topic = st.text_input(
            "Topic",
            placeholder="e.g. Electric vehicle market in Southeast Asia 2025",
            label_visibility="collapsed",
        )
        max_iter = st.slider("Max revision iterations", min_value=1, max_value=5, value=3)

        if st.button("Start Research", use_container_width=True, type="primary"):
            if not topic.strip():
                st.error("Please enter a topic.")
            else:
                st.session_state.topic = topic
                st.session_state.thread_id = str(uuid.uuid4())
                st.session_state.max_iter = max_iter
                st.session_state.stage = "running"
                st.session_state.step_logs = []
                st.rerun()

    elif stage == "running":
        st.markdown(f"### Researching: *{st.session_state.topic}*")
        render_steps("research", [])

        config = {"configurable": {"thread_id": st.session_state.thread_id}}
        initial_state = {
            "topic": st.session_state.topic,
            "search_results": "", "draft_report": "",
            "review_feedback": "", "review_decision": "",
            "iteration": 0,
            "max_iterations": st.session_state.get("max_iter", 3),
            "final_report": "", "human_approved": False, "messages": [],
        }

        with st.spinner("Pipeline running..."):
            for event in graph.stream(initial_state, config, stream_mode="updates"):
                node_name = list(event.keys())[0] if event else ""
                if node_name:
                    st.session_state.step_logs.append(f"Node '{node_name}' complete")

        snap = graph.get_state(config)
        st.session_state.draft_report = snap.values.get("draft_report", "")
        st.session_state.review_decision = snap.values.get("review_decision", "")
        st.session_state.iteration = snap.values.get("iteration", 0)
        st.session_state.stage = "hitl"
        st.rerun()

    elif stage == "hitl":
        st.markdown("### Human-in-the-Loop Review")
        st.markdown(f"""
        <div class="step-card done">
            <span class="step-icon">🔍</span><span class="step-label">Research</span>
            <span class="status-badge badge-done" style="float:right">Done</span>
        </div>
        <div class="step-card done">
            <span class="step-icon">✍️</span><span class="step-label">Writer (iteration {st.session_state.iteration})</span>
            <span class="status-badge badge-done" style="float:right">Done</span>
        </div>
        <div class="step-card done">
            <span class="step-icon">🔎</span><span class="step-label">Reviewer</span>
            <span class="status-badge badge-done" style="float:right">Done</span>
        </div>
        <div class="step-card active">
            <span class="step-icon">✋</span><span class="step-label">Awaiting your decision...</span>
            <span class="status-badge badge-waiting" style="float:right">Waiting</span>
        </div>
        """, unsafe_allow_html=True)

        st.info(f"**Reviewer decision:** {st.session_state.review_decision}")
        st.markdown("---")
        st.markdown("Review the report on the right, then decide:")

        c1, c2 = st.columns(2)
        with c1:
            if st.button("Approve & Save", use_container_width=True, type="primary"):
                _do_resume(approved=True)
        with c2:
            if st.button("Reject", use_container_width=True):
                _do_resume(approved=False)

    elif stage == "done":
        st.success("Report saved to `reports/`!")
        if st.button("Research a new topic", use_container_width=True):
            for k in ["thread_id", "stage", "draft_report", "review_decision", "iteration", "step_logs", "topic", "max_iter"]:
                st.session_state.pop(k, None)
            st.rerun()

    elif stage == "cancelled":
        st.warning("Report discarded.")
        if st.button("Try again", use_container_width=True):
            for k in ["thread_id", "stage", "draft_report", "review_decision", "iteration", "step_logs", "topic", "max_iter"]:
                st.session_state.pop(k, None)
            st.rerun()


# ── RIGHT: Report Preview ──────────────────────────────────────
with col_right:
    draft = st.session_state.get("draft_report", "")
    if draft:
        st.markdown("### Draft Report Preview")
        st.markdown('<div class="report-container">', unsafe_allow_html=True)
        st.markdown(draft)
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align:center; padding: 6rem 2rem; opacity: 0.35;">
            <div style="font-size: 4rem;">📊</div>
            <div style="color: #64748b; margin-top: 1rem; font-size: 1rem;">
                Report preview will appear here once the pipeline completes
            </div>
        </div>
        """, unsafe_allow_html=True)
