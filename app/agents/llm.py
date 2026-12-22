from google import genai
from app.config import GEMINI_API_KEY, GEMINI_MODEL

def ask_llm(prompt):
    if not GEMINI_API_KEY:
        return None
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        return (response.text or "").strip() or None
    except Exception:
        return None
