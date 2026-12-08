"""A small local MCP server that acts like Jira or Trello."""
import json
from pathlib import Path
from urllib.parse import urlparse

from mcp.server.mcpserver import MCPServer

from config import BASE_DIR, MCP_SERVER_URL

STORE: Path = BASE_DIR / "memory" / "tracker_tickets.json"
server = MCPServer("inventra-tracker")


def _load() -> dict:
    return json.loads(STORE.read_text(encoding="utf-8")) if STORE.exists() else {}


@server.tool()
def create_ticket(sku: str, item: str, region: str, qty: int, idempotency_key: str) -> dict[str, str | int]:
    """Create a reorder ticket. The same idempotency_key never creates a second ticket."""
    tickets = _load()
    if idempotency_key not in tickets:
        tickets[idempotency_key] = {"ticket_id": f"INV-{len(tickets) + 1:04d}", "sku": sku,
                                    "item": item, "region": region, "qty": qty}
        STORE.parent.mkdir(exist_ok=True)
        STORE.write_text(json.dumps(tickets, indent=2), encoding="utf-8")
    return tickets[idempotency_key]


if __name__ == "__main__":
    url = urlparse(MCP_SERVER_URL)
    server.run(transport="streamable-http", host=url.hostname, port=url.port)