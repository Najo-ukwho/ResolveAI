import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st
from app.database.store import init_db, create_ticket, save_analysis, list_tickets, update_status
from app.workflow.graph import run_ticket_workflow
from app.tools.knowledge_base import get_collection

st.set_page_config(page_title="ResolveAI", page_icon="🎫", layout="wide")
init_db()
get_collection()
st.title("🎫 ResolveAI")
st.caption("Agentic IT support ticket assistant · MVP")
st.warning("Demo only. Recommendations are not executed automatically; a human must review every proposed resolution.")

with st.sidebar:
    st.header("Supported issues")
    st.write("• Application errors\\n• Database connectivity\\n• Login/authentication")
    st.info("Add a Gemini API key to .env for LLM-powered triage and resolution. Fallback mode works without it.")

new_tab, history_tab = st.tabs(["➕ Submit ticket", "📋 Ticket history"])
with new_tab:
    description = st.text_area("Describe your technical issue",
        placeholder="Example: The application returns HTTP 500 when I try to sign in.", height=130)
    if st.button("Submit and investigate", type="primary", disabled=not description.strip()):
        with st.spinner("Running ticket workflow..."):
            ticket_id = create_ticket(description.strip())
            result = run_ticket_workflow(description.strip())
            save_analysis(ticket_id, result["category"], result["priority"],
                          result["resolution"], result["review"])
        st.success(f"Ticket #{ticket_id} analysed.")
        col1, col2 = st.columns(2)
        col1.metric("Category", result["category"])
        col2.metric("Priority", result["priority"])
        st.subheader("Retrieved knowledge")
        for item in result.get("evidence", []):
            with st.expander(item["title"]):
                st.write(item["text"])
        st.subheader("Proposed resolution")
        st.markdown(result["resolution"])
        st.subheader("Reviewer check")
        st.info(result["review"])
        st.caption("No system changes were made.")

with history_tab:
    tickets = list_tickets()
    if not tickets:
        st.info("No tickets submitted yet.")
    for ticket in tickets:
        with st.expander(f"#{ticket['id']} · {ticket['category'] or 'Pending'} · {ticket['status']}"):
            st.write(ticket["description"])
            st.write(f"**Priority:** {ticket['priority'] or 'Not assigned'}")
            if ticket["resolution"]:
                st.markdown(ticket["resolution"])
            if ticket["review"]:
                st.info(ticket["review"])
            statuses = ["Open", "In Review", "Resolved"]
            status = st.selectbox("Status", statuses, index=statuses.index(ticket["status"]),
                                  key=f"status_{ticket['id']}")
            if st.button("Save status", key=f"save_{ticket['id']}"):
                update_status(ticket["id"], status)
                st.success("Status saved. Rerun the app to refresh the list.")
