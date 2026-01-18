#!/usr/bin/env python3
"""
Script to fetch vibe images from Pexels API and populate the vibe database.
This script will download 12 images for each vibe category and save their URLs.
"""

import os
import json
from typing import Dict, List
import time
import httpx

# Vibe categories with their search terms based on the scope document
VIBE_CATEGORIES = {
    # Wedding vibes
    "Classic": [
        "classic wedding",
        "traditional wedding",
        "elegant wedding ceremony",
        "timeless wedding"
    ],
    "Modern": [
        "modern wedding",
        "contemporary wedding",
        "minimalist wedding",
        "sleek wedding design"
    ],
    "Rustic": [
        "rustic wedding",
        "barn wedding",
        "country wedding",
        "wooden wedding decor"
    ],
    "Glamourous": [
        "glamorous wedding",
        "luxury wedding",
        "opulent wedding",
        "high-end wedding"
    ],
    "Romantic": [
        "romantic wedding",
        "intimate wedding",
        "love wedding",
        "passionate wedding"
    ],
    "Bohemian": [
        "bohemian wedding",
        "boho wedding",
        "free-spirited wedding",
        "artistic wedding"
    ],
    "Beach": [
        "beach wedding",
        "ocean wedding",
        "seaside wedding",
        "tropical wedding"
    ],
    
    # Birthday vibes
    "Formal": [
        "formal birthday",
        "elegant birthday party",
        "sophisticated celebration",
        "upscale birthday"
    ],
    
    # Children's Birthday vibes
    "Princesses": [
        "princess party",
        "royal princess theme",
        "fairy tale princess",
        "magical princess"
    ],
    "Superheroes": [
        "superhero party",
        "comic book theme",
        "hero birthday",
        "action hero party"
    ],
    "Treasure Hunt": [
        "treasure hunt party",
        "adventure party",
        "explorer theme",
        "pirate treasure"
    ],
    "Prehistoric": [
        "dinosaur party",
        "prehistoric theme",
        "cave man party",
        "ancient world"
    ],
    
    # Party Other vibes
    "Corporate": [
        "corporate event",
        "business party",
        "professional gathering",
        "office celebration"
    ]
}

PEXELS_SEARCH_URL = "https://api.pexels.com/v1/search"


def search_pexels(api_key: str, query: str, per_page: int = 30, page: int = 1) -> List[dict]:
    """Call Pexels search API and return photo dicts."""
    headers = {"Authorization": api_key}
    params = {"query": query, "per_page": per_page, "page": page}
    with httpx.Client(timeout=20.0) as client:
        resp = client.get(PEXELS_SEARCH_URL, headers=headers, params=params)
        resp.raise_for_status()
        data = resp.json()
        return data.get("photos", [])


def fetch_vibe_images(api_key: str, vibe_name: str, search_terms: List[str], images_per_vibe: int = 3) -> List[Dict]:
    """
    Fetch images for a specific vibe using multiple search terms.
    
    Args:
        api_key: Pexels API key
        vibe_name: Name of the vibe category
        search_terms: List of search terms to use
        images_per_vibe: Number of images to fetch per vibe
    
    Returns:
        List of image dictionaries with URLs and metadata
    """
    images: List[Dict] = []
    print(f"Fetching images for '{vibe_name}'...")

    for search_term in search_terms:
        if len(images) >= images_per_vibe:
            break
        try:
            print(f"  Searching for: '{search_term}'")
            photos = search_pexels(api_key, search_term, per_page=30, page=1)
            for photo in photos:
                if len(images) >= images_per_vibe:
                    break
                # prefer large2x for better quality without being huge
                src = photo.get("src", {})
                image_url = src.get("large2x") or src.get("large") or src.get("original")
                if not image_url:
                    continue
                if any(img["url"] == image_url for img in images):
                    continue
                image_data = {
                    "url": image_url,
                    "alt_text": photo.get("alt") or f"{vibe_name} - {photo.get('photographer', '')}",
                    "description": f"{vibe_name} style image",
                    "photographer": photo.get("photographer"),
                    "search_term": search_term
                }
                images.append(image_data)
                print(f"    Added image {len(images)}/{images_per_vibe}")
            time.sleep(0.3)
        except Exception as e:
            print(f"  Error searching for '{search_term}': {e}")
            continue

    print(f"  Fetched {len(images)} images for '{vibe_name}'")
    return images


def save_vibe_database(vibe_images: Dict[str, List[Dict]], output_file: str = "vibe_images.json"):
    """
    Save the vibe images database to a JSON file.
    
    Args:
        vibe_images: Dictionary mapping vibe names to their images
        output_file: Output file path
    """
    with open(output_file, 'w') as f:
        json.dump(vibe_images, f, indent=2)
    print(f"Saved vibe database to {output_file}")


def main():
    """Main function to fetch all vibe images."""
    api_key = os.getenv('PEXELS_API_KEY')
    if not api_key:
        print("❌ Error: PEXELS_API_KEY environment variable not set!")
        print("Please set your Pexels API key:")
        print("export PEXELS_API_KEY='your_api_key_here'")
        print("\nGet your API key from: https://www.pexels.com/api/")
        return

    print("🎨 Starting vibe image collection...")
    print(f"📊 Will fetch images for {len(VIBE_CATEGORIES)} vibe categories")
    print()

    vibe_images: Dict[str, List[Dict]] = {}
    for vibe_name, search_terms in VIBE_CATEGORIES.items():
        images = fetch_vibe_images(api_key, vibe_name, search_terms)
        vibe_images[vibe_name] = images
        print()

    save_vibe_database(vibe_images)

    print("\n📈 Summary:")
    for vibe_name, images in vibe_images.items():
        print(f"  {vibe_name}: {len(images)} images")
    print(f"\n✅ Successfully collected {sum(len(images) for images in vibe_images.values())} total images!")
    print("You can now use this data to populate your vibe database.")


if __name__ == "__main__":
    main() 