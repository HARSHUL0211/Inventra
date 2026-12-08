"""Tests the three edge cases on a temporary copy of the database."""
import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch

import requests

from agents.ticket_agent import ticket_node
from tools import math_tools, mcp_client, sql_tools, weather_tools

temp_db = Path(tempfile.mkdtemp()) / "test.db"
shutil.copy(sql_tools.DB_PATH, temp_db)
sql_tools.DB_PATH = temp_db
sql_tools._write("DELETE FROM tickets")

# 1. Duplicate ticket prevention
state = {"session_id": "test", "recommendations": [
    {"region": "Mumbai", "sku": "SKU001", "name": "Umbrella", "low_stock": True, "approved_qty": 10}]}
fake = {"ticket_id": "TEST-1", "qty": 10}
with patch.object(mcp_client, "create_ticket", return_value=fake) as call:
    first = ticket_node(state)["tickets"][0]["status"]
    second = ticket_node(state)["tickets"][0]["status"]
assert (first, second, call.call_count) == ("created", "duplicate_blocked", 1)
print("PASS 1: duplicate ticket blocked")

# 2. Weather API timeout
weather_tools._cache.clear()
with patch.object(weather_tools, "FORCE_WEATHER", ""), \
        patch.object(weather_tools, "OPENWEATHER_API_KEY", "dummy"), \
        patch.object(weather_tools.requests, "get", side_effect=requests.Timeout):
    w = weather_tools.get_forecast("Mumbai")
assert w["source"] == "fallback" and w["risks"] == []
print("PASS 2:", w["note"])

# 3. Budget exceeded
plan = math_tools.reorder_plan(sql_tools.get_inventory("Mumbai"), sql_tools.get_sales("Mumbai"), ["heavy_rain"])
plan, summary = math_tools.apply_budget(plan, sql_tools.get_budget("Mumbai"))
assert summary["budget_exceeded"] and summary["approved"] <= summary["budget_available"]
print("PASS 3: budget respected:", summary)