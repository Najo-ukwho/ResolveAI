from app.agents.agent import choose_next_action


def test_fallback_searches_when_no_evidence(monkeypatch):
    monkeypatch.setattr("app.agents.agent.ask_llm", lambda prompt: None)
    state = {
        "description": "PostgreSQL connection refused",
        "category": "Database connectivity",
        "priority": "Medium",
        "evidence": [],
        "agent_trace": [],
        "iteration": 0,
        "max_iterations": 4,
    }
    result = choose_next_action(state)
    assert result["action"] == "search_knowledge"


def test_fallback_drafts_when_evidence_exists(monkeypatch):
    monkeypatch.setattr("app.agents.agent.ask_llm", lambda prompt: None)
    state = {
        "description": "Database connection timeout",
        "category": "Database connectivity",
        "priority": "Medium",
        "evidence": [{"title": "DB note", "text": "Check network rules."}],
        "agent_trace": [],
        "iteration": 1,
        "max_iterations": 4,
    }
    result = choose_next_action(state)
    assert result["action"] == "draft_resolution"


def test_iteration_limit_prevents_more_search(monkeypatch):
    monkeypatch.setattr("app.agents.agent.ask_llm", lambda prompt: None)
    state = {
        "description": "Database issue",
        "category": "Database connectivity",
        "priority": "Medium",
        "evidence": [],
        "agent_trace": [],
        "iteration": 4,
        "max_iterations": 4,
    }
    result = choose_next_action(state)
    assert result["action"] == "escalate"
