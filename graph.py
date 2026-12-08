import sys
import uuid

import pandas as pd
from langgraph.graph import END, START, StateGraph

from agents.data_agent import data_node
from agents.decision_agent import decision_node
from agents.planner import planner_node
from agents.ticket_agent import ticket_node
from agents.weather_agent import weather_node
from state import InventraState


def after_planner(state: InventraState):
    return ["data", "weather"] if state["regions"] else END  # two names = run in parallel


def after_decision(state: InventraState):
    return "ticket" if state["trigger_tickets"] else END


def build_graph():
    g = StateGraph(InventraState)
    g.add_node("planner", planner_node)
    g.add_node("data", data_node)
    g.add_node("weather", weather_node)
    g.add_node("decision", decision_node)
    g.add_node("ticket", ticket_node)
    g.add_edge(START, "planner")
    g.add_conditional_edges("planner", after_planner, ["data", "weather", END])
    g.add_edge(["data", "weather"], "decision")  # wait for both
    g.add_conditional_edges("decision", after_decision, ["ticket", END])
    g.add_edge("ticket", END)
    return g.compile()


def run_query(query: str, session_id: str | None = None, last_region: str | None = None) -> dict:
    return build_graph().invoke({
        "query": query, "session_id": session_id or str(uuid.uuid4()),
        "last_region": last_region, "errors": [], "trigger_tickets": False})


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What should I reorder in Mumbai this week?"
    result = run_query(question)
    if result.get("recommendations"):
        cols = ["region", "name", "days_of_cover", "order_qty", "approved_qty", "approved_cost", "status"]
        print(pd.DataFrame(result["recommendations"])[cols].to_string(index=False))
        print("\nBUDGET:", result["finance_summary"])
    print("\nANSWER:\n" + result["answer"])
    print("\ntrigger_tickets =", result["trigger_tickets"])
    for t in result.get("tickets", []):
        print("TICKET:", t)
    for e in result["errors"]:
        print("WARNING:", e)