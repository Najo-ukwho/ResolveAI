
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dotenv import load_dotenv
load_dotenv()

import streamlit as st

from app.database.store import (
    init_db,
    create_ticket,
    save_analysis,
    list_tickets,
    update_status
)
from app.workflow.graph import run_ticket_workflow
from app.tools.knowledge_base import get_collection


st.set_page_config(
    page_title="ResolveAI",
    page_icon="🎫",
    layout="wide"
)

init_db()
get_collection()

st.title("🎫 ResolveAI")
st.caption("Agentic IT support ticket assistant · MVP")

st.warning(
    "Demo only. Recommendations are not executed automatically; "
    "a human must review every proposed resolution."
)


# Sidebar
with st.sidebar:
    st.header("Supported issues")

    st.markdown("""
    - Application errors
    - Database connectivity
    - Login/authentication
    """)

    if os.getenv("GEMINI_API_KEY"):
        st.success("Gemini API key detected.")
        st.caption(
            "Model: " +
            os.getenv("GEMINI_MODEL", "Not specified")
        )
    else:
        st.info(
            "Gemini API key not detected. "
            "The application will use fallback responses."
        )


# Main tabs
new_tab, history_tab = st.tabs(
    ["➕ Submit ticket", "📋 Ticket history"]
)


# Submit ticket
with new_tab:

    description = st.text_area(
        "Describe your technical issue",
        placeholder=(
            "Example: The application returns HTTP 500 "
            "when I try to sign in."
        ),
        height=130
    )

    if st.button(
        "Submit and investigate",
        type="primary",
        disabled=not description.strip()
    ):

        try:
            with st.spinner("Running ticket workflow..."):

                ticket_id = create_ticket(description.strip())

                result = run_ticket_workflow(
                    description.strip()
                )

                save_analysis(
                    ticket_id,
                    result["category"],
                    result["priority"],
                    result["resolution"],
                    result["review"]
                )

            st.success(f"Ticket #{ticket_id} analysed.")

            col1, col2 = st.columns(2)

            col1.metric(
                "Category",
                result["category"]
            )

            col2.metric(
                "Priority",
                result["priority"]
            )

            st.subheader("Retrieved knowledge")

            evidence = result.get("evidence", [])

            if evidence:
                for item in evidence:
                    with st.expander(item["title"]):
                        st.write(item["text"])
            else:
                st.info(
                    "No matching troubleshooting information found."
                )

            st.subheader("Proposed resolution")
            st.markdown(result["resolution"])

            st.subheader("Reviewer check")
            st.info(result["review"])

            st.caption("No system changes were made.")

        except Exception as error:
            st.error(
                "The ticket could not be processed. "
                "Please check the terminal for the technical error."
            )
            st.exception(error)


# Ticket history
with history_tab:

    tickets = list_tickets()

    if not tickets:
        st.info("No tickets submitted yet.")

    for ticket in tickets:

        with st.expander(
            f"#{ticket['id']} · "
            f"{ticket['category'] or 'Pending'} · "
            f"{ticket['status']}"
        ):

            st.write(ticket["description"])

            st.write(
                f"**Priority:** "
                f"{ticket['priority'] or 'Not assigned'}"
            )

            if ticket["resolution"]:
                st.markdown(ticket["resolution"])

            if ticket["review"]:
                st.info(ticket["review"])

            statuses = [
                "Open",
                "In Review",
                "Resolved"
            ]

            status = st.selectbox(
                "Status",
                statuses,
                index=statuses.index(ticket["status"]),
                key=f"status_{ticket['id']}"
            )

            if st.button(
                "Save status",
                key=f"save_{ticket['id']}"
            ):
                update_status(ticket["id"], status)

                st.success(
                    "Status saved. Rerun the app to refresh the list."
                )
