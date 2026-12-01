from pathlib import Path
import json
import sys
import traceback

from agent.orchestrator import ResearchAgent
from agent.report import to_markdown

ROOT = Path(__file__).resolve().parent
checks = []

def check(name, passed, detail=""):
    checks.append((name, bool(passed), detail))
    print(("PASS" if passed else "FAIL") + " | " + name + (f" | {detail}" if detail else ""))

print("\n========== RESEARCHPILOT AI SUBMISSION AUDIT ==========\n")

# 1. Required source and documentation files
required = [
    "app.py",
    "agent/__init__.py",
    "agent/planner.py",
    "agent/tools.py",
    "agent/orchestrator.py",
    "agent/report.py",
    "tests/test_agent.py",
    "requirements.txt",
    "README.md",
    "docs/architecture.mmd",
    "writeup.md",
    "sample_runs/01_normal_run.md",
    "sample_runs/02_failure_recovery.md",
    "sample_runs/03_provider_unavailable.md",
]

for name in required:
    check(f"File: {name}", (ROOT / name).is_file())

# 2. README basic setup/run documentation
readme = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").exists() else ""
check("README has setup/run instructions",
      "install" in readme.lower() and ("streamlit run" in readme.lower() or "python" in readme.lower()))

# 3. Architecture diagram and write-up
diagram = (ROOT / "docs/architecture.mmd").read_text(encoding="utf-8") if (ROOT / "docs/architecture.mmd").exists() else ""
writeup = (ROOT / "writeup.md").read_text(encoding="utf-8") if (ROOT / "writeup.md").exists() else ""
check("Architecture diagram has content", len(diagram.strip()) > 30)
check("Write-up has content", len(writeup.strip()) > 100)
check("Three sample run transcripts exist",
      all((ROOT / f"sample_runs/{x}").is_file() for x in [
          "01_normal_run.md", "02_failure_recovery.md", "03_provider_unavailable.md"
      ]))

# 4. Normal live research run
print("\n--- NORMAL LIVE RESEARCH TEST ---")
try:
    agent = ResearchAgent(max_results=3, induce_failure=False)
    result = agent.run("Research recent developments in agentic AI and identify important trends.")
    trace_tools = {x.get("tool", "").lower() for x in result.get("trace", [])}
    check("Normal run returns a status", result.get("status") in ("completed", "partial"), result.get("status"))
    check("Visible execution plan has steps", len(result.get("plan", [])) >= 3)
    check("Web search tool appears in trace", any("search" in x for x in trace_tools))
    check("Calculator tool appears in trace", any("calculator" in x for x in trace_tools))
    check("Structured report exists", isinstance(result.get("report"), dict))
    check("Findings are present", len(result.get("report", {}).get("findings", [])) > 0)
    md = to_markdown(result)
    check("Markdown report can be generated", isinstance(md, str) and len(md) > 50)
    json.dumps(result, ensure_ascii=False)
    check("Result can be serialized to JSON", True)
    print("Normal run status:", result.get("status"))
    print("Sources returned:", len(result.get("sources", [])))
    print("Tool calls:", result.get("metrics", {}).get("tool_calls"))
except Exception as e:
    check("Normal live research run", False, repr(e))
    traceback.print_exc()


# 5. Deliberately induced failure and deterministic recovery
print()
print("--- FAILURE RECOVERY TEST ---")
try:
    import agent.orchestrator as orchestrator

    original_search = orchestrator.web_search

    def mocked_search(query, max_results):
        return [{
            "title": "Mock research result",
            "snippet": "Deterministic test evidence for retry recovery.",
            "url": "https://example.com/research-test"
        }]

    orchestrator.web_search = mocked_search
    try:
        agent = ResearchAgent(max_results=3, induce_failure=True)
        result = agent.run("Research agentic AI trends and reliable sources.")
    finally:
        orchestrator.web_search = original_search

    trace = result.get("trace", [])
    failed_event = any(x.get("status") == "failed" for x in trace)
    recovered_event = any(x.get("status") == "recovered" for x in trace)

    check("Controlled failure was recorded", failed_event)
    check("Retry/recovery was recorded", recovered_event)
    check("Failure run returns structured report", isinstance(result.get("report"), dict))
    check("Recovered source is present", len(result.get("sources", [])) > 0)
    print("Failure test status:", result.get("status"))
    print("Recoveries:", result.get("metrics", {}).get("recoveries"))
except Exception as e:
    check("Failure recovery test", False, repr(e))
    traceback.print_exc()

# 6. Final audit summary
passed = sum(1 for _, ok, _ in checks if ok)
failed = len(checks) - passed

print("\n========== AUDIT SUMMARY ==========")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Total:  {len(checks)}")

if failed:
    print("\nSome checks need attention. Review the FAIL lines above.")
    sys.exit(1)
else:
    print("\nAll audit checks passed.")
