# backend/app/main.py + recVen

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError, BaseModel
from app.schemas import EventContext
from app.vibe_schemas import VibeSelection, ImageUpload, VibeSuggestion, ContributeVibeRequest
from app.store import save_event, get_event
from app.services import find_venues_for_event
from app.vibe_store import (
    get_all_vibes, get_vibe_by_id, save_vibe_selection, get_vibe_selection, 
    analyze_uploaded_images, contribute_vibe_to_community, get_community_vibes,
    get_community_vibe_by_id, increment_vibe_usage, search_community_vibes
)
from app.routers import img_browsing
from typing import List, Optional
from dotenv import load_dotenv
import requests
import os
import re
from fastapi.staticfiles import StaticFiles

# Load API key from .env
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise RuntimeError("GOOGLE_API_KEY is missing in .env")

app = FastAPI()

BASE_DIR = os.path.dirname(__file__)
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
app.mount("/assets", StaticFiles(directory=ASSETS_DIR), name="assets")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://127.0.0.1:3000",
        "http://localhost:9002", 
        "http://127.0.0.1:9002"
    ],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

VALID_EVENT_TYPES = {
    "wedding",
    "birthday party",
    "children's birthday party",
    "party (other)"
}

class VenueRequest(BaseModel):
    eventType: str
    city: str
    borough: Optional[str] = None
    guestCount: int

def geocode_location(city: str, borough: Optional[str] = None):
    location = f"{borough}, {city}, NY" if borough else f"{city}, NY"
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {"address": location, "key": GOOGLE_API_KEY}
    response = requests.get(url, params=params).json()

    if response["status"] != "OK" or not response["results"]:
        raise HTTPException(status_code=400, detail="Could not geocode location")

    result = response["results"][0]
    coords = result["geometry"]["location"]
    state = next((c["long_name"] for c in result.get("address_components", []) if "administrative_area_level_1" in c["types"]), None)

    if state != "New York":
        raise HTTPException(status_code=400, detail="Location is outside New York State")

    return coords["lat"], coords["lng"]

def map_event_type(event_type: str, guest_count: int = 0):
    event_type_lower = event_type.lower()
    if event_type_lower == "wedding":
        keyword = "wedding venue"
        types = ["point_of_interest"]
    elif event_type_lower == "birthday party":
        keyword = "birthday restaurant venue"
        types = ["restaurant", "point_of_interest"]
    elif event_type_lower == "children's birthday party":
        keyword = "kids party children birthday play family fun"
        types = ["restaurant", "point_of_interest"]
    elif event_type_lower == "party (other)" or event_type_lower == "party":
        keyword = "event venue"
        types = ["point_of_interest"]
    else:
        keyword = event_type_lower
        types = ["point_of_interest"]

    if guest_count > 100:
        keyword += " large venue"

    return {"types": types, "keyword": keyword}

def get_photo_url(photo_reference, maxwidth=400):
    return f"https://maps.googleapis.com/maps/api/place/photo?maxwidth={maxwidth}&photoreference={photo_reference}&key={GOOGLE_API_KEY}"

def get_place_details(place_id):
    url = "https://maps.googleapis.com/maps/api/place/details/json"
    params = {
        "place_id": place_id,
        "fields": "name,formatted_address,formatted_phone_number,website,price_level,photos",
        "key": GOOGLE_API_KEY
    }
    response = requests.get(url, params=params).json()
    if response["status"] != "OK":
        return None
    result = response["result"]
    return {
        "name": result.get("name"),
        "address": result.get("formatted_address"),
        "phone": result.get("formatted_phone_number", "N/A"),
        "website": result.get("website", ""),
        "relative_cost": {0: "unknown", 1: "low", 2: "medium", 3: "high", 4: "very high"}.get(result.get("price_level"), "unknown"),
        "images": [get_photo_url(p["photo_reference"]) for p in result.get("photos", [])[:3]]
    }

def search_venues(lat, lng, types, keyword, radius=3000, max_results=50) -> List[dict]:
    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    seen_place_ids = set()
    venues = []

    for place_type in types:
        params = {
            "location": f"{lat},{lng}",
            "radius": radius,
            "keyword": keyword,
            "type": place_type,
            "key": GOOGLE_API_KEY,
            "strictbounds": "true"
        }
        response = requests.get(url, params=params).json()

        if response["status"] == "OK":
            for result in response.get("results", []):
                if result["place_id"] not in seen_place_ids:
                    seen_place_ids.add(result["place_id"])
                    venues.append(result)
                    if len(venues) >= max_results:
                        break
        if len(venues) >= max_results:
            break

    return venues

def is_in_borough(address_components: List[dict], borough: str) -> bool:
    borough_lower = borough.lower()
    for comp in address_components:
        if "sublocality_level_1" in comp["types"] or "neighborhood" in comp["types"] or "political" in comp["types"]:
            if borough_lower in (comp["long_name"].lower(), comp["short_name"].lower()):
                return True
    return False

def is_in_city(address: str, city: str) -> bool:
    return city.lower() in address.lower()

def filter_by_event_type(venues: List[dict], event_type: str) -> List[dict]:
    """
    Filter venues based on event type by matching event relevant words 
    in venue name or vicinity with less strict matching.
    """
    event_type_lower = event_type.lower()
    
    keywords_map = {
        "children's birthday party": ["kid", "children", "family", "arcade", "play", "bounce", "pizza", "fun", "games"],
        "birthday party": ["birthday", "party", "restaurant", "bar", "banquet", "celebration", "event"],
        "wedding": ["wedding", "banquet", "ballroom", "reception", "ceremony", "chapel", "event"],
        "party (other)": ["party", "event", "venue", "hall", "banquet", "celebration"]
    }
    
    keywords = keywords_map.get(event_type_lower, [])
    if not keywords:
        return venues
    
    filtered = []
    for v in venues:
        combined_text = (v.get("name", "") + " " + v.get("vicinity", "")).lower()

        words = re.findall(r"\b\w+\b", combined_text)
        
        match_found = False
        for k in keywords:
            if k in words or any(k in w for w in words):
                match_found = True
                break
        
        if match_found:
            filtered.append(v)
    
    # If no venues matched, fallback to returning all 
    return filtered if filtered else venues

def is_in_nyc(address: str) -> bool:
    address_lower = address.lower()
    nyc_keywords = [
        "new york, ny", "new york ny", "new york", 
        "brooklyn, ny", "brooklyn ny", "brooklyn",
        "queens, ny", "queens ny", "queens",
        "bronx, ny", "bronx ny", "bronx",
        "staten island, ny", "staten island ny", "staten island",
        "ny"
    ]
    return any(keyword in address_lower for keyword in nyc_keywords)

def is_in_borough_from_address(address: str, borough: str) -> bool:
    return borough.lower() in address.lower()

@app.post("/api/venues")
def recommend_venues(request: VenueRequest):
    if request.eventType.lower() not in VALID_EVENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Invalid event type. Please choose from: Wedding, Birthday Party, Children's Birthday Party, Party (other)."
        )

    lat, lng = geocode_location(request.city, request.borough)
    search_config = map_event_type(request.eventType, request.guestCount)
    
    radius = 3000
    if not request.borough:
        radius = 6000  

    raw_venues = search_venues(lat, lng, search_config["types"], search_config["keyword"], radius=radius)
    
    if len(raw_venues) < 3:
        broader_search_config = {"types": ["point_of_interest"], "keyword": "event venue"}
        broader_venues = search_venues(lat, lng, broader_search_config["types"], broader_search_config["keyword"], radius=radius)
        place_ids = {v["place_id"] for v in raw_venues}
        new_broader_venues = [v for v in broader_venues if v["place_id"] not in place_ids]
        raw_venues.extend(new_broader_venues)
        print(f"Raw venues count after broader search: {len(raw_venues)}")
    
    borough_lower = (request.borough or "").lower()
    filtered_venues = filter_by_event_type(raw_venues, request.eventType)

    final_recommendations = []
    seen_ids = set()

    def add_venues(venues_list):
        for place in venues_list:
            if len(final_recommendations) >= 3:
                break
            if place["place_id"] in seen_ids:
                continue
            details = get_place_details(place["place_id"])
            if not details or not is_in_nyc(details["address"]):
                continue
            details_with_id = details.copy()
            details_with_id["place_id"] = place["place_id"]
            final_recommendations.append(details_with_id)
            seen_ids.add(place["place_id"])

    add_venues(filtered_venues)

    if len(final_recommendations) < 3:
        add_venues([v for v in raw_venues if v["place_id"] not in seen_ids])

    if not final_recommendations:
        return {
            "message": "No venues found. Try expanding your search area or changing your event type."
        }

    borough_lower = (request.borough or "").lower()

    num_in_borough = 0
    for v in final_recommendations:
        if borough_lower and borough_lower in v.get("address", "").lower():
            num_in_borough += 1

    message = None
    if request.borough and num_in_borough < 3 and len(final_recommendations) == 3:
        message = "Not enough venues in specified borough, here are the top 3 results within the borough and nearby areas."

    for venue in final_recommendations:
        venue.pop("place_id", None)

    response = {}
    if message:
        response["message"] = message
    response["recommendations"] = final_recommendations

    return response

@app.post("/v1/venues", summary="One-shot: save context and return venues")
async def one_shot_venues(ctx: EventContext):
    """
    Single call:
      - validates EventContext
      - saves it to get an event_id (so existing pipeline works)
      - runs the venue pipeline
      - returns venues + a couple context bits the UI needs
    """
    # Persist the context so find_venues_for_event can read it
    event_id = save_event(ctx.model_dump())

    try:
        venues = await find_venues_for_event(event_id)
    except Exception as e:
        import traceback; traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"{type(e).__name__}: {e}")
    return {
        "event_id": event_id,
        "event_date": getattr(ctx, "event_date", None),
        "day_period": getattr(ctx, "day_period", None),   # new schema
        "venues": venues,
    }

# Vibe-related endpoints
@app.get("/v1/vibes")
def get_vibes():
    """Get all predefined vibes"""
    return get_all_vibes()

@app.get("/v1/vibes/{vibe_id}")
def get_vibe(vibe_id: str):
    """Get a specific vibe by ID"""
    vibe = get_vibe_by_id(vibe_id)
    if not vibe:
        raise HTTPException(status_code=404, detail="Vibe not found")
    return vibe

@app.post("/v1/events/{event_id}/vibe")
def save_event_vibe(event_id: str, vibe_selection: VibeSelection):
    """Save a user's vibe selection for an event"""
    # Verify event exists
    event = get_event(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Verify vibe exists
    vibe = get_vibe_by_id(vibe_selection.vibe_id)
    if not vibe:
        raise HTTPException(status_code=404, detail="Vibe not found")
    
    save_vibe_selection(event_id, vibe_selection)
    return {"message": "Vibe selection saved successfully"}

@app.get("/v1/events/{event_id}/vibe")
def get_event_vibe(event_id: str):
    """Get a user's vibe selection for an event"""
    vibe_selection = get_vibe_selection(event_id)
    if not vibe_selection:
        raise HTTPException(status_code=404, detail="No vibe selection found for this event")
    return vibe_selection

@app.post("/v1/analyze-images")
def analyze_images(image_upload: ImageUpload):
    """Analyze uploaded images and suggest a vibe"""
    # For now, we'll analyze a single image
    # In real implementation, this would handle multiple images
    result = analyze_uploaded_images([image_upload.image_url])
    
    return VibeSuggestion(
        suggested_vibe_id=result["suggested_vibe_id"],
        suggested_vibe_name=result["suggested_vibe_name"],
        confidence_score=result["confidence_score"],
        explanation=result["explanation"],
        alternative_vibes=result["alternative_vibes"]
    )

# Community vibes endpoints
@app.post("/v1/community-vibes")
def contribute_vibe(contribution: ContributeVibeRequest):
    print(f"Received contribution: {contribution}")
    """Contribute a vibe to the community"""
    try:
        # For now, use anonymous contributor
        # In real implementation, this would get user info from authentication
        community_vibe = contribute_vibe_to_community(
            contribution, 
            contributor_id="anonymous", 
            contributor_name="Anonymous"
        )
        print(f"Created community vibe with ID: {community_vibe.id}")
        return {"message": "Vibe contributed successfully", "vibe_id": community_vibe.id}
    except Exception as e:
        print(f"Error contributing vibe: {e}")
        import traceback
        print(f"Full error traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/v1/community-vibes")
def get_community_vibes_endpoint():
    """Get all public community vibes"""
    try:
        community_vibes = get_community_vibes()
        print(f"Returning {len(community_vibes)} community vibes")
        return {"vibes": community_vibes}
    except Exception as e:
        print(f"Error getting community vibes: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/v1/community-vibes/{vibe_id}")
def get_community_vibe(vibe_id: str):
    """Get a specific community vibe by ID"""
    vibe = get_community_vibe_by_id(vibe_id)
    if not vibe:
        raise HTTPException(status_code=404, detail="Community vibe not found")
    return vibe

@app.post("/v1/community-vibes/{vibe_id}/usage")
def increment_usage(vibe_id: str):
    """Increment usage count for a community vibe"""
    try:
        increment_vibe_usage(vibe_id)
        return {"message": "Usage count incremented"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/v1/community-vibes/search")
def search_vibes(q: str):
    """Search community vibes"""
    try:
        matching_vibes = search_community_vibes(q)
        return {"vibes": matching_vibes}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

app.include_router(
    img_browsing.router,
    prefix="/img-browsing",
    tags=["Image Browsing"]
)
