import pytest
from agent.tools import calculator
from agent.orchestrator import ResearchAgent

def test_calculator_arithmetic():
    assert calculator("2 + 3 * 4") == 14
    assert calculator("(10 - 4) / 2") == 3

def test_calculator_rejects_code():
    with pytest.raises((ValueError,SyntaxError)):
        calculator("__import__('os').system('echo unsafe')")

def test_agent_failure_recovery(monkeypatch):
    calls=[]
    def fake_search(query,max_results):
        calls.append(query)
        return [{"title":"Example source","url":"https://example.com/article","snippet":"Evidence snippet"}]
    monkeypatch.setattr("agent.orchestrator.web_search",fake_search)
    agent=ResearchAgent(max_results=3,induce_failure=True)
    result=agent.run("Research agentic AI trends")
    assert result["status"]=="completed"
    assert any(x["status"]=="recovered" for x in result["trace"])
    assert len(result["sources"])==1
    assert len(calls)==1

def test_agent_reports_provider_failure(monkeypatch):
    def broken(*args,**kwargs): raise TimeoutError("offline")
    monkeypatch.setattr("agent.orchestrator.web_search",broken)
    result=ResearchAgent(max_results=3).run("Research agentic AI trends")
    assert result["status"]=="partial"
    assert result["sources"]==[]
    assert any(x["status"]=="failed" for x in result["trace"])
