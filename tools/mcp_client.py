import asyncio

from mcp import Client

from config import MCP_SERVER_URL


async def _call(tool: str, arguments: dict) -> dict:
    async with Client(MCP_SERVER_URL, read_timeout_seconds=10) as client:
        result = await client.call_tool(tool, arguments)
        if result.is_error:
            raise RuntimeError(result.content[0].text)
        return result.structured_content


def create_ticket(sku: str, item: str, region: str, qty: int, idempotency_key: str) -> dict:
    arguments = {"sku": sku, "item": item, "region": region, "qty": qty,
                 "idempotency_key": idempotency_key}
    return asyncio.run(asyncio.wait_for(_call("create_ticket", arguments), timeout=15))