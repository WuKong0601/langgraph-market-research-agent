# langgraph-market-research-agent

An **agentic, multi-agent pipeline** that autonomously researches a topic, writes a structured market research report, self-reviews it, and waits for human approval before saving — all powered by **LangGraph** and **Google Gemini**.

---

## Demo

> Enter a topic → agents run Research → Write → Review in a loop → you Approve or Reject → report saved as Markdown.

---

## Architecture

```
User Input (Topic)
       │
       ▼
┌──────────────────────────────────────┐
│          LangGraph StateGraph        │
│                                      │
│  [research] ──► [writer] ──► [review]│
│                    ▲            │    │
│                    └── REVISE ──┘    │
│                              │       │
│                         APPROVED     │
│                              ▼       │
│                   [human_approval]   │  ← pipeline pauses here
│                              │       │
│              ┌───────────────┴────┐  │
│           Approve              Reject │
│              ▼                   ▼   │
│         [save_report]           END  │
└──────────────────────────────────────┘
```

### Agents

| Agent | Role |
|-------|------|
| **Research Agent** | Searches the web via Tavily / DuckDuckGo and synthesises findings |
| **Writer Agent** | Produces a structured Markdown report from the research summary |
| **Reviewer Agent** | Evaluates quality and issues `APPROVED` or `REVISE` with specific feedback |
| **Human-in-the-Loop** | Pipeline pauses for you to read the draft and Approve or Reject |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent Framework | [LangGraph](https://github.com/langchain-ai/langgraph) |
| LLM | Google Gemini 3.6 Flash (`langchain-google-genai`) |
| Web Search | Tavily Search API (falls back to DuckDuckGo — no key needed) |
| Web UI | [Streamlit](https://streamlit.io) |
| State Persistence | LangGraph `MemorySaver` (in-memory checkpoint) |
| Output | Markdown file in `reports/` |

---

## Project Structure

```
├── src/
│   ├── state.py      # AgentState TypedDict — shared pipeline state
│   ├── tools.py      # Web search wrapper (Tavily / DuckDuckGo)
│   ├── prompts.py    # Prompt templates for each agent
│   ├── agents.py     # Node functions (research, writer, reviewer, HITL, save)
│   └── graph.py      # LangGraph StateGraph with conditional edges
├── app.py            # Streamlit Web UI
├── main.py           # CLI entry point
├── reports/          # Generated Markdown reports (git-ignored)
├── requirements.txt
└── .env.example
```

---

## Getting Started

### 1. Clone & install

```bash
git clone https://github.com/<your-username>/langgraph-market-research-agent.git
cd langgraph-market-research-agent
pip install -r requirements.txt
```

### 2. Configure API keys

```bash
cp .env.example .env
```

Open `.env` and fill in:

```env
GOOGLE_API_KEY=your_google_api_key_here   # required — https://aistudio.google.com/app/apikey
TAVILY_API_KEY=your_tavily_api_key_here   # optional — https://tavily.com
USE_TAVILY=true                            # set to false to use DuckDuckGo instead
```

> **No Tavily key?** Set `USE_TAVILY=false` — the system automatically falls back to DuckDuckGo Search at no cost.

### 3. Run

**Streamlit UI (recommended)**
```bash
streamlit run app.py
```
Then open [http://localhost:8501](http://localhost:8501).

**CLI**
```bash
python main.py "Electric vehicle market in Southeast Asia 2025"
```

---

## Key Concepts Demonstrated

- **LangGraph StateGraph** — stateful multi-step agent pipelines with typed shared state
- **Conditional edges** — dynamic routing between nodes (`APPROVED` → HITL, `REVISE` → Writer)
- **Human-in-the-Loop (HITL)** — `interrupt_before` pauses execution for human review
- **Checkpoint & Resume** — `MemorySaver` persists state across the interrupt/resume cycle
- **Tool Use** — agents call external APIs (web search) as part of their reasoning
- **Self-critique loop** — Reviewer Agent iteratively improves the report (up to N iterations)

---

## Example Output

Running the pipeline on `"AI market in Vietnam 2025"` produces a ~100-line structured report covering:

- Executive Summary
- Market Overview & size estimates
- Key Trends
- Key Players
- Opportunities & Challenges
- Conclusion & Recommendations

---

## License

MIT
