# ResolveAI — Bounded Agentic IT Support Assistant

ResolveAI is a human-supervised IT support ticket assistant built with Python, LangGraph, Gemini, ChromaDB, SQLite, and Streamlit.

The upgraded workflow is **bounded and tool-using**: after classifying a ticket, the agent selects an approved next step, can search the troubleshooting knowledge base more than once, and then drafts a recommendation, requests non-sensitive information, or escalates to a human.

## What makes this version more agentic?

- The next action is selected dynamically by the planning component rather than following only a fixed triage → retrieval → resolution chain.
- The agent has a small approved tool set: knowledge retrieval, request-more-information, draft recommendation, and escalation.
- LangGraph loops back to the decision node after retrieval, allowing another investigation step.
- A hard limit of four investigation steps prevents an unbounded loop.
- The dashboard displays the agent's action trace.

This is a **bounded agentic assistant**, not an unrestricted autonomous IT operator.

## Safety boundary

ResolveAI does not connect to production servers, inspect live logs, run shell commands, modify databases, change network settings, reset accounts, or execute remediation. It only works with the ticket text and the local seeded knowledge base. Its reviewer is a lightweight phrase/evidence check, not a complete security or factual verification system. Human review remains necessary.

## Supported categories

- Application errors
- Database connectivity
- Login/authentication

## Architecture

1. Streamlit receives a ticket and stores its initial record in SQLite.
2. Triage assigns a category and priority.
3. The agent planner chooses an approved action.
4. The tool executor performs the selected action.
5. If the action was knowledge retrieval, the graph loops to the planner with the new evidence.
6. The agent eventually drafts a recommendation, requests more information, or escalates.
7. A lightweight reviewer check runs, and the dashboard displays the trace and result.

## Project structure

```text
ResolveAI/
├── app/
│   ├── agents/
│   │   ├── agent.py             # LLM-based next-action selection
│   │   ├── llm.py               # Gemini API wrapper
│   │   ├── triage.py            # Ticket category and priority
│   │   ├── resolver.py          # Grounded resolution drafting
│   │   └── reviewer.py          # Basic evidence/unsafe-phrase check
│   ├── database/
│   │   └── store.py             # SQLite ticket storage
│   ├── tools/
│   │   └── knowledge_base.py    # ChromaDB retrieval tool
│   ├── workflow/
│   │   └── graph.py             # LangGraph conditional loop
│   └── config.py
├── frontend/
│   └── dashboard.py             # Streamlit UI and agent trace
├── tests/
├── .env.example
├── requirements.txt
└── README.md
```

## Setup on Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a root-level `.env` file:

```env
GEMINI_API_KEY=your_real_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Never commit `.env` or share your API key.

Run:

```powershell
streamlit run frontend/dashboard.py
```

## Suggested tests

Try one ticket from each category:

- Database: “PostgreSQL connection refused after the application deployment.”
- Application: “The website returns HTTP 500 when I open the dashboard.”
- Authentication: “My account is locked and login keeps failing.”

Check that the agent trace shows its selected actions and that it eventually produces a recommendation or asks for more information.

## Limitations and next steps

- The seeded knowledge base contains only five troubleshooting notes.
- Agent planning depends on Gemini when an API key is configured; deterministic fallback behaviour is used otherwise.
- The reviewer is not a complete safety classifier or factual verifier.
- There is no external ticketing-system integration or live diagnostic tool.
- A future production version would need authenticated tools, permissions, audit logs, approval gates, comprehensive evaluation, and operational monitoring.
