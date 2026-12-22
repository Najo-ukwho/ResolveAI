def review_resolution(resolution, evidence):
    if not evidence:
        return "Needs human review: no knowledge-base evidence was retrieved."
    text = resolution.lower()
    unsafe = ["share your password", "send your password", "bypass mfa", "disable security"]
    found = [phrase for phrase in unsafe if phrase in text]
    if found:
        return "Needs human review. Potentially unsafe instruction detected: " + ", ".join(found)
    return f"Basic evidence check: {len(evidence)} knowledge-base note(s) retrieved. Human approval is still required."
