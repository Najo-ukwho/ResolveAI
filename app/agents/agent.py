"""Decision-making layer for the bounded ResolveAI agent."""
import json
import re
from app.agents.llm import ask_llm

ALLOWED_ACTIONS = {
    "search_knowledge",
    "request_information",
    "draft_resolution",
    "escalate",
}


def _extract_json(text: str) -> dict | None:
    """Parse plain JSON or JSON wrapped in Markdown fences."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        value = json.loads(cleaned)
        return value if isinstance(value, dict) else None
    except (ValueError, TypeError):
        return None


def choose_next_action(state: dict) -> dict:
    """Ask Gemini what the agent should do next; validate its decision."""
    evidence = state.get("evidence", [])
    trace = state.get("agent_trace", [])
    iteration = state.get("iteration", 0)
    max_iterations = state.get("max_iterations", 4)

    # Never allow the model to exceed the application's hard iteration limit.
    if iteration >= max_iterations:
        return {
            "action": "draft_resolution" if evidence else "escalate",
            "query": state["description"],
            "reason": "Maximum investigation steps reached.",
        }

    evidence_text = "\n".join(
        f"- {item['title']}: {item['text'][:500]}" for item in evidence
    ) or "No evidence retrieved yet."

    history_text = "\n".join(
        f"- {item.get('action')}: {item.get('reason', '')}"
        for item in trace
    ) or "No actions taken yet."

    prompt = f"""
You are the planning component of ResolveAI, a bounded IT support assistant.
Choose exactly ONE next action. You may only recommend and retrieve information;
you cannot execute commands or change real systems.

Allowed actions:
1. search_knowledge: search the internal troubleshooting knowledge base.
2. request_information: ask the ticket reporter for missing, non-secret details.
3. draft_resolution: prepare a cautious recommendation using available evidence.
4. escalate: recommend review by a human support engineer.

Rules:
- If evidence is missing or insufficient, search the knowledge base using a useful query.
- You may search more than once with a refined query, but do not repeat an identical search.
- If the ticket lacks details needed for safe diagnosis, request non-sensitive information.
- Never request passwords, API keys, tokens, MFA codes, connection strings, or other secrets.
- Draft only when enough relevant evidence exists, or when a cautious response can explain uncertainty.
- Escalate suspected security incidents, data loss, or high-risk production changes.
- Do not claim that you inspected logs or changed a system.
- Return JSON only with keys: action, query, reason.
- query should be a short search query for search_knowledge, or an empty string otherwise.

Ticket category: {state.get('category', 'Unknown')}
Priority: {state.get('priority', 'Medium')}
Ticket:
{state['description']}

Evidence so far:
{evidence_text}

Previous agent actions:
{history_text}

Investigation step: {iteration + 1} of {max_iterations}
"""

    answer = ask_llm(prompt)
    parsed = _extract_json(answer) if answer else None

    if parsed:
        action = parsed.get("action")
        if action in ALLOWED_ACTIONS:
            return {
                "action": action,
                "query": str(parsed.get("query", "")).strip()[:500],
                "reason": str(parsed.get("reason", "Model-selected next step."))[:500],
            }

    # Deterministic fallback keeps the application functional without Gemini.
    if not evidence:
        return {
            "action": "search_knowledge",
            "query": state["description"],
            "reason": "Fallback plan: retrieve relevant troubleshooting notes.",
        }
    return {
        "action": "draft_resolution",
        "query": "",
        "reason": "Fallback plan: draft from the evidence already retrieved.",
    }
