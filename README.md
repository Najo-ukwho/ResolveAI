# ResolveAI — Agentic IT Support Ticket Assistant

A portfolio MVP that accepts support tickets, classifies them into three issue types, retrieves troubleshooting guidance, drafts a resolution, and performs a basic evidence check for human review.

## Supported tickets
1. Application errors (such as HTTP 500)
2. Database connectivity issues
3. Login and authentication failures

## Workflow
Ticket submission → LangGraph triage → ChromaDB knowledge retrieval → resolution draft → evidence review → human status update.

This demo does not connect to real infrastructure or execute fixes. Never add passwords, private customer data, or confidential runbooks to this repository.

## Setup
Python 3.10+ recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Optionally copy `.env.example` to `.env` and add a Gemini API key from Google AI Studio. Without a key, keyword-based triage and safe fallback resolutions still work.

```bash
streamlit run frontend/dashboard.py
```

## Next steps
Improve tests, add richer evaluation, authentication, audit logs, monitoring, and stronger approval policies before considering production use.
