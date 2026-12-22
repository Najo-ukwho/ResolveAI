
from app.agents.llm import ask_llm


def draft_resolution(description, category, priority, evidence):
    context = "\n\n".join(
        f"{item['title']}: {item['text']}"
        for item in evidence
    )

    prompt = f"""
You are a cautious IT support assistant.

Use only the supplied troubleshooting notes.
Do not invent log findings or claim that you executed actions.
Never request passwords, MFA codes, or confidential information.
Do not recommend risky production changes.
If the evidence is insufficient, explain what information is needed
and recommend escalation.

Use these headings:
### Assessment
### Suggested checks
### Proposed response
### Escalation

Category: {category}
Priority: {priority}

Ticket:
{description}

Troubleshooting notes:
{context}
"""

    answer = ask_llm(prompt)

    if answer and answer.strip():
        return answer.strip()

    if not evidence:
        return (
            "### Assessment\n"
            f"The ticket was classified as **{category}** "
            f"with **{priority}** priority.\n\n"
            "### Suggested checks\n"
            "Insufficient troubleshooting evidence is available. "
            "Collect the timestamp, exact error message, and "
            "non-sensitive logs.\n\n"
            "### Proposed response\n"
            "The issue requires further investigation.\n\n"
            "### Escalation\n"
            "Refer the ticket to a support engineer for review."
        )

    checks = "\n".join(
        f"- **{item['title']}**: {item['text']}"
        for item in evidence
    )

    return (
        "### Assessment\n"
        f"Classified as **{category}** ({priority} priority).\n\n"
        "### Suggested checks\n"
        f"{checks}\n\n"
        "### Proposed response\n"
        "We are investigating. Please share the approximate time "
        "and any non-sensitive error code or request ID. "
        "Do not share passwords, one-time codes, or secrets.\n\n"
        "### Escalation\n"
        "A support engineer must review the evidence before "
        "changes are made to a live system."
    )
