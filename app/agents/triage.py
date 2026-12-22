
import json
from app.agents.llm import ask_llm

CATEGORIES = [
    "Application error",
    "Database connectivity",
    "Login/authentication"
]


def classify_ticket(description):
    prompt = f"""
You are an IT support ticket classification agent.

Classify the ticket into exactly ONE of these categories:

1. Application error:
   - Application crashes or freezes.
   - HTTP 500 or other server-side application errors.
   - Unexpected application behaviour.
   - Errors following a software deployment.

2. Database connectivity:
   - Database connection failures.
   - Database timeouts.
   - SQL errors or database authentication failures.
   - Database server unavailable.

3. Login/authentication:
   - Invalid username or password.
   - MFA or authentication failures.
   - Locked accounts.
   - Login session or access permission problems.

IMPORTANT CLASSIFICATION RULES:
- HTTP 500 and application crashes belong to Application error,
  even when they occur during login.
- Use Login/authentication when the actual problem is
  credentials, account access, or authentication.
- Use Database connectivity when the main problem is
  connecting to or querying a database.

Assign a priority:
- High: Critical production functionality unavailable,
  widespread failures, data loss, or security incidents.
- Medium: A significant feature is affected, but the
  application is still partially usable.
- Low: Minor inconvenience with a reasonable workaround.

Return ONLY valid JSON with these keys:
category and priority.

Ticket:
{description}

Allowed categories: {CATEGORIES}
Allowed priorities: Low, Medium, High.
"""

    answer = ask_llm(prompt)

    if answer:
        try:
            data = json.loads(
                answer.replace("```json", "")
                .replace("```", "")
                .strip()
            )

            if (
                data.get("category") in CATEGORIES
                and data.get("priority") in {"Low", "Medium", "High"}
            ):
                return data["category"], data["priority"]

        except (ValueError, TypeError, AttributeError):
            pass

    # Fallback classification
    text = description.lower()

    if any(k in text for k in [
        "database", "postgres", "mysql", "sql",
        "connection refused", "db "
    ]):
        category = "Database connectivity"

    elif any(k in text for k in [
        "http 500", "http 502", "http 503",
        "http 504", "server error", "application crash",
        "application error"
    ]):
        category = "Application error"

    elif any(k in text for k in [
        "login", "sign in", "sign-in", "password",
        "mfa", "authentication", "locked account",
        "credentials"
    ]):
        category = "Login/authentication"

    else:
        category = "Application error"

    priority = (
        "High"
        if any(k in text for k in [
            "production down", "all users",
            "data loss", "security breach"
        ])
        else "Medium"
    )

    return category, priority
