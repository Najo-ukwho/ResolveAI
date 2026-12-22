from typing import TypedDict
from langgraph.graph import StateGraph, END
from app.agents.triage import classify_ticket
from app.agents.resolver import draft_resolution
from app.agents.reviewer import review_resolution
from app.tools.knowledge_base import search_knowledge

class TicketState(TypedDict, total=False):
    description: str
    category: str
    priority: str
    evidence: list
    resolution: str
    review: str

def triage_node(state):
    category, priority = classify_ticket(state["description"])
    return {"category": category, "priority": priority}

def retrieve_node(state):
    return {"evidence": search_knowledge(state["description"] + " " + state["category"])}

def resolve_node(state):
    return {"resolution": draft_resolution(state["description"], state["category"],
                                           state["priority"], state.get("evidence", []))}

def review_node(state):
    return {"review": review_resolution(state.get("resolution", ""), state.get("evidence", []))}

def build_graph():
    graph = StateGraph(TicketState)
    graph.add_node("triage", triage_node)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("resolve", resolve_node)
    graph.add_node("review", review_node)
    graph.set_entry_point("triage")
    graph.add_edge("triage", "retrieve")
    graph.add_edge("retrieve", "resolve")
    graph.add_edge("resolve", "review")
    graph.add_edge("review", END)
    return graph.compile()

ticket_graph = build_graph()

def run_ticket_workflow(description):
    return ticket_graph.invoke({"description": description})
