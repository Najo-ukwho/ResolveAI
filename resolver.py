from app.agents.llm import ask_llm

def draft_resolution(description, category, priority, evidence):
    context = "\\n\\n".join(f"{x['title']}: {x['text']}" for x in evidence)
    prompt = f"""You are a cautious IT support assistant. Use only the supplied notes.
Do not invent log findings, claim you executed actions, request passwords or MFA codes, or recommend risky production changes.
If evidence is insufficient, say what is needed and recommend escalation.
Use headings: Assessment, Suggested checks, Proposed response, Escalation.
Category: {category}; priority: {priority}
Ticket: {description}
Notes: {context}"""
    answer = ask_llm(prompt)
    if answer:
        return answer
    if not evidence:
        return "Insufficient troubleshooting evidence. Collect a timestamp, exact error and non-sensitive logs, then escalate."
    checks = "\\n".join(f"- **{x['title']}**: {x['text']}" for x in evidence)
    return (f"### Assessment\\nClassified as **{category}** ({priority} priority).\\n\\n"
            f"### Suggested checks\\n{checks}\\n\\n"
            "### Proposed response\\nWe are investigating. Please share the approximate time and any non-sensitive error code or request ID. Do not share passwords, one-time codes or secrets.\\n\\n"
            "### Escalation\\nA support engineer must review the evidence before changes are made to a live system.")
