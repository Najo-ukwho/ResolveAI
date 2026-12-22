"""Bounded tool-using agent workflow built with LangGraph."""
from typing import TypedDict, Any
from langgraph.graph import StateGraph, END

from app.agents.agent import choose_next_action
from app.agents.triage import classify_ticket
from app.agents.resolver import draft_resolution
from app.agents.reviewer import review_resolution
from app.tools.knowledge_base import search_knowledge


class TicketState(TypedDict, total=False):
    description: str
    category: str
    priority: str
    evidence: list[dict[str, str]]
    resolution: str
    review: str
    action: str
    action_query: str
    action_reason: str
    iteration: int
    max_iterations: int
    agent_trace: list[dict[str, Any]]
    needs_information: bool


def triage_node(state):
    category, priority = classify_ticket(state["description"])
    return {
        "category": category,
        "priority": priority,
        "evidence": [],
        "iteration": 0,
        "max_iterations": 4,
        "agent_trace": [],
    }


def decide_node(state):
    decision = choose_next_action(state)
    return {
        "action": decision["action"],
        "action_query": decision.get("query", ""),
        "action_reason": decision.get("reason", ""),
        "iteration": state.get("iteration", 0) + 1,
    }


def execute_tool_node(state):
    action = state.get("action")
    trace = list(state.get("agent_trace", []))
    evidence = list(state.get("evidence", []))
    update = {}

    if action == "search_knowledge":
        query = state.get("action_query") or state["description"]
        new_items = search_knowledge(
            query=query,
            category=state.get("category"),
            n_results=3,
        )
        # Avoid duplicate notes when the agent performs a refined second search.
        existing = {(item.get("title"), item.get("text")) for item in evidence}
        for item in new_items:
            key = (item.get("title"), item.get("text"))
            if key not in existing:
                evidence.append(item)
                existing.add(key)

        trace.append({
            "step": state.get("iteration", 1),
            "action": "search_knowledge",
            "query": query,
            "reason": state.get("action_reason", ""),
            "result": f"{len(new_items)} note(s) returned; {len(evidence)} unique note(s) available.",
        })
        update["evidence"] = evidence

    elif action == "request_information":
        resolution = (
            "### Assessment\n"
            f"The ticket is classified as **{state.get('category')}** "
            f"with **{state.get('priority')}** priority.\n\n"
            "### Information needed\n"
            "Please provide the approximate time the issue occurred, the exact visible error message, "
            "the affected feature, and any non-sensitive request or error ID.\n\n"
            "**Do not share passwords, MFA codes, API keys, tokens, or connection strings.**\n\n"
            "### Escalation\nA support engineer should review the ticket after these details are collected."
        )
        trace.append({
            "step": state.get("iteration", 1),
            "action": "request_information",
            "reason": state.get("action_reason", ""),
            "result": "Requested non-sensitive diagnostic details.",
        })
        update.update({"resolution": resolution, "needs_information": True})

    elif action == "draft_resolution":
        resolution = draft_resolution(
            state["description"],
            state.get("category", "Unknown"),
            state.get("priority", "Medium"),
            evidence,
        )
        trace.append({
            "step": state.get("iteration", 1),
            "action": "draft_resolution",
            "reason": state.get("action_reason", ""),
            "result": "Prepared a recommendation for human review.",
        })
        update["resolution"] = resolution

    else:  # escalate, including an invalid/unknown action
        resolution = (
            "### Assessment\nThe agent recommends escalation to a human support engineer.\n\n"
            "### Reason\n"
            f"{state.get('action_reason') or 'The issue requires human investigation.'}\n\n"
            "### Safety\nNo commands were executed and no production systems were changed."
        )
        trace.append({
            "step": state.get("iteration", 1),
            "action": "escalate",
            "reason": state.get("action_reason", ""),
            "result": "Recommended human escalation.",
        })
        update["resolution"] = resolution

    update["agent_trace"] = trace
    return update


def route_after_tool(state):
    if state.get("resolution"):
        return "review"
    if state.get("iteration", 0) >= state.get("max_iterations", 4):
        return "force_finish"
    return "decide"


def force_finish_node(state):
    """Safety stop if the investigation limit is reached without a final answer."""
    resolution = draft_resolution(
        state["description"],
        state.get("category", "Unknown"),
        state.get("priority", "Medium"),
        state.get("evidence", []),
    )
    trace = list(state.get("agent_trace", []))
    trace.append({
        "step": state.get("iteration", 0),
        "action": "iteration_limit",
        "reason": "The maximum number of agent investigation steps was reached.",
        "result": "Stopped further tool use and produced a bounded recommendation.",
    })
    return {"resolution": resolution, "agent_trace": trace}


def review_node(state):
    return {
        "review": review_resolution(
            state.get("resolution", ""),
            state.get("evidence", []),
        )
    }


def build_graph():
    graph = StateGraph(TicketState)
    graph.add_node("triage", triage_node)
    graph.add_node("decide", decide_node)
    graph.add_node("execute_tool", execute_tool_node)
    graph.add_node("force_finish", force_finish_node)
    graph.add_node("review", review_node)

    graph.set_entry_point("triage")
    graph.add_edge("triage", "decide")
    graph.add_edge("decide", "execute_tool")
    graph.add_conditional_edges(
        "execute_tool",
        route_after_tool,
        {"decide": "decide", "review": "review", "force_finish": "force_finish"},
    )
    graph.add_edge("force_finish", "review")
    graph.add_edge("review", END)
    return graph.compile()


ticket_graph = build_graph()


def run_ticket_workflow(description):
    return ticket_graph.invoke({"description": description.strip()})
