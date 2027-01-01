"""
weather_service.py
Simple spraying advisory based on short-term rain forecast.
Uses Open-Meteo, which is free and needs no API key — good for a demo
with zero setup friction. Swap for another provider later if needed.
"""

import requests

from config import WEATHER_API_BASE


def get_spray_advisory(lat: float, lon: float) -> dict:
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "precipitation_probability",
        "forecast_days": 1,
        "timezone": "auto",
    }

    try:
        resp = requests.get(WEATHER_API_BASE, params=params, timeout=8)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException:
        return {"advisory": None, "reason": "Weather data unavailable right now."}

    probs = data.get("hourly", {}).get("precipitation_probability", [])
    next_hours = probs[:6] if probs else []

    if not next_hours:
        return {"advisory": None, "reason": "Weather data unavailable right now."}

    max_prob = max(next_hours)

    if max_prob >= 60:
        return {
            "advisory": "hold_off",
            "reason": f"Rain likely in the next few hours ({max_prob}% chance) — spraying now risks it washing off before it works.",
        }
    elif max_prob >= 30:
        return {
            "advisory": "caution",
            "reason": f"Some rain possible ({max_prob}% chance) — consider spraying early and monitor conditions.",
        }
    else:
        return {
            "advisory": "safe_to_spray",
            "reason": f"Low rain chance ({max_prob}%) in the next few hours — reasonable window for spraying.",
        }
