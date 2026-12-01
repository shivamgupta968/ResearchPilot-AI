# Sample run 2 — Deliberately induced failure (illustrative trace)

Goal: Research recent developments in agentic AI. Fault injection: ON.

```text
PLAN: Parse goal -> Plan -> Gather evidence
TOOL Live Web Search [FAILED]: Controlled demo fault: simulated first-call timeout.
TOOL Live Web Search retry [RECOVERED]: Retry succeeded with a simplified query (when provider is reachable).
TOOL Calculator [SUCCESS]: Computed evidence-capacity metric
REPORT: Final report includes the failed attempt and successful recovery.
```

Reproduce this scenario by enabling the sidebar toggle. If the real provider is also offline, the retry will be recorded as failed instead.
