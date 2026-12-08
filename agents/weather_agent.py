from state import InventraState
from tools import sql_tools, weather_tools


def weather_node(state: InventraState) -> dict:
    weather = {r: weather_tools.get_forecast(r, state["horizon_days"]) for r in state["regions"]}
    errors = [f"{r}: {w['note']}" for r, w in weather.items() if w["source"] == "fallback"]
    sql_tools.log_audit(state["session_id"], "weather_agent", "forecast", weather)
    return {"weather": weather, "errors": errors}