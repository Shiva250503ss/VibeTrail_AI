"""
Vibe data store - manages predefined vibes and vibe selections
"""
from typing import List, Dict, Optional
from datetime import datetime
import uuid
import firebase_admin
from firebase_admin import credentials, firestore
from datetime import timedelta
from .firebase_init import get_storage_bucket
import os
from .vibe_schemas import PredefinedVibe, VibeImage, VibeSelection, CommunityVibeContribution, ContributeVibeRequest
import json, os

# Initialize Firebase and get Firestore client
try:
    from .firebase_init import get_firestore_client
    db = get_firestore_client()
    FIRESTORE_AVAILABLE = db is not None
    if FIRESTORE_AVAILABLE:
        print("Firestore initialized successfully")
    else:
        print("Firestore not available, using in-memory storage")
except Exception as e:
    print(f"Firestore initialization failed: {e}")
    print("Using in-memory storage only")
    FIRESTORE_AVAILABLE = False
    db = None

# Map vibe
STORAGE_PREFIX_BY_VIBE = {
    # exact “folder” in Firebase Storage
    "rustic": "Vibe Images/Demo - Rustic Modern/",

}

# In-memory storage for vibe selections (event_id -> vibe_selection)
_vibe_selections: Dict[str, VibeSelection] = {}

# In-memory storage for community vibes
_community_vibes: Dict[str, CommunityVibeContribution] = {}

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "vibes")
MANIFEST_PATH = os.path.join(os.path.dirname(__file__), "..", "assets", "vibes", "manifest.json")

def _load_manifest() -> dict:
    try:
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[vibes] manifest load skipped: {e}")
        return {}

def _apply_manifest_to_vibes() -> None:
    data = _load_manifest()
    if not data:
        return

    # Support both shapes:
    # { "images": { "rustic": [...] }}  OR  { "rustic": [...] }
    images_map = data.get("images") or data

    def norm_key(k: str) -> str:
        return (k or "").replace("_", "-").strip().lower()

    # normalize keys once
    by_key = {norm_key(k): v for k, v in images_map.items()}

    for idx, vibe in enumerate(PREDEFINED_VIBES):
        items = (
            by_key.get(norm_key(vibe.id)) or
            by_key.get(norm_key(vibe.name))
        ) or []

        imgs = []
        for item in items[:12]:
            alt = item.get("alt") or item.get("alt_text") or f"{vibe.name} image"
            desc = item.get("desc") or item.get("description")
            url = item.get("url")
            if not url:
                continue
            imgs.append(VibeImage(url=url, alt_text=alt, description=desc))

        if imgs:
            PREDEFINED_VIBES[idx] = vibe.model_copy(update={"images": imgs})

# Predefined vibes with their images and metadata
PREDEFINED_VIBES: List[PredefinedVibe] = [
    PredefinedVibe(
        id="classic",
        name="Classic",
        description="Timeless elegance with traditional elements. Perfect for sophisticated and refined celebrations.",
        images=[
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+1", alt_text="Classic wedding setting", description="Classic style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+2", alt_text="Traditional decor", description="Classic style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+3", alt_text="Elegant ceremony", description="Classic style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+4", alt_text="Timeless design", description="Classic style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+5", alt_text="Sophisticated reception", description="Classic style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+6", alt_text="Traditional flowers", description="Classic style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+7", alt_text="Classic cake", description="Classic style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+8", alt_text="Elegant dress", description="Classic style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+9", alt_text="Traditional venue", description="Classic style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+10", alt_text="Classic ceremony", description="Classic style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+11", alt_text="Timeless elements", description="Classic style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+12", alt_text="Elegant atmosphere", description="Classic style image"),
        ],
        tags=['classic', 'traditional', 'elegant', 'timeless', 'sophisticated'],
        mood="romantic",
        formality="formal"
    ),
    PredefinedVibe(
        id="modern",
        name="Modern",
        description="Contemporary and sleek design with clean lines and minimalist aesthetics.",
        images=[
            VibeImage(url="https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+1", alt_text="Modern wedding setting", description="Modern style image"),
            VibeImage(url="https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+2", alt_text="Contemporary decor", description="Modern style image"),
            VibeImage(url="https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+3", alt_text="Sleek ceremony", description="Modern style image"),
            VibeImage(url="https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+4", alt_text="Clean design", description="Modern style image"),
            VibeImage(url="https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+5", alt_text="Minimalist reception", description="Modern style image"),
            VibeImage(url="https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+6", alt_text="Contemporary flowers", description="Modern style image"),
            VibeImage(url="https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+7", alt_text="Modern cake", description="Modern style image"),
            VibeImage(url="https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+8", alt_text="Sleek dress", description="Modern style image"),
            VibeImage(url="https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+9", alt_text="Contemporary venue", description="Modern style image"),
            VibeImage(url="https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+10", alt_text="Modern ceremony", description="Modern style image"),
            VibeImage(url="https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+11", alt_text="Clean elements", description="Modern style image"),
            VibeImage(url="https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+12", alt_text="Contemporary atmosphere", description="Modern style image"),
        ],
        tags=['modern', 'contemporary', 'sleek', 'minimalist', 'clean'],
        mood="sophisticated",
        formality="semi-formal"
    ),
    PredefinedVibe(
        id="rustic",
        name="Rustic",
        description="Natural and charming with wooden elements, vintage touches, and countryside appeal.",
        images=[
            VibeImage(url="https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+1", alt_text="Rustic wedding setting", description="Rustic style image"),
            VibeImage(url="https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+2", alt_text="Wooden decor", description="Rustic style image"),
            VibeImage(url="https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+3", alt_text="Barn ceremony", description="Rustic style image"),
            VibeImage(url="https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+4", alt_text="Country design", description="Rustic style image"),
            VibeImage(url="https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+5", alt_text="Vintage reception", description="Rustic style image"),
            VibeImage(url="https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+6", alt_text="Natural flowers", description="Rustic style image"),
            VibeImage(url="https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+7", alt_text="Rustic cake", description="Rustic style image"),
            VibeImage(url="https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+8", alt_text="Country dress", description="Rustic style image"),
            VibeImage(url="https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+9", alt_text="Barn venue", description="Rustic style image"),
            VibeImage(url="https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+10", alt_text="Rustic ceremony", description="Rustic style image"),
            VibeImage(url="https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+11", alt_text="Wooden elements", description="Rustic style image"),
            VibeImage(url="https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+12", alt_text="Countryside atmosphere", description="Rustic style image"),
        ],
        tags=['rustic', 'natural', 'wooden', 'vintage', 'countryside'],
        mood="charming",
        formality="casual"
    ),
    PredefinedVibe(
        id="glamourous",
        name="Glamourous",
        description="Luxurious and opulent with sparkle, gold accents, and high-end elegance.",
        images=[
            VibeImage(url="https://placehold.co/400x400/FFD700/000000?text=Glamourous+1", alt_text="Glamourous wedding setting", description="Glamourous style image"),
            VibeImage(url="https://placehold.co/400x400/FFD700/000000?text=Glamourous+2", alt_text="Luxury decor", description="Glamourous style image"),
            VibeImage(url="https://placehold.co/400x400/FFD700/000000?text=Glamourous+3", alt_text="Opulent ceremony", description="Glamourous style image"),
            VibeImage(url="https://placehold.co/400x400/FFD700/000000?text=Glamourous+4", alt_text="Sparkling design", description="Glamourous style image"),
            VibeImage(url="https://placehold.co/400x400/FFD700/000000?text=Glamourous+5", alt_text="High-end reception", description="Glamourous style image"),
            VibeImage(url="https://placehold.co/400x400/FFD700/000000?text=Glamourous+6", alt_text="Gold flowers", description="Glamourous style image"),
            VibeImage(url="https://placehold.co/400x400/FFD700/000000?text=Glamourous+7", alt_text="Luxury cake", description="Glamourous style image"),
            VibeImage(url="https://placehold.co/400x400/FFD700/000000?text=Glamourous+8", alt_text="Glamourous dress", description="Glamourous style image"),
            VibeImage(url="https://placehold.co/400x400/FFD700/000000?text=Glamourous+9", alt_text="Luxury venue", description="Glamourous style image"),
            VibeImage(url="https://placehold.co/400x400/FFD700/000000?text=Glamourous+10", alt_text="Opulent ceremony", description="Glamourous style image"),
            VibeImage(url="https://placehold.co/400x400/FFD700/000000?text=Glamourous+11", alt_text="Gold elements", description="Glamourous style image"),
            VibeImage(url="https://placehold.co/400x400/FFD700/000000?text=Glamourous+12", alt_text="Luxury atmosphere", description="Glamourous style image"),
        ],
        tags=['glamourous', 'luxury', 'opulent', 'sparkle', 'gold'],
        mood="elegant",
        formality="formal"
    ),
    PredefinedVibe(
        id="romantic",
        name="Romantic",
        description="Intimate and passionate with soft lighting, delicate details, and love-filled atmosphere.",
        images=[
            VibeImage(url="https://placehold.co/400x400/FF69B4/FFFFFF?text=Romantic+1", alt_text="Romantic wedding setting", description="Romantic style image"),
            VibeImage(url="https://placehold.co/400x400/FF69B4/FFFFFF?text=Romantic+2", alt_text="Soft decor", description="Romantic style image"),
            VibeImage(url="https://placehold.co/400x400/FF69B4/FFFFFF?text=Romantic+3", alt_text="Intimate ceremony", description="Romantic style image"),
            VibeImage(url="https://placehold.co/400x400/FF69B4/FFFFFF?text=Romantic+4", alt_text="Delicate design", description="Romantic style image"),
            VibeImage(url="https://placehold.co/400x400/FF69B4/FFFFFF?text=Romantic+5", alt_text="Passionate reception", description="Romantic style image"),
            VibeImage(url="https://placehold.co/400x400/FF69B4/FFFFFF?text=Romantic+6", alt_text="Soft flowers", description="Romantic style image"),
            VibeImage(url="https://placehold.co/400x400/FF69B4/FFFFFF?text=Romantic+7", alt_text="Romantic cake", description="Romantic style image"),
            VibeImage(url="https://placehold.co/400x400/FF69B4/FFFFFF?text=Romantic+8", alt_text="Delicate dress", description="Romantic style image"),
            VibeImage(url="https://placehold.co/400x400/FF69B4/FFFFFF?text=Romantic+9", alt_text="Intimate venue", description="Romantic style image"),
            VibeImage(url="https://placehold.co/400x400/FF69B4/FFFFFF?text=Romantic+10", alt_text="Romantic ceremony", description="Romantic style image"),
            VibeImage(url="https://placehold.co/400x400/FF69B4/FFFFFF?text=Romantic+11", alt_text="Soft elements", description="Romantic style image"),
            VibeImage(url="https://placehold.co/400x400/FF69B4/FFFFFF?text=Romantic+12", alt_text="Love-filled atmosphere", description="Romantic style image"),
        ],
        tags=['romantic', 'intimate', 'passionate', 'soft', 'delicate'],
        mood="romantic",
        formality="semi-formal"
    ),
    PredefinedVibe(
        id="bohemian",
        name="Bohemian",
        description="Free-spirited and artistic with eclectic elements, natural textures, and creative flair.",
        images=[
            VibeImage(url="https://placehold.co/400x400/8A2BE2/FFFFFF?text=Bohemian+1", alt_text="Bohemian wedding setting", description="Bohemian style image"),
            VibeImage(url="https://placehold.co/400x400/8A2BE2/FFFFFF?text=Bohemian+2", alt_text="Eclectic decor", description="Bohemian style image"),
            VibeImage(url="https://placehold.co/400x400/8A2BE2/FFFFFF?text=Bohemian+3", alt_text="Free-spirited ceremony", description="Bohemian style image"),
            VibeImage(url="https://placehold.co/400x400/8A2BE2/FFFFFF?text=Bohemian+4", alt_text="Artistic design", description="Bohemian style image"),
            VibeImage(url="https://placehold.co/400x400/8A2BE2/FFFFFF?text=Bohemian+5", alt_text="Creative reception", description="Bohemian style image"),
            VibeImage(url="https://placehold.co/400x400/8A2BE2/FFFFFF?text=Bohemian+6", alt_text="Natural flowers", description="Bohemian style image"),
            VibeImage(url="https://placehold.co/400x400/8A2BE2/FFFFFF?text=Bohemian+7", alt_text="Bohemian cake", description="Bohemian style image"),
            VibeImage(url="https://placehold.co/400x400/8A2BE2/FFFFFF?text=Bohemian+8", alt_text="Artistic dress", description="Bohemian style image"),
            VibeImage(url="https://placehold.co/400x400/8A2BE2/FFFFFF?text=Bohemian+9", alt_text="Eclectic venue", description="Bohemian style image"),
            VibeImage(url="https://placehold.co/400x400/8A2BE2/FFFFFF?text=Bohemian+10", alt_text="Bohemian ceremony", description="Bohemian style image"),
            VibeImage(url="https://placehold.co/400x400/8A2BE2/FFFFFF?text=Bohemian+11", alt_text="Creative elements", description="Bohemian style image"),
            VibeImage(url="https://placehold.co/400x400/8A2BE2/FFFFFF?text=Bohemian+12", alt_text="Free-spirited atmosphere", description="Bohemian style image"),
        ],
        tags=['bohemian', 'free-spirited', 'artistic', 'eclectic', 'creative'],
        mood="adventurous",
        formality="casual"
    ),
    PredefinedVibe(
        id="beach",
        name="Beach",
        description="Relaxed and tropical with ocean vibes, sandy textures, and coastal charm.",
        images=[
            VibeImage(url="https://placehold.co/400x400/00CED1/FFFFFF?text=Beach+1", alt_text="Beach wedding setting", description="Beach style image"),
            VibeImage(url="https://placehold.co/400x400/00CED1/FFFFFF?text=Beach+2", alt_text="Ocean decor", description="Beach style image"),
            VibeImage(url="https://placehold.co/400x400/00CED1/FFFFFF?text=Beach+3", alt_text="Coastal ceremony", description="Beach style image"),
            VibeImage(url="https://placehold.co/400x400/00CED1/FFFFFF?text=Beach+4", alt_text="Tropical design", description="Beach style image"),
            VibeImage(url="https://placehold.co/400x400/00CED1/FFFFFF?text=Beach+5", alt_text="Relaxed reception", description="Beach style image"),
            VibeImage(url="https://placehold.co/400x400/00CED1/FFFFFF?text=Beach+6", alt_text="Sandy flowers", description="Beach style image"),
            VibeImage(url="https://placehold.co/400x400/00CED1/FFFFFF?text=Beach+7", alt_text="Beach cake", description="Beach style image"),
            VibeImage(url="https://placehold.co/400x400/00CED1/FFFFFF?text=Beach+8", alt_text="Coastal dress", description="Beach style image"),
            VibeImage(url="https://placehold.co/400x400/00CED1/FFFFFF?text=Beach+9", alt_text="Ocean venue", description="Beach style image"),
            VibeImage(url="https://placehold.co/400x400/00CED1/FFFFFF?text=Beach+10", alt_text="Beach ceremony", description="Beach style image"),
            VibeImage(url="https://placehold.co/400x400/00CED1/FFFFFF?text=Beach+11", alt_text="Tropical elements", description="Beach style image"),
            VibeImage(url="https://placehold.co/400x400/00CED1/FFFFFF?text=Beach+12", alt_text="Coastal atmosphere", description="Beach style image"),
        ],
        tags=['beach', 'ocean', 'tropical', 'coastal', 'relaxed'],
        mood="peaceful",
        formality="casual"
    ),
    PredefinedVibe(
        id="formal",
        name="Formal",
        description="Sophisticated and professional with structured elegance and corporate sophistication.",
        images=[
            VibeImage(url="https://placehold.co/400x400/000080/FFFFFF?text=Formal+1", alt_text="Formal wedding setting", description="Formal style image"),
            VibeImage(url="https://placehold.co/400x400/000080/FFFFFF?text=Formal+2", alt_text="Professional decor", description="Formal style image"),
            VibeImage(url="https://placehold.co/400x400/000080/FFFFFF?text=Formal+3", alt_text="Structured ceremony", description="Formal style image"),
            VibeImage(url="https://placehold.co/400x400/000080/FFFFFF?text=Formal+4", alt_text="Refined design", description="Formal style image"),
            VibeImage(url="https://placehold.co/400x400/000080/FFFFFF?text=Formal+5", alt_text="Sophisticated reception", description="Formal style image"),
            VibeImage(url="https://placehold.co/400x400/000080/FFFFFF?text=Formal+6", alt_text="Elegant flowers", description="Formal style image"),
            VibeImage(url="https://placehold.co/400x400/000080/FFFFFF?text=Formal+7", alt_text="Formal cake", description="Formal style image"),
            VibeImage(url="https://placehold.co/400x400/000080/FFFFFF?text=Formal+8", alt_text="Professional dress", description="Formal style image"),
            VibeImage(url="https://placehold.co/400x400/000080/FFFFFF?text=Formal+9", alt_text="Structured venue", description="Formal style image"),
            VibeImage(url="https://placehold.co/400x400/000080/FFFFFF?text=Formal+10", alt_text="Formal ceremony", description="Formal style image"),
            VibeImage(url="https://placehold.co/400x400/000080/FFFFFF?text=Formal+11", alt_text="Refined elements", description="Formal style image"),
            VibeImage(url="https://placehold.co/400x400/000080/FFFFFF?text=Formal+12", alt_text="Professional atmosphere", description="Formal style image"),
        ],
        tags=['formal', 'professional', 'sophisticated', 'structured', 'refined'],
        mood="elegant",
        formality="formal"
    ),
    PredefinedVibe(
        id="princesses",
        name="Princesses",
        description="Magical and royal with fairy tale elements, sparkles, and enchanting princess themes.",
        images=[
            VibeImage(url="https://placehold.co/400x400/FFB6C1/000000?text=Princesses+1", alt_text="Princess party setting", description="Princesses style image"),
            VibeImage(url="https://placehold.co/400x400/FFB6C1/000000?text=Princesses+2", alt_text="Royal decor", description="Princesses style image"),
            VibeImage(url="https://placehold.co/400x400/FFB6C1/000000?text=Princesses+3", alt_text="Magical ceremony", description="Princesses style image"),
            VibeImage(url="https://placehold.co/400x400/FFB6C1/000000?text=Princesses+4", alt_text="Fairy tale design", description="Princesses style image"),
            VibeImage(url="https://placehold.co/400x400/FFB6C1/000000?text=Princesses+5", alt_text="Enchanting reception", description="Princesses style image"),
            VibeImage(url="https://placehold.co/400x400/FFB6C1/000000?text=Princesses+6", alt_text="Sparkling flowers", description="Princesses style image"),
            VibeImage(url="https://placehold.co/400x400/FFB6C1/000000?text=Princesses+7", alt_text="Princess cake", description="Princesses style image"),
            VibeImage(url="https://placehold.co/400x400/FFB6C1/000000?text=Princesses+8", alt_text="Royal dress", description="Princesses style image"),
            VibeImage(url="https://placehold.co/400x400/FFB6C1/000000?text=Princesses+9", alt_text="Magical venue", description="Princesses style image"),
            VibeImage(url="https://placehold.co/400x400/FFB6C1/000000?text=Princesses+10", alt_text="Princess ceremony", description="Princesses style image"),
            VibeImage(url="https://placehold.co/400x400/FFB6C1/000000?text=Princesses+11", alt_text="Fairy tale elements", description="Princesses style image"),
            VibeImage(url="https://placehold.co/400x400/FFB6C1/000000?text=Princesses+12", alt_text="Enchanting atmosphere", description="Princesses style image"),
        ],
        tags=['princesses', 'royal', 'magical', 'fairy tale', 'sparkles'],
        mood="magical",
        formality="casual"
    ),
    PredefinedVibe(
        id="superheroes",
        name="Superheroes",
        description="Action-packed and heroic with comic book elements, bold colors, and powerful themes.",
        images=[
            VibeImage(url="https://placehold.co/400x400/FF4500/FFFFFF?text=Superheroes+1", alt_text="Superhero party setting", description="Superheroes style image"),
            VibeImage(url="https://placehold.co/400x400/FF4500/FFFFFF?text=Superheroes+2", alt_text="Action decor", description="Superheroes style image"),
            VibeImage(url="https://placehold.co/400x400/FF4500/FFFFFF?text=Superheroes+3", alt_text="Heroic ceremony", description="Superheroes style image"),
            VibeImage(url="https://placehold.co/400x400/FF4500/FFFFFF?text=Superheroes+4", alt_text="Comic book design", description="Superheroes style image"),
            VibeImage(url="https://placehold.co/400x400/FF4500/FFFFFF?text=Superheroes+5", alt_text="Powerful reception", description="Superheroes style image"),
            VibeImage(url="https://placehold.co/400x400/FF4500/FFFFFF?text=Superheroes+6", alt_text="Bold flowers", description="Superheroes style image"),
            VibeImage(url="https://placehold.co/400x400/FF4500/FFFFFF?text=Superheroes+7", alt_text="Superhero cake", description="Superheroes style image"),
            VibeImage(url="https://placehold.co/400x400/FF4500/FFFFFF?text=Superheroes+8", alt_text="Action dress", description="Superheroes style image"),
            VibeImage(url="https://placehold.co/400x400/FF4500/FFFFFF?text=Superheroes+9", alt_text="Heroic venue", description="Superheroes style image"),
            VibeImage(url="https://placehold.co/400x400/FF4500/FFFFFF?text=Superheroes+10", alt_text="Superhero ceremony", description="Superheroes style image"),
            VibeImage(url="https://placehold.co/400x400/FF4500/FFFFFF?text=Superheroes+11", alt_text="Comic elements", description="Superheroes style image"),
            VibeImage(url="https://placehold.co/400x400/FF4500/FFFFFF?text=Superheroes+12", alt_text="Powerful atmosphere", description="Superheroes style image"),
        ],
        tags=['superheroes', 'action', 'heroic', 'comic book', 'powerful'],
        mood="energetic",
        formality="casual"
    ),
    PredefinedVibe(
        id="treasure-hunt",
        name="Treasure Hunt",
        description="Adventurous and exciting with explorer themes, maps, and discovery elements.",
        images=[
            VibeImage(url="https://placehold.co/400x400/228B22/FFFFFF?text=Treasure+Hunt+1", alt_text="Treasure hunt party setting", description="Treasure Hunt style image"),
            VibeImage(url="https://placehold.co/400x400/228B22/FFFFFF?text=Treasure+Hunt+2", alt_text="Adventure decor", description="Treasure Hunt style image"),
            VibeImage(url="https://placehold.co/400x400/228B22/FFFFFF?text=Treasure+Hunt+3", alt_text="Explorer ceremony", description="Treasure Hunt style image"),
            VibeImage(url="https://placehold.co/400x400/228B22/FFFFFF?text=Treasure+Hunt+4", alt_text="Map design", description="Treasure Hunt style image"),
            VibeImage(url="https://placehold.co/400x400/228B22/FFFFFF?text=Treasure+Hunt+5", alt_text="Exciting reception", description="Treasure Hunt style image"),
            VibeImage(url="https://placehold.co/400x400/228B22/FFFFFF?text=Treasure+Hunt+6", alt_text="Discovery flowers", description="Treasure Hunt style image"),
            VibeImage(url="https://placehold.co/400x400/228B22/FFFFFF?text=Treasure+Hunt+7", alt_text="Treasure cake", description="Treasure Hunt style image"),
            VibeImage(url="https://placehold.co/400x400/228B22/FFFFFF?text=Treasure+Hunt+8", alt_text="Adventure dress", description="Treasure Hunt style image"),
            VibeImage(url="https://placehold.co/400x400/228B22/FFFFFF?text=Treasure+Hunt+9", alt_text="Explorer venue", description="Treasure Hunt style image"),
            VibeImage(url="https://placehold.co/400x400/228B22/FFFFFF?text=Treasure+Hunt+10", alt_text="Treasure ceremony", description="Treasure Hunt style image"),
            VibeImage(url="https://placehold.co/400x400/228B22/FFFFFF?text=Treasure+Hunt+11", alt_text="Map elements", description="Treasure Hunt style image"),
            VibeImage(url="https://placehold.co/400x400/228B22/FFFFFF?text=Treasure+Hunt+12", alt_text="Adventure atmosphere", description="Treasure Hunt style image"),
        ],
        tags=['treasure-hunt', 'adventure', 'explorer', 'maps', 'discovery'],
        mood="adventurous",
        formality="casual"
    ),
    PredefinedVibe(
        id="prehistoric",
        name="Prehistoric",
        description="Ancient and wild with dinosaur themes, cave elements, and prehistoric adventure.",
        images=[
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Prehistoric+1", alt_text="Prehistoric party setting", description="Prehistoric style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Prehistoric+2", alt_text="Ancient decor", description="Prehistoric style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Prehistoric+3", alt_text="Dinosaur ceremony", description="Prehistoric style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Prehistoric+4", alt_text="Cave design", description="Prehistoric style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Prehistoric+5", alt_text="Wild reception", description="Prehistoric style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Prehistoric+6", alt_text="Ancient flowers", description="Prehistoric style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Prehistoric+7", alt_text="Prehistoric cake", description="Prehistoric style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Prehistoric+8", alt_text="Dinosaur dress", description="Prehistoric style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Prehistoric+9", alt_text="Cave venue", description="Prehistoric style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Prehistoric+10", alt_text="Prehistoric ceremony", description="Prehistoric style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Prehistoric+11", alt_text="Ancient elements", description="Prehistoric style image"),
            VibeImage(url="https://placehold.co/400x400/8B4513/FFFFFF?text=Prehistoric+12", alt_text="Wild atmosphere", description="Prehistoric style image"),
        ],
        tags=['prehistoric', 'ancient', 'dinosaur', 'cave', 'wild'],
        mood="adventurous",
        formality="casual"
    ),
    PredefinedVibe(
        id="corporate",
        name="Corporate",
        description="Professional and business-focused with structured elegance and corporate sophistication.",
        images=[
            VibeImage(url="https://placehold.co/400x400/696969/FFFFFF?text=Corporate+1", alt_text="Corporate event setting", description="Corporate style image"),
            VibeImage(url="https://placehold.co/400x400/696969/FFFFFF?text=Corporate+2", alt_text="Business decor", description="Corporate style image"),
            VibeImage(url="https://placehold.co/400x400/696969/FFFFFF?text=Corporate+3", alt_text="Professional ceremony", description="Corporate style image"),
            VibeImage(url="https://placehold.co/400x400/696969/FFFFFF?text=Corporate+4", alt_text="Structured design", description="Corporate style image"),
            VibeImage(url="https://placehold.co/400x400/696969/FFFFFF?text=Corporate+5", alt_text="Business reception", description="Corporate style image"),
            VibeImage(url="https://placehold.co/400x400/696969/FFFFFF?text=Corporate+6", alt_text="Professional flowers", description="Corporate style image"),
            VibeImage(url="https://placehold.co/400x400/696969/FFFFFF?text=Corporate+7", alt_text="Corporate cake", description="Corporate style image"),
            VibeImage(url="https://placehold.co/400x400/696969/FFFFFF?text=Corporate+8", alt_text="Business dress", description="Corporate style image"),
            VibeImage(url="https://placehold.co/400x400/696969/FFFFFF?text=Corporate+9", alt_text="Professional venue", description="Corporate style image"),
            VibeImage(url="https://placehold.co/400x400/696969/FFFFFF?text=Corporate+10", alt_text="Corporate ceremony", description="Corporate style image"),
            VibeImage(url="https://placehold.co/400x400/696969/FFFFFF?text=Corporate+11", alt_text="Business elements", description="Corporate style image"),
            VibeImage(url="https://placehold.co/400x400/696969/FFFFFF?text=Corporate+12", alt_text="Professional atmosphere", description="Corporate style image"),
        ],
        tags=['corporate', 'business', 'professional', 'structured', 'sophisticated'],
        mood="professional",
        formality="formal"
    )
]

# apply manifest images over the placeholders
_apply_manifest_to_vibes()

def _make_download_url(blob):
    """Prefer a time-limited signed URL (keeps bucket private)."""
    try:
        return blob.generate_signed_url(
            expiration=timedelta(days=7),
            method="GET",
        )
    except Exception:
        # Fallback: public-style URL (works only if object is public or has a token)
        from urllib.parse import quote
        bucket = blob.bucket.name
        return (
            f"https://firebasestorage.googleapis.com/v0/b/{bucket}/o/"
            f"{quote(blob.name, safe='')}"
            f"?alt=media"
        )

def _apply_storage_images_to_vibes(limit_per_vibe: int = 12):
    try:
        bucket = get_storage_bucket()
        if not bucket:
            print("[vibes] storage not available; skipping storage override")
            return

        idx_by_id = {v.id.lower(): i for i, v in enumerate(PREDEFINED_VIBES)}
        for vibe_id, prefix in STORAGE_PREFIX_BY_VIBE.items():
            if vibe_id not in idx_by_id:
                continue
            blobs = bucket.list_blobs(prefix=prefix)
            imgs = []
            for b in blobs:
                if b.name.endswith("/"):
                    continue
                url = _make_download_url(b)
                imgs.append(VibeImage(url=url, alt_text=f"{vibe_id} image",
                                      description=f"{vibe_id} style image"))
                if len(imgs) >= limit_per_vibe:
                    break

            if imgs:
                i = idx_by_id[vibe_id]
                PREDEFINED_VIBES[i] = PREDEFINED_VIBES[i].model_copy(update={"images": imgs})
                print(f"[vibes] loaded {len(imgs)} images from Storage for '{vibe_id}'")
    except Exception as e:
        print(f"[vibes] storage override failed: {e}")

_apply_storage_images_to_vibes()
# === Re-added helper APIs required by main.py ===

def get_all_vibes() -> List[PredefinedVibe]:
    """Return all predefined vibes."""
    return PREDEFINED_VIBES


def get_vibe_by_id(vibe_id: str) -> Optional[PredefinedVibe]:
    """Return a predefined vibe by its id, or None if not found."""
    for vibe in PREDEFINED_VIBES:
        if vibe.id == vibe_id:
            return vibe
    return None


def save_vibe_selection(event_id: str, vibe_selection: VibeSelection) -> None:
    """Persist the user's vibe selection for an event (in-memory)."""
    _vibe_selections[event_id] = vibe_selection


def get_vibe_selection(event_id: str) -> Optional[VibeSelection]:
    """Fetch the user's vibe selection for an event (in-memory)."""
    return _vibe_selections.get(event_id)


def analyze_uploaded_images(image_urls: List[str]) -> dict:
    """
    Mock AI analysis for uploaded images. Returns a suggested vibe and explanation.
    In the future, this will call a real AI vision service.
    """
    import random
    suggested_vibe = random.choice(PREDEFINED_VIBES)
    return {
        "suggested_vibe_id": suggested_vibe.id,
        "suggested_vibe_name": suggested_vibe.name,
        "confidence_score": 0.85,
        "explanation": (
            f"Based on your uploaded images, we detected elements that match the {suggested_vibe.name} "
            f"vibe. The color palette and style suggest this would be a great match."
        ),
        "alternative_vibes": [v.id for v in PREDEFINED_VIBES if v.id != suggested_vibe.id][:2],
    }


# === Community vibes helpers ===

def _contribution_to_model(contribution: ContributeVibeRequest, contributor_id: str, contributor_name: str) -> CommunityVibeContribution:
    """Convert request to CommunityVibeContribution with generated id and timestamps."""
    vibe_id = str(uuid.uuid4())
    created_at = datetime.utcnow().isoformat()
    model = CommunityVibeContribution(
        id=vibe_id,
        event_id=contribution.eventId,
        images=contribution.images,
        vibe_name=contribution.vibeName,
        description=contribution.description,
        tags=contribution.tags,
        mood=contribution.mood,
        formality=contribution.formality,
        contributor_id=contributor_id,
        contributor_name=contributor_name,
        created_at=created_at,
        is_public=contribution.isPublic,
        usage_count=0,
    )
    return model


def contribute_vibe_to_community(contribution: ContributeVibeRequest, contributor_id: str, contributor_name: str) -> CommunityVibeContribution:
    """Create a community vibe in Firestore if available, and also cache in-memory."""
    model = _contribution_to_model(contribution, contributor_id, contributor_name)

    # Save to Firestore if configured
    if FIRESTORE_AVAILABLE and db is not None:
        try:
            doc_ref = db.collection("community_vibes").document(model.id)
            doc_ref.set({
                "event_id": model.event_id,
                "images": model.images,
                "vibe_name": model.vibe_name,
                "description": model.description,
                "tags": model.tags,
                "mood": model.mood,
                "formality": model.formality,
                "contributor_id": model.contributor_id,
                "contributor_name": model.contributor_name,
                "created_at": model.created_at,
                "is_public": model.is_public,
                "usage_count": model.usage_count,
            })
        except Exception as e:
            print(f"Failed to write community vibe to Firestore: {e}")

    _community_vibes[model.id] = model
    return model


def _community_doc_to_predefined_like(doc_id: str, data: Dict) -> Dict:
    """Map a community vibe document to a PredefinedVibe-like dict for the frontend UI."""
    images_block = [
        {
            "url": url,
            "alt_text": data.get("vibe_name", "Community Vibe"),
            "description": data.get("description") or "Community image",
        }
        for url in (data.get("images") or [])[:3]
    ]
    return {
        "id": doc_id,
        "name": data.get("vibe_name", "Community Vibe"),
        "description": data.get("description", ""),
        "images": images_block,
        "tags": data.get("tags", []),
        "mood": data.get("mood", "casual"),
        "formality": data.get("formality", "casual"),
        "isCommunityContributed": True,
        "contributorId": data.get("contributor_id", ""),
        "contributorName": data.get("contributor_name", ""),
        "createdAt": data.get("created_at", ""),
        "usageCount": data.get("usage_count", 0),
    }


def get_community_vibes() -> List[Dict]:
    """Return all public community vibes from Firestore (if available) or memory."""
    vibes: List[Dict] = []
    if FIRESTORE_AVAILABLE and db is not None:
        try:
            docs = db.collection("community_vibes").where("is_public", "==", True).stream()
            for doc in docs:
                vibes.append(_community_doc_to_predefined_like(doc.id, doc.to_dict()))
            return vibes
        except Exception as e:
            print(f"Failed to fetch community vibes from Firestore: {e}")

    # Fallback to in-memory cache
    for vid, model in _community_vibes.items():
        data = model.model_dump()
        vibes.append(_community_doc_to_predefined_like(vid, data))
    return vibes


def get_community_vibe_by_id(vibe_id: str) -> Optional[Dict]:
    """Return a specific community vibe by ID."""
    if FIRESTORE_AVAILABLE and db is not None:
        try:
            snap = db.collection("community_vibes").document(vibe_id).get()
            if snap.exists:
                return _community_doc_to_predefined_like(snap.id, snap.to_dict())
        except Exception as e:
            print(f"Failed to fetch community vibe by id from Firestore: {e}")
    model = _community_vibes.get(vibe_id)
    if not model:
        return None
    return _community_doc_to_predefined_like(vibe_id, model.model_dump())


def increment_vibe_usage(vibe_id: str) -> None:
    """Increment usage counter for a community vibe."""
    if FIRESTORE_AVAILABLE and db is not None:
        try:
            db.collection("community_vibes").document(vibe_id).update({
                "usage_count": firestore.Increment(1)
            })
        except Exception as e:
            print(f"Failed to increment usage in Firestore: {e}")
    if vibe_id in _community_vibes:
        _community_vibes[vibe_id].usage_count += 1


def search_community_vibes(query: str) -> List[Dict]:
    """Very simple substring search over name and tags."""
    q = (query or "").strip().lower()
    if not q:
        return get_community_vibes()
    results: List[Dict] = []
    for vibe in get_community_vibes():
        name = (vibe.get("name") or "").lower()
        tags = [str(t).lower() for t in (vibe.get("tags") or [])]
        if q in name or any(q in t for t in tags):
            results.append(vibe)
    return results
