def review_resolution(resolution, evidence):
    """A lightweight deterministic check, not a full safety classifier."""
    if not evidence:
        return "Needs human review: no knowledge-base evidence was retrieved."

    text = resolution.lower()
    unsafe = [
        "share your password",
        "send your password",
        "bypass mfa",
        "disable security",
        "paste your api key",
        "share your token",
    ]
    found = [phrase for phrase in unsafe if phrase in text]
    if found:
        return "Needs human review. Potentially unsafe instruction detected: " + ", ".join(found)

    return (
        f"Basic evidence check: {len(evidence)} knowledge-base note(s) retrieved. "
        "This is not a full factual or safety verification. Human approval is still required."
    )
