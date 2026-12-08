from datetime import date

from state import InventraState
from tools import mcp_client, sql_tools


def make_key(region: str, sku: str) -> str:
    """One reorder ticket per item per week."""
    year, week, _ = date.today().isocalendar()
    return f"{region}:{sku}:{year}-W{week:02d}".lower()


def ticket_node(state: InventraState) -> dict:
    tickets, errors = [], []
    server_down = False
    for r in state["recommendations"]:
        if not (r["low_stock"] and r["approved_qty"] > 0):
            continue
        key = make_key(r["region"], r["sku"])
        entry = {"region": r["region"], "item": r["name"], "qty": r["approved_qty"], "ticket_id": None}

        existing = sql_tools.find_ticket(key)
        if existing:
            entry.update(ticket_id=existing["ticket_id"], qty=existing["qty"], status="duplicate_blocked")
        elif server_down:
            entry["status"] = "failed"
        else:
            try:
                created = mcp_client.create_ticket(r["sku"], r["name"], r["region"], r["approved_qty"], key)
                sql_tools.save_ticket(created["ticket_id"], key, r["sku"], created["qty"])
                entry.update(ticket_id=created["ticket_id"], qty=created["qty"], status="created")
            except Exception as exc:
                server_down = True
                entry["status"] = "failed"
                errors.append(f"MCP server unreachable ({type(exc).__name__}). Start it and ask again.")
        tickets.append(entry)

    sql_tools.log_audit(state["session_id"], "ticket_agent", "tickets", {"tickets": tickets})
    return {"tickets": tickets, "errors": errors}