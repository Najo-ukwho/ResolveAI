import json
from app.agents.llm import ask_llm

CATEGORIES = ["Application error", "Database connectivity", "Login/authentication"]

def classify_ticket(description):
    prompt = f"""Classify this ticket into exactly one category: {CATEGORIES}.
Assign priority Low, Medium, or High. Return only JSON with keys category and priority.
Ticket: {description}"""
    answer = ask_llm(prompt)
    if answer:
        try:
            data = json.loads(answer.replace("```json", "").replace("```", "").strip())
            if data.get("category") in CATEGORIES and data.get("priority") in {"Low", "Medium", "High"}:
                return data["category"], data["priority"]
        except (ValueError, TypeError):
            pass
    text = description.lower()
    if any(k in text for k in ["database", "postgres", "mysql", "sql", "connection refused", "db "]):
        category = "Database connectivity"
    elif any(k in text for k in ["login", "sign in", "sign-in", "password", "mfa", "authentication", "locked account", "credentials"]):
        category = "Login/authentication"
    else:
        category = "Application error"
    priority = "High" if any(k in text for k in ["production down", "all users", "data loss", "security breach"]) else "Medium"
    return category, priority
