import json

from llm import get_chat_model
from prompts.system_prompts import DECISION_PROMPT
from state import InventraState
from tools import math_tools, sql_tools

COLUMNS = ["region", "sku", "name", "vendor_name", "on_hand", "days_of_cover", "order_qty",
           "approved_qty", "approved_cost", "low_stock", "status"]


def _plain_summary(rows: list[dict]) -> str:
    lines = [f"- {r['region']} {r['name']}: order {r['approved_qty']} of {r['order_qty']} ({r['status']})"
             for r in rows if r["order_qty"] > 0]
    return "\n".join(lines) or "No reorders are needed."


def decision_node(state: InventraState) -> dict:
    rows, finance, errors = [], {}, []
    for region, d in state["data"].items():
        plan = math_tools.reorder_plan(d["inventory"], d["sales"],
                                       state["weather"][region]["risks"], state["horizon_days"])
        plan, finance[region] = math_tools.apply_budget(plan, d["budget"])
        rows += plan[COLUMNS].to_dict(orient="records")

    context = {
        "question": state["query"],
        "weather": state["weather"],
        "notes": {r: d["notes"] for r, d in state["data"].items()},
        "recommendations": [r for r in rows if r["order_qty"] > 0],
        "budget": finance,
    }
    try:
        reply = get_chat_model().invoke(
            [("system", DECISION_PROMPT), ("human", json.dumps(context, default=str))])
        answer = str(reply.text)
    except Exception as exc:
        errors.append(f"explanation written without Gemini ({type(exc).__name__})")
        answer = _plain_summary(rows)

    trigger = state["intent"] == "tickets" and any(
        r["low_stock"] and r["approved_qty"] > 0 for r in rows)
    sql_tools.log_audit(state["session_id"], "decision_agent", "recommend",
                        {"finance": finance, "trigger_tickets": trigger})
    return {"recommendations": rows, "finance_summary": finance, "answer": answer,
            "trigger_tickets": trigger, "errors": errors}