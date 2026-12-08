import time

import requests

from config import FORCE_WEATHER, OPENWEATHER_API_KEY, WEATHER_TIMEOUT

URL = "https://api.openweathermap.org/data/2.5/forecast"
TTL_SECONDS = 1800
_cache: dict = {}


def _result(region, rain_mm, max_temp, source, note=""):
    risks = []
    if rain_mm is not None and rain_mm >= 20:
        risks.append("heavy_rain")
    if max_temp is not None and max_temp >= 38:
        risks.append("heatwave")
    return {"region": region, "rain_mm": rain_mm, "max_temp": max_temp,
            "risks": risks, "source": source, "note": note}


def get_forecast(region: str, days: int = 5) -> dict:
    days = max(1, min(days, 5))  # the free forecast covers 5 days
    if FORCE_WEATHER == "rain":
        return _result(region, 85.0, 29.0, "simulated")

    key = (region.lower(), days)
    if key in _cache and time.time() - _cache[key][0] < TTL_SECONDS:
        return _cache[key][1]

    if not OPENWEATHER_API_KEY:
        return _result(region, None, None, "fallback", "No weather API key")
    try:
        resp = requests.get(URL, timeout=WEATHER_TIMEOUT, params={
            "q": f"{region},IN", "appid": OPENWEATHER_API_KEY, "units": "metric"})
        resp.raise_for_status()
        slots = resp.json()["list"][: days * 8]  # 8 slots of 3 hours per day
        rain = sum(s.get("rain", {}).get("3h", 0) for s in slots)
        temp = max(s["main"]["temp_max"] for s in slots)
    except (requests.RequestException, KeyError, ValueError) as exc:
        # Only the error type is kept, so the API key in the URL is never printed
        return _result(region, None, None, "fallback", f"Weather unavailable: {type(exc).__name__}")

    result = _result(region, round(rain, 1), temp, "openweathermap")
    _cache[key] = (time.time(), result)
    return result