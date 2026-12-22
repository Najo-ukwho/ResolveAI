import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dotenv import load_dotenv
load_dotenv()

import streamlit as st

from app.database.store import init_db, create_ticket, save_analysis, list_tickets, update_status
from app.workflow.graph import run_ticket_workflow
from app.tools.knowledge_base import get_collection

st.set_page_config(page_title="ResolveAI", page_icon="🎫", layout="wide")
init_db()
get_collection()

st.title("🎫 ResolveAI")
st.caption("Bounded agentic IT support ticket assistant · human-supervised demo")
st.warning(
    "Demo only. The agent can choose and repeat approved information-retrieval steps, "
    "but it does not execute commands or modify production systems. A human must review recommendations."
)

with st.sidebar:
    st.header("Supported issues")
    st.markdown("- Application errors\n- Database connectivity\n- Login/authentication")
    if os.getenv("GEMINI_API_KEY"):
        st.success("Gemini API key detected.")
        st.caption("Model: " + os.getenv("GEMINI_MODEL", "Not specified"))
    else:
        st.info("Gemini API key not detected. Deterministic fallback behaviour will be used.")
    st.caption("Maximum agent investigation steps: 4")

new_tab, history_tab = st.tabs(["➕ Submit ticket", "📋 Ticket history"])

with new_tab:
    description = st.text_area(
        "Describe your technical issue",
        placeholder="Example: The application returns HTTP 500 when I try to sign in.",
        height=130,
    )

    if st.button("Submit and investigate", type="primary", disabled=not description.strip()):
        try:
            with st.spinner("The agent is deciding which approved tool to use..."):
                ticket_id = create_ticket(description.strip())
                result = run_ticket_workflow(description.strip())
                save_analysis(
                    ticket_id,
                    result.get("category", "Unknown"),
                    result.get("priority", "Medium"),
                    result.get("resolution", "No resolution was produced."),
                    result.get("review", "Human review required."),
                )

            st.success(f"Ticket #{ticket_id} analysed.")
            col1, col2 = st.columns(2)
            col1.metric("Category", result.get("category", "Unknown"))
            col2.metric("Priority", result.get("priority", "Unknown"))

            st.subheader("Agent decision trace")
            trace = result.get("agent_trace", [])
            if trace:
                for step in trace:
                    with st.expander(
                        f"Step {step.get('step', '?')} · {step.get('action', 'action')}",
                        expanded=True,
                    ):
                        if step.get("query"):
                            st.write("**Search query:**", step["query"])
                        st.write("**Reason:**", step.get("reason", "Not provided"))
                        st.write("**Outcome:**", step.get("result", "No outcome recorded"))
            else:
                st.info("No agent actions were recorded.")

            st.subheader("Retrieved knowledge")
            evidence = result.get("evidence", [])
            if evidence:
                for item in evidence:
                    with st.expander(item["title"]):
                        st.write(item["text"])
            else:
                st.info("No matching troubleshooting information found.")

            st.subheader("Proposed resolution")
            st.markdown(result.get("resolution", "No resolution was produced."))

            st.subheader("Reviewer check")
            st.info(result.get("review", "Human review required."))
            st.caption("No system changes were made.")

        except Exception as error:
            st.error("The ticket could not be processed. Check the terminal for the technical error.")
            st.exception(error)

with history_tab:
    tickets = list_tickets()
    if not tickets:
        st.info("No tickets submitted yet.")

    for ticket in tickets:
        with st.expander(
            f"#{ticket['id']} · {ticket['category'] or 'Pending'} · {ticket['status']}"
        ):
            st.write(ticket["description"])
            st.write(f"**Priority:** {ticket['priority'] or 'Not assigned'}")
            if ticket["resolution"]:
                st.markdown(ticket["resolution"])
            if ticket["review"]:
                st.info(ticket["review"])
            statuses = ["Open", "In Review", "Resolved"]
            status = st.selectbox(
                "Status",
                statuses,
                index=statuses.index(ticket["status"]),
                key=f"status_{ticket['id']}",
            )
            if st.button("Save status", key=f"save_{ticket['id']}"):
                update_status(ticket["id"], status)
                st.success("Status saved. Rerun the app to refresh the list.")
