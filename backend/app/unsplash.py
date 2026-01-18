import os
import logging
from typing import List, Set, Dict
import httpx
from dotenv import load_dotenv
from .rate_limiter import RateLimiter

load_dotenv()
logger = logging.getLogger(__name__)
UNSPLASH_KEY = os.getenv("UNSPLASH_KEY")
if not UNSPLASH_KEY:
    raise RuntimeError("Missing UNSPLASH_KEY in environment")
UNSPLASH_API_URL = "https://api.unsplash.com"

# Create a global rate limiter instance
rate_limiter = RateLimiter(requests_per_hour=50)

# Cache to track used photo IDs for the current request
_used_photos: Dict[str, Set[str]] = {}

def _clear_photo_cache(request_id: str):
    """Clear the photo cache for a specific request"""
    if request_id in _used_photos:
        del _used_photos[request_id]

def _mark_photo_used(request_id: str, photo_id: str):
    """Mark a photo as used for this request"""
    if request_id not in _used_photos:
        _used_photos[request_id] = set()
    _used_photos[request_id].add(photo_id)

def _is_photo_used(request_id: str, photo_id: str) -> bool:
    """Check if a photo has already been used in this request"""
    return photo_id in _used_photos.get(request_id, set())

async def search_venue_images(
    event_type: str,
    venue_name: str,
    venue_type_hint: str,
    count: int,
    request_id: str,
    venue_details: dict
) -> list:
    if not rate_limiter.can_make_request():
        print(f"[unsplash] Rate limit reached, waiting for reset in {rate_limiter.time_until_reset()}")
        return []  # Return empty list when rate limited
        
    try:
        rate_limiter.add_request()  # Track the request
        # Detailed base terms for each event type
        base_terms = {
            "Birthday Party": {
                "primary": "birthday party venue celebration",
                "restaurant": "birthday restaurant celebration dining interior",
                "banquet_hall": "birthday banquet hall party venue interior",
                "bar": "birthday bar celebration venue interior",
                "event_venue": "birthday party event space venue interior"
            },
            "Children's Birthday Party": {
                "primary": "kids birthday party venue playground",
                "restaurant": "kids family restaurant birthday party",
                "arcade": "kids arcade game center birthday party",
                "indoor_playground": "indoor playground kids party space",
                "entertainment_center": "kids entertainment center party venue"
            },
            "Wedding": {
                "primary": "wedding venue ceremony reception",
                "banquet_hall": "wedding banquet hall ceremony elegant",
                "hotel": "wedding hotel venue ballroom elegant",
                "garden": "wedding garden venue ceremony outdoor",
                "restaurant": "wedding restaurant reception elegant dining"
            },
            "Party (Other)": {
                "primary": "event venue party celebration",
                "conference_center": "event conference center venue interior",
                "banquet_hall": "event banquet hall venue celebration",
                "restaurant": "restaurant private event space interior"
            }
        }.get(event_type, {"primary": "event venue"})
        
        # In search_venue_images function, update the search terms construction:
        # Start with the primary search terms
        search_terms = base_terms["primary"]
        
        if venue_details:
            # Add specific venue category if available
            if venue_type_hint in base_terms:
                search_terms = base_terms[venue_type_hint]
            
            # Add venue characteristics
            venue_type = venue_details.get("venue_type", "").lower()
            if venue_type:
                if "restaurant" in venue_type:
                    search_terms += " restaurant interior"
                elif "bar" in venue_type:
                    search_terms += " bar venue"
                elif "event_space" in venue_type or "venue" in venue_type:
                    search_terms += " event space venue"
            
            # Add price level hints
            price_level = venue_details.get("price_level")
            if price_level is not None:
                try:
                    price_level = int(price_level)
                    if price_level >= 4:
                        search_terms += " luxury upscale"
                    elif price_level >= 3:
                        search_terms += " elegant"
                except (ValueError, TypeError):
                    pass
            
            # Add venue specific features
            if venue_details.get("outdoor_seating"):
                search_terms += " outdoor"
            if venue_details.get("has_bar"):
                search_terms += " bar"
            
            # Add borough context if available
            borough = venue_details.get("borough")
            if borough:
                try:
                    if borough == "Manhattan":
                        search_terms += " manhattan nyc luxury"
                    elif borough == "Brooklyn":
                        search_terms += " brooklyn nyc"
                    elif borough == "Queens":
                        search_terms += " queens nyc"
                    elif borough == "The Bronx":
                        search_terms += " bronx nyc"
                    elif borough == "Staten Island":
                        search_terms += " staten island nyc"
                except AttributeError:
                    pass
        
        # Process venue name more thoroughly
        if venue_name:
            # Extract meaningful keywords, excluding more common words
            common_words = {"the", "and", "&", "inc", "llc", "cafe",
                            "hall", "center", "space", "room", "place"}
            keywords = [word.lower() for word in venue_name.split() 
                       if len(word) > 2 and word.lower() not in common_words]
            
            # Add up to two most relevant keywords
            if keywords:
                search_terms += f" {' '.join(keywords[:2])}"
        
        # Update the parameters to prioritize relevant and high-quality images
        params = {
            "query": search_terms,
            "per_page": count * 3,  # Get more options to choose from
            "orientation": "landscape",
            "order_by": "relevant",
            "content_filter": "high"
        }
        
        headers = {
            "Authorization": f"Client-ID {UNSPLASH_KEY}"
        }
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                response = await client.get(
                    f"{UNSPLASH_API_URL}/search/photos",
                    params=params,
                    headers=headers
                )
                response.raise_for_status()
                data = response.json()
                
                results = []
                for photo in data.get("results", []):
                    if len(results) >= count:
                        break
                        
                    photo_id = photo["id"]
                    if not _is_photo_used(request_id, photo_id):
                        _mark_photo_used(request_id, photo_id)
                        results.append({
                            "url": photo["urls"]["regular"],
                            "id": photo_id
                        })
                
                return results

            except Exception as e:
                logger.error(f"Unsplash API error: {e}")
                return []

    except Exception as e:
        print(f"[unsplash] Error: {str(e)}")
        return []

# Helper function to start a new photo tracking session
def start_new_photo_session(request_id: str = "default"):
    """Initialize or reset photo tracking for a new request"""
    _clear_photo_cache(request_id)