"""Small Gemini wrapper used by ResolveAI agents."""
from google import genai
from app.config import GEMINI_API_KEY, GEMINI_MODEL



def ask_llm(prompt: str) -> str | None:
    """Return model text, or None when Gemini is not configured/available."""
    if not GEMINI_API_KEY:
        return None

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
        )
        text = getattr(response, "text", None)
        return text.strip() if text and text.strip() else None

    except Exception as e:
        print(f"Gemini API error: {type(e).__name__}: {e}")
        return None
