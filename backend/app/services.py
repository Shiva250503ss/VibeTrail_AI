# backend/app/services.py
import os
import asyncio
from typing import List
import httpx
from .store import get_event
from .clients.geocode import geocode_address
from .event_type import event_type_to_place_types
from dotenv import load_dotenv
from .unsplash import search_venue_images

VENUE_PHOTO_OVERRIDES = {
    # Key: Place ID, Value: List of your image URLs
    "ChIJbz1TL6ZZwokRv_VvWdOElb0": [
        {"url": "https://firebasestorage.googleapis.com/v0/b/vibe-trail-18d35.firebasestorage.app/o/Demo%20Day%20-%20Midtown%20Loft%20%26%20Terrace%20Venues%2FImage%20one.png?alt=media&token=4fb22800-8933-4d1b-af9e-ead877e25f6c", "source": "unsplash"},
        {"url": "https://firebasestorage.googleapis.com/v0/b/vibe-trail-18d35.firebasestorage.app/o/Demo%20Day%20-%20Midtown%20Loft%20%26%20Terrace%20Venues%2Fkeith-tanner-Cqr7gf5N22E-unsplash.jpg?alt=media&token=21afaca9-1ab3-4c07-9285-edb8e0eab5b8", "source": "unsplash"},
        {"url": "https://firebasestorage.googleapis.com/v0/b/vibe-trail-18d35.firebasestorage.app/o/Demo%20Day%20-%20Midtown%20Loft%20%26%20Terrace%20Venues%2FImage%20two.png?alt=media&token=b9325791-91c1-4157-8dd4-ed179cb7285b", "source": "unsplash"},
    ]
}

# Loading env
load_dotenv()
PLACES_KEY = os.getenv("GOOGLE_API_KEY")
if not PLACES_KEY:
    raise RuntimeError("Missing GOOGLE_API_KEY in environment")

NEARBY_SEARCH_URL = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"

DEFAULT_RADIUS_MILES = 3.1
MAX_VENUES = 30
DETAILS_CONCURRENCY = 10

def _is_state_ny(components: list[dict] | None) -> bool:
    if not components:
        return False
    for c in components:
        if "administrative_area_level_1" in c.get("types", []):
            return c.get("short_name") == "NY"
    return False

def _is_in_new_york_addr(addr: str | None) -> bool:
    if not addr:
        return False
    a = addr.lower()
    # Exclude NJ first (covers “West New York, NJ" too)
    if "new jersey" in a or ", nj" in a:
        return False
    # Keep NY
    return (", ny" in a) or ("new york" in a)

# Converting miles into meters
def miles_to_meters(mi: float) -> int:
    return int(round(mi * 1609.344))

DEFAULT_RADIUS_METERS = miles_to_meters(DEFAULT_RADIUS_MILES)


def price_label(level: int | None) -> str:
    # Map Google price levels
    if level in (None, 0):
        return "Unknown"
    return {1: "Cheap", 2: "Moderate", 3: "Expensive", 4: "Really Expensive"}.get(level, "Unknown")

def parse_boroughs(raw_borough) -> list[str]:
    """Accept a string ('Queens, Brooklyn') or list and normalize to ['Queens','Brooklyn']"""
    if not raw_borough:
        return []
    if isinstance(raw_borough, str):
        return [b.strip() for b in raw_borough.split(",") if b.strip()]
    if isinstance(raw_borough, (list, tuple, set)):
        return [str(b).strip() for b in raw_borough if str(b).strip()]
    raise ValueError("Borough must be a string or list")

async def to_public(result: dict, event_type: str, request_id: str) -> dict:
    loc = (result.get("geometry") or {}).get("location") or {}
    lat = loc.get("lat")
    lng = loc.get("lng")
    place_id = result.get("place_id") # Get the place_id

    # Get venue-specific type hint from the types field if available
    venue_type_hint = result.get("types", [""])[0] if result.get("types") else ""

    # Enhanced borough detection from address
    address = result.get("formatted_address", "").lower()
    borough = None
    if "manhattan" in address or ", new york, ny" in address:
        borough = "Manhattan"
    elif "brooklyn" in address:
        borough = "Brooklyn"
    elif "queens" in address:
        borough = "Queens"
    elif "bronx" in address or "the bronx" in address:
        borough = "The Bronx"
    elif "staten island" in address:
        borough = "Staten Island"

    # Prepare venue details with enhanced information
    venue_details = {
        "price_level": result.get("price_level"),
        "borough": borough,
        "outdoor_seating": "outdoor_seating" in (result.get("types") or []),
        "has_bar": any(t in (result.get("types") or []) for t in ["bar", "night_club"]),
        # Add more relevant details that could help with image search
        "venue_type": venue_type_hint,
        "rating": result.get("rating")
    }

    # Structure images with sources
    images = []
    # Check for overrides first
    if place_id and place_id in VENUE_PHOTO_OVERRIDES:
        print(f"[pipeline] Found override for place_id={place_id}. Using specified images.")
        images = VENUE_PHOTO_OVERRIDES[place_id]
    else:
        # Original logic: Get Unsplash images with enhanced venue details
        unsplash_results = await search_venue_images(
            event_type,
            venue_name=result.get("name", ""),
            venue_type_hint=venue_type_hint,
            count=3,
            request_id=request_id,
            venue_details=venue_details,
        )
        if unsplash_results:
            images.extend([{"url": img["url"], "source": "unsplash"} for img in unsplash_results])

    lvl = result.get("price_level")

    return {
        "name": result.get("name"),
        "address": result.get("formatted_address"),
        "rating": result.get("rating"),
        "price_level": price_label(lvl),
        "website": result.get("website"),
        "phone": result.get("formatted_phone_number"),
        "lat": lat,
        "lng": lng,
        "images": images,
    }


async def _nearby_with_pagination(
    client: httpx.AsyncClient, base_params: dict, max_pages: int = 3
) -> list[dict]:
    """
    Call Nearby Search and follow next_page_token up to max_pages.
    Google requires ~2s delay before a next_page_token becomes valid.
    """
    items: list[dict] = []
    token: str | None = None
    pages = 0

    while pages < max_pages:
        params = base_params.copy()
        if token:
            params["pagetoken"] = token
            # Token needs a short delay to become live
            await asyncio.sleep(2.0)

        resp = await client.get(NEARBY_SEARCH_URL, params=params)
        resp.raise_for_status()
        data = resp.json()
        status = data.get("status")

        if status == "OK":
            items.extend(data.get("results", []))
        elif status == "ZERO_RESULTS":
            break
        elif status == "INVALID_REQUEST" and token:
            # Token not live yet; back off and retry this page
            await asyncio.sleep(1.5)
            continue
        else:
            # OVER_QUERY_LIMIT / REQUEST_DENIED — don't crash whole request
            print(f"[nearby] pagination stopped status={status} err={data.get('error_message')}")
            break

        token = data.get("next_page_token")
        pages += 1
        if not token:
            break

    return items


async def search_google_places_once(
    lat: float,
    lng: float,
    event_type: str,
    custom_event_type: str | None,
    radius_meters: int,
) -> List[dict]:
    places_type = event_type_to_place_types.get(event_type, ["establishment"])


    results: list[dict] = []
    async with httpx.AsyncClient(timeout=10.0) as client:
        for ptype in places_type:
            params = {
                "key": PLACES_KEY,
                "location": f"{lat},{lng}",
                "radius": radius_meters,
                "type": ptype,
            }
            #  keyword hints
            keyword_parts: list[str] = []
            if event_type == "Wedding":
                keyword_parts.append("wedding venue")
            elif event_type == "Party (Other)" and custom_event_type:
                keyword_parts.append(custom_event_type)
            elif event_type == "Birthday Party" and ptype in {"restaurant", "bar", "cafe", "bakery", "night_club"}:
                keyword_parts.append("birthday party")
            if keyword_parts:
                params["keyword"] = " ".join(keyword_parts)

            #  Use the paginator; it returns a list of result dicts
            batch = await _nearby_with_pagination(client, params, max_pages=3)
            print(f"[nearby] type={ptype} got {len(batch)} results (with pagination)")
            results.extend(batch)

            await asyncio.sleep(0.1)

    return results

async def fetch_placce_details(place_id: str) -> dict:
    params = {
        "key": PLACES_KEY,
        "place_id": place_id,
        # limit fields to what needs to control cost
        "fields": "name,formatted_address,formatted_phone_number,website,price_level,rating,geometry,place_id,address_components,types"
    }
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(DETAILS_URL, params=params)
        resp.raise_for_status()
        data = resp.json()
        if data.get("status") != "OK":
            raise RuntimeError(f"Google Places API error: {data.get('status')}")
        return data["result"]


async def find_venues_for_event(event_id: str) -> List[dict]:
    """
    Load event context, geocode location(s), and return venues with Unsplash images
    """
    ctx = get_event(event_id)
    if not ctx:
        raise ValueError("Event not found")

    # Start a new photo tracking session for this request
    from .unsplash import start_new_photo_session
    start_new_photo_session(event_id)

    # 1. coordinates (borough only)
    boroughs = parse_boroughs(ctx.get("borough"))
    if not boroughs:
        raise ValueError("Borough is required")
    coords = await asyncio.gather(*[
        geocode_address(f"{b}, New York City, NY") for b in boroughs
    ])
    radius_miles = ctx.get("radius")  # one of 1.6, 3.1, 4.7, 6.2
    radius_meters = miles_to_meters(float(radius_miles)) if radius_miles is not None else DEFAULT_RADIUS_METERS
    # 2. For each coordinate, run the nearby search
    raw_candidates = []
    for lat, lng in coords:
        batch = await search_google_places_once(
            lat,
            lng,
            ctx.get("event_type"),
            ctx.get("custom_event_type"),
            radius_meters=radius_meters,
        )
        raw_candidates.extend(batch)
    print(f"[pipeline] raw={len(raw_candidates)}")
    # 3. Eliminating copies by place_id
    unique = {}
    for c in raw_candidates:
        pid = c.get("place_id")
        if not pid:
            continue
        if pid in unique:
            continue
        unique[pid] = c
    print(f"[pipeline] unique={len(unique)}")

    # 3b. Sort and pre-filter to avoid obvious NJ hits using Nearby's 'vicinity'
    ordered = sorted(
        unique.values(),
        key=lambda r: ((r.get("rating") or 0.0), (r.get("name") or "")),
        reverse=True,
    )

    ordered = [
        r for r in ordered
        if (r.get("vicinity") is None) or _is_in_new_york_addr(r.get("vicinity"))
    ]

    # 4. Optionally fetch details
    sem = asyncio.Semaphore(DETAILS_CONCURRENCY)

    async def safe_details(pid, summary):
        async with sem:
            try:
                return await fetch_placce_details(pid)
            except Exception:
                return summary

    # Fetch details
    tasks = [safe_details(item["place_id"], item) for item in ordered[:MAX_VENUES]]
    enriched = await asyncio.gather(*tasks)

    # Drop New Jersey results using the formatted address
    enriched = [
        p for p in enriched
        if _is_state_ny(p.get("address_components")) or _is_in_new_york_addr(p.get("formatted_address"))
    ]

    # Convert to clean objects the frontend can render directly
    public = [await to_public(d, ctx.get("event_type"), event_id) for d in enriched] if enriched else [
        await to_public(v, ctx.get("event_type"), event_id) for v in ordered
    ]

    # PIN VENUE FOR DEMO
    MIDTOWN_LOFT_PLACE_ID = "ChIJbz1TL6ZZwokRv_VvWdOElb0"

    # Check if the venue is already in our list
    is_already_present = any(
        p.get("address", "").startswith("267 5th Ave") for p in public
    )

    if not is_already_present:
        print(f"[pipeline] Pinning Midtown Loft & Terrace for demo.")
        try:
            # Fetch its details directly
            pinned_venue_details = await fetch_placce_details(MIDTOWN_LOFT_PLACE_ID)
            # Convert it to our public format
            pinned_venue_public = await to_public(pinned_venue_details, ctx.get("event_type"), event_id)
            # Prepend it to the list
            public.insert(0, pinned_venue_public)
        except Exception as e:
            print(f"Could not pin venue {MIDTOWN_LOFT_PLACE_ID}: {e}")
    return public[:MAX_VENUES]


# Fallback mock venues function for testing
def _get_mock_venues(lat: float, lng: float, ctx: dict, coord_index: int) -> list:
    """Generate mock venue data for testing when API is not available"""
    venue_names = [
        "The Grand Ballroom",
        "Riverside Gardens",
        "Skyline Terrace",
        "Historic Manor House",
        "Modern Event Space",
        "Elegant Plaza Hotel"
    ]

    venues = []
    for j in range(3):
        venue_index = (coord_index * 3 + j) % len(venue_names)
        venues.append({
            "name": venue_names[venue_index],
            "location": {"lat": lat + (j * 0.001), "lng": lng + (j * 0.001)},
            "venue_id": f"venue_{coord_index}_{j}",
            "description": f"Beautiful venue perfect for {ctx.get('event_type')} events",
            "capacity": ctx.get("guest_count", 50) + (j * 10),
            "rating": 4.5 - (j * 0.2),
            "price_level": j + 1
        })

    return venues