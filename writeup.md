# ResearchPilot AI — Design Write-up

**System:** ResearchPilot AI is an agentic research assistant that converts a natural-language goal into a visible plan, gathers live public-web evidence, runs a separate arithmetic tool, and returns an auditable report with source links.

**Design decisions:** The planner is deterministic and separated from orchestration so reviewers can inspect the plan before tool execution. The orchestrator owns tool sequencing, error capture, retry, and run status. Web search is performed at inference time to comply with the no-provided-dataset constraint. A restricted AST-based calculator supports simple arithmetic without `eval` or arbitrary code execution. A user-controlled fault injection makes failure recovery repeatable.

**Limitations:** The public DuckDuckGo HTML interface may throttle requests or change its markup. Search snippets are not full-page verification. Query generation is heuristic rather than LLM-based. The result-capacity percentage is operational metadata, not a measure of research quality.

**With more time:** Replace HTML scraping with a supported search API, fetch and cross-check primary sources, add run persistence and evaluation metrics, improve query planning, and optionally add an LLM planner with bounded tool permissions and human approval for consequential actions.
