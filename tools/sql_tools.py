import json
import sqlite3
from contextlib import closing

from config import DB_PATH


def _query(sql: str, params: tuple = ()) -> list[dict]:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(r) for r in conn.execute(sql, params).fetchall()]


def _write(sql: str, params: tuple = ()) -> None:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        with conn:
            conn.execute(sql, params)


def get_inventory(region: str) -> list[dict]:
    return _query(
        "SELECT i.*, v.name AS vendor_name, v.lead_time_days FROM inventory i "
        "JOIN vendors v USING (vendor_id) WHERE lower(i.region) = lower(?)", (region,))


def get_sales(region: str, days: int = 30) -> list[dict]:
    return _query(
        "SELECT s.sku, s.sale_date, s.units FROM sales_history s JOIN inventory i USING (sku) "
        "WHERE lower(i.region) = lower(?) AND s.sale_date >= date('now', ?)",
        (region, f"-{days} days"))


def get_budget(region: str) -> float:
    rows = _query("SELECT monthly_budget - spent AS left_amt FROM finance WHERE lower(region) = lower(?)", (region,))
    return float(rows[0]["left_amt"]) if rows else 0.0


def find_ticket(idempotency_key: str) -> dict | None:
    rows = _query("SELECT * FROM tickets WHERE idempotency_key = ?", (idempotency_key,))
    return rows[0] if rows else None


def save_ticket(ticket_id: str, idempotency_key: str, sku: str, qty: int) -> None:
    _write("INSERT INTO tickets (ticket_id, idempotency_key, sku, qty) VALUES (?,?,?,?)",
           (ticket_id, idempotency_key, sku, qty))


def log_audit(session_id: str, agent: str, action: str, detail: dict | None = None) -> None:
    _write("INSERT INTO audit_logs (session_id, agent, action, detail) VALUES (?,?,?,?)",
           (session_id, agent, action, json.dumps(detail or {}, default=str)))


def get_regions() -> list[str]:
    return [r["region"] for r in _query("SELECT DISTINCT region FROM inventory ORDER BY region")]