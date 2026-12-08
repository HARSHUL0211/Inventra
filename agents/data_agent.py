from state import InventraState
from tools import sql_tools, vector_tools


def data_node(state: InventraState) -> dict:
    data, errors = {}, []
    for region in state["regions"]:
        try:
            notes = vector_tools.search_notes(state["query"], region)
        except Exception as exc:
            notes = []
            errors.append(f"notes search failed ({type(exc).__name__})")
        data[region] = {
            "inventory": sql_tools.get_inventory(region),
            "sales": sql_tools.get_sales(region),
            "budget": sql_tools.get_budget(region),
            "notes": [n["text"] for n in notes],
        }
    sql_tools.log_audit(state["session_id"], "data_agent", "fetch", {"regions": state["regions"]})
    return {"data": data, "errors": errors}