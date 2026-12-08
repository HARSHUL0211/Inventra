import re

from llm import get_chat_model
from prompts.system_prompts import PLANNER_PROMPT
from state import InventraState, QueryPlan
from tools import sql_tools


def _rule_based_plan(query: str, regions: list[str]) -> QueryPlan:
    """Fallback when Gemini is unavailable."""
    q = query.lower()
    if re.search(r"\b(ticket|tickets|raise)\b", q):
        intent = "tickets"
    elif re.search(r"\b(budget|cost|afford|money|spend)\b", q):
        intent = "budget"
    else:
        intent = "forecast"
    region = next((r for r in regions if r.lower() in q), None)
    if not region:
        named = re.search(r"\b(?:in|for)\s+([A-Z][a-z]+)", query)
        region = named.group(1) if named else None
    days = re.search(r"(\d+)\s*days?", q)
    return QueryPlan(intent=intent, region=region,
                     horizon_days=min(max(int(days.group(1)), 1), 30) if days else 7)


def planner_node(state: InventraState) -> dict:
    known = sql_tools.get_regions()
    errors = []
    try:
        model = get_chat_model().with_structured_output(QueryPlan)
        plan = model.invoke([("system", PLANNER_PROMPT), ("human", state["query"])])
    except Exception as exc:
        errors.append(f"planner used keyword rules ({type(exc).__name__})")
        plan = _rule_based_plan(state["query"], known)

    wanted = plan.region or state.get("last_region")
    if wanted:
        regions = [r for r in known if r.lower() == wanted.lower()]
        answer = "" if regions else f"I have no data for '{wanted}'. Try: {', '.join(known)}."
    else:
        regions, answer = known, ""  # no city named: check every region

    sql_tools.log_audit(state["session_id"], "planner", "plan", {**plan.model_dump(), "regions": regions})
    return {"intent": plan.intent, "regions": regions, "horizon_days": plan.horizon_days,
            "answer": answer, "errors": errors}