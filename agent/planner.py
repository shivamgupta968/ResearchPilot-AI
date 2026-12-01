def create_plan(goal: str):
    """Return a visible, task-agnostic execution plan before any tool is called."""
    return [
        {"title":"Parse the goal","description":"Extract the subject, requested scope, constraints, and expected deliverable."},
        {"title":"Plan evidence gathering","description":"Create focused search queries that can retrieve current public information."},
        {"title":"Gather evidence","description":"Call the live web-search tool and capture titles, snippets, URLs, and provider errors."},
        {"title":"Analyze and validate","description":"Deduplicate sources, inspect available evidence, and use the calculator for transparent quantitative metadata."},
        {"title":"Recover and report","description":"Retry transient failures with a simpler query, then produce a structured report with sources and limitations."},
    ]
