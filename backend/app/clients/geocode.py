# backend/app/clients/geocode.py

import os
import logging
from dotenv import load_dotenv
import httpx
from pathlib import Path

load_dotenv(dotenv_path=Path(__file__).resolve().parents[2] / ".env")
# Logger setup: must come before any use of logger
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

KEY = os.getenv("GOOGLE_API_KEY")
if not KEY:
    raise RuntimeError("Missing GOOGLE_API_KEY in environment")

GEOCODING_URL = "https://maps.googleapis.com/maps/api/geocode/json"

async def geocode_address(text: str) -> tuple[float, float]:
    """
    Convert a location string (e.g., "Chelsea, Manhattan, New York City, NY")
    into (latitude, longitude) using Google Geocoding API.
    """
    if not KEY:
        raise RuntimeError("Missing GOOGLE_GEOCODING_API_KEY in environment")

    params = {"address": text, "key": KEY}
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(GEOCODING_URL, params=params)
        resp.raise_for_status()
        data = resp.json()

    status = data.get("status", "")
    if status != "OK":
        if status == "ZERO_RESULTS":
            raise ValueError(f"No geocode result for '{text}'")
        error_msg = data.get("error_message")
        raise RuntimeError(f"Geocoding API error: {status}" + (f" - {error_msg}" if error_msg else ""))

    results = data.get("results", [])
    if not results:
        raise ValueError(f"No geocode result for '{text}'")

    location = results[0].get("geometry", {}).get("location", {})
    lat = location.get("lat")
    lng = location.get("lng")
    if lat is None or lng is None:
        raise RuntimeError(f"Malformed geocode response for '{text}': missing lat/lng")

    logger.debug("Geocoded '%s' to (%s, %s)", text, lat, lng)
    return lat, lng
