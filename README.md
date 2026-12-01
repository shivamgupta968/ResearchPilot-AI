# ResearchPilot AI — Agentic Research Assistant

A modular Python agent that accepts a natural-language research goal, creates a visible execution plan, calls two distinct tools (live web search and a constrained calculator), recovers from tool failures, and exports a structured report.

## Assignment requirement coverage

| Take-home requirement | Where it is implemented |
|---|---|
| High-level natural-language goal | `app.py` Streamlit UI |
| Autonomous decomposition / visible plan | `agent/planner.py` |
| Step-by-step tool orchestration | `agent/orchestrator.py` |
| Two distinct tools | `agent/tools.py`: live web search + calculator |
| Deliberately induced failure and recovery | Sidebar toggle + retry path in orchestrator |
| Structured final output | JSON and Markdown downloads |
| No fixed dataset | Live public web search at inference time |
| README, architecture, transcripts, design write-up | This README, `docs/`, `sample_runs/` |

## Architecture

```mermaid
flowchart TD
  A[User goal] --> B[Streamlit interface]
  B --> C[Planner: visible task steps]
  C --> D[Agent orchestrator]
  D --> E[Live Web Search tool]
  E -->|timeout / invalid result| F[Recovery: simplify query and retry]
  F --> E
  D --> G[Calculator tool]
  E --> H[Validate and deduplicate sources]
  G --> H
  H --> I[Structured report builder]
  I --> J[UI + JSON / Markdown exports]
```

A rendered diagram is also provided in `docs/architecture.mmd`.

## Local setup — Windows PowerShell

```powershell
py -3 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pytest -q
streamlit run app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`).

## Demonstrate failure recovery

1. Open the app sidebar.
2. Turn on **Demonstrate failure recovery**.
3. Submit a goal.
4. The first web-search call deliberately raises a controlled timeout.
5. The orchestrator records the failure, simplifies the query, retries, and labels a successful retry `RECOVERED`.
6. If the provider is unavailable for both attempts, the agent returns a partial report and records both failures; it does not fabricate evidence.

## Live deployment — Streamlit Community Cloud

1. Push this repository to GitHub.
2. Sign in at https://share.streamlit.io with GitHub.
3. Create app → select repository → branch `main` → main file `app.py`.
4. Deploy. No secret/API key is required.

Official deployment guide: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy

## Testing

Run `pytest -q`. Unit tests cover arithmetic safety, rejection of arbitrary code, induced failure recovery, and graceful provider failure. Live provider behavior should additionally be tested manually because external availability can change.

## Design decisions, limitations, and future work

The planner is deterministic and inspectable, keeping its execution plan separate from tool execution. The orchestrator owns retries and status reporting. Live search avoids a supplied dataset or fabricated static findings. A restricted AST calculator avoids executing arbitrary Python code. The controlled failure toggle makes resilience reproducible for reviewers.

Limitations: the DuckDuckGo HTML interface is public and may throttle requests or change markup; snippets are not full-page verification; query generation is heuristic rather than LLM-driven; and the calculator's result-capacity metric is not a quality score. A production system should use a supported search API, fetch and cross-check primary sources, add persistent run history, evaluate factual grounding, and introduce an LLM planner with bounded tool permissions.

See `writeup.md` for the one-page design note and `sample_runs/` for three clearly labelled illustrative transcripts.
