"""
Vibe data store - manages predefined vibes and vibe selections
"""
from typing import List, Dict, Optional
from datetime import datetime
import uuid
import firebase_admin
from firebase_admin import credentials, firestore
import os
from .vibe_schemas import PredefinedVibe, VibeImage, VibeSelection, CommunityVibeContribution, ContributeVibeRequest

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

# In-memory storage for vibe selections (event_id -> vibe_selection)
_vibe_selections: Dict[str, VibeSelection] = {}

# In-memory storage for community vibes
_community_vibes: Dict[str, CommunityVibeContribution] = {}

# Predefined vibes with their images and metadata
PREDEFINED_VIBES: List[PredefinedVibe] = [
    PredefinedVibe(
        id="classic",
        name="Classic",
        description="Timeless elegance with traditional elements. Perfect for sophisticated and refined celebrations.",
        images=[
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
        ],
        tags=['modern', 'contemporary', 'minimalist', 'sleek', 'clean'],
        mood="sophisticated",
        formality="semi-formal"
    ),
    PredefinedVibe(
        id="rustic",
        name="Rustic",
        description="Natural and charming atmosphere with organic elements and warm, earthy tones.",
        images=[
        ],
        tags=['rustic', 'natural', 'charming', 'organic', 'earthy'],
        mood="cozy",
        formality="casual"
    ),
    PredefinedVibe(
        id="glamourous",
        name="Glamourous",
        description="Luxurious and opulent atmosphere with sparkle and sophistication.",
        images=[
        ],
        tags=['glamorous', 'luxury', 'opulent', 'sparkly', 'sophisticated'],
        mood="elegant",
        formality="formal"
    ),
    PredefinedVibe(
        id="romantic",
        name="Romantic",
        description="Intimate and passionate atmosphere with soft lighting and romantic touches.",
        images=[
        ],
        tags=['romantic', 'intimate', 'passionate', 'soft', 'loving'],
        mood="romantic",
        formality="semi-formal"
    ),
    PredefinedVibe(
        id="bohemian",
        name="Bohemian",
        description="Free-spirited and artistic atmosphere with eclectic elements and natural beauty.",
        images=[
        ],
        tags=['bohemian', 'free-spirited', 'artistic', 'eclectic', 'natural'],
        mood="creative",
        formality="casual"
    ),
    PredefinedVibe(
        id="beach",
        name="Beach",
        description="Relaxed and breezy atmosphere with ocean views and coastal charm.",
        images=[
        ],
        tags=['beach', 'ocean', 'coastal', 'breezy', 'relaxed'],
        mood="peaceful",
        formality="casual"
    ),
    PredefinedVibe(
        id="formal_birthday",
        name="Formal",
        description="Elegant and sophisticated birthday celebration with upscale atmosphere.",
        images=[
        ],
        tags=['formal', 'elegant', 'sophisticated', 'upscale', 'refined'],
        mood="sophisticated",
        formality="formal"
    ),
    PredefinedVibe(
        id="princesses",
        name="Princesses",
        description="Magical and royal atmosphere perfect for little princesses and fairy tale dreams.",
        images=[
        ],
        tags=['princess', 'magical', 'royal', 'fairy-tale', 'dreamy'],
        mood="magical",
        formality="casual"
    ),
    PredefinedVibe(
        id="superheroes",
        name="Superheroes",
        description="Action-packed and exciting atmosphere for heroic birthday celebrations.",
        images=[
        ],
        tags=['superhero', 'action', 'heroic', 'exciting', 'adventure'],
        mood="energetic",
        formality="casual"
    ),
    PredefinedVibe(
        id="treasure_hunt",
        name="Treasure Hunt",
        description="Adventurous and exploratory atmosphere with mystery and discovery elements.",
        images=[
        ],
        tags=['treasure', 'adventure', 'explorer', 'mystery', 'discovery'],
        mood="adventurous",
        formality="casual"
    ),
    PredefinedVibe(
        id="prehistoric",
        name="Prehistoric",
        description="Dinosaur and ancient world atmosphere with prehistoric adventure elements.",
        images=[
        ],
        tags=['dinosaur', 'prehistoric', 'ancient', 'cave', 'adventure'],
        mood="exciting",
        formality="casual"
    ),
    PredefinedVibe(
        id="corporate",
        name="Corporate",
        description="Professional and business-focused atmosphere for corporate events and gatherings.",
        images=[
        ],
        tags=['corporate', 'professional', 'business', 'formal', 'elegant'],
        mood="professional",
        formality="formal"
    ),
]

# Rest of the file remains the same...
