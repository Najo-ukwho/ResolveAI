from app.agents.llm import ask_llm


def draft_resolution(description, category, priority, evidence):
    context = "\n\n".join(
        f"{item['title']}: {item['text']}" for item in evidence
    ) or "No relevant knowledge-base notes were found."

    prompt = f"""
You are a cautious IT support assistant.
Use the supplied notes as your primary evidence. Clearly label uncertainty.
Do not invent log findings or claim that you executed actions.
Never request passwords, MFA codes, API keys, tokens, connection strings, or confidential information.
Do not recommend risky production changes. Escalate before any live-system change.

Use these headings:
### Assessment
### Evidence considered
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
    if answer:
        return answer.strip()

    if not evidence:
        return (
            "### Assessment\n"
            f"The ticket was classified as **{category}** with **{priority}** priority.\n\n"
            "### Evidence considered\nNo matching knowledge-base evidence was found.\n\n"
            "### Suggested checks\nCollect the approximate timestamp, exact error message, affected feature, "
            "and non-sensitive request or error ID.\n\n"
            "### Proposed response\nThe issue needs further investigation before a reliable fix can be suggested.\n\n"
            "### Escalation\nRefer this ticket to a support engineer. No system changes have been made."
        )

    checks = "\n".join(f"- **{item['title']}**: {item['text']}" for item in evidence)
    return (
        "### Assessment\n"
        f"Classified as **{category}** ({priority} priority).\n\n"
        "### Evidence considered\nThe following internal troubleshooting notes were retrieved:\n\n"
        f"{checks}\n\n"
        "### Suggested checks\nConfirm the relevant symptoms and collect non-sensitive timestamps, error codes, "
        "and request IDs. Follow the organisation's approved runbooks.\n\n"
        "### Proposed response\nWe are investigating the issue. Please provide the approximate time and any "
        "non-sensitive error code or request ID. Do not share passwords, one-time codes, or secrets.\n\n"
        "### Escalation\nA support engineer must review the evidence before changes are made to a live system."
    )
