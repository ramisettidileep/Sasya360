"""
location_service.py
Finds agri-input/pesticide shops near the farmer's location.

Uses Google Places API (Nearby Search) when GOOGLE_MAPS_API_KEY is set.
Falls back to illustrative mock data when it isn't, or when the real
call fails — and now LOGS exactly why it fell back, so a bad key,
missing billing, or a disabled API shows up in your backend terminal
instead of failing silently.
"""

import logging

import requests

from config import GOOGLE_MAPS_API_KEY, SHOP_SEARCH_RADIUS_METERS, SHOP_SEARCH_KEYWORD

logger = logging.getLogger("sasya360.location_service")

_PLACES_NEARBY_URL = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"

_MOCK_SHOPS = [
    {
        "name": "Sample Agro Center (demo data — connect GOOGLE_MAPS_API_KEY for real shops)",
        "address": "Add GOOGLE_MAPS_API_KEY in backend/.env to show real nearby shops",
        "distance_km": None,
        "rating": None,
        "is_mock": True,
    }
]


def get_nearby_shops(lat: float, lon: float) -> list:
    if not GOOGLE_MAPS_API_KEY:
        logger.warning("GOOGLE_MAPS_API_KEY is not set — returning mock shop data. "
                        "Set it in backend/.env to fetch real shops.")
        return _MOCK_SHOPS

    params = {
        "location": f"{lat},{lon}",
        "radius": SHOP_SEARCH_RADIUS_METERS,
        "keyword": SHOP_SEARCH_KEYWORD,
        "key": GOOGLE_MAPS_API_KEY,
    }

    try:
        resp = requests.get(_PLACES_NEARBY_URL, params=params, timeout=8)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        logger.error(f"Google Places request failed: {e}")
        return _MOCK_SHOPS

    status = data.get("status")
    if status != "OK":
        # This is the important part: Google tells you EXACTLY why it failed.
        # Common values: REQUEST_DENIED (bad key / API not enabled / billing
        # not linked), ZERO_RESULTS (no shops nearby with that keyword),
        # OVER_QUERY_LIMIT, INVALID_REQUEST.
        error_message = data.get("error_message", "")
        logger.error(f"Google Places API returned status='{status}'. {error_message}")
        if status == "ZERO_RESULTS":
            return []  # a real "no shops found nearby" is not the same as a broken key — don't show mock
        return _MOCK_SHOPS

    shops = []
    for place in data.get("results", [])[:8]:
        shops.append({
            "name": place.get("name", "Unnamed shop"),
            "address": place.get("vicinity", ""),
            "distance_km": None,  # Nearby Search doesn't return distance directly; add Distance Matrix if needed
            "rating": place.get("rating"),
            "is_mock": False,
        })

    return shops or _MOCK_SHOPS