from pydantic import BaseModel, Field
from typing import List, Optional, Literal

# Vibe-related schemas - separate from event schemas
class VibeImage(BaseModel):
    """Represents an image associated with a vibe"""
    url: str
    alt_text: str
    description: Optional[str] = None

class PredefinedVibe(BaseModel):
    """A predefined vibe with its metadata and images"""
    id: str
    name: str
    description: str
    images: List[VibeImage] = Field(min_items=1, max_items=12)
    tags: List[str] = []  # e.g., ["rustic", "chic", "outdoor", "romantic"]
    mood: str  # e.g., "romantic", "professional", "playful"
    formality: Literal["casual", "semi-formal", "formal"] = "semi-formal"

class VibeSelection(BaseModel):
    """User's vibe selection"""
    vibe_id: str
    vibe_name: str
    selected_images: List[str] = []  # URLs of selected images
    custom_notes: Optional[str] = None

class ImageUpload(BaseModel):
    """Image upload request"""
    image_url: str
    alt_text: Optional[str] = None

class VibeSuggestion(BaseModel):
    """AI-generated vibe suggestion based on uploaded images"""
    suggested_vibe_id: str
    suggested_vibe_name: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    explanation: str
    alternative_vibes: List[str] = []  # Other vibe IDs that could match

# Community vibe schemas
class CommunityVibeContribution(BaseModel):
    """A vibe contributed by a user to the community"""
    id: str
    event_id: str
    images: List[str]  # URLs of the images
    vibe_name: str
    description: str
    tags: List[str]
    mood: str
    formality: Literal["casual", "semi-formal", "formal"]
    contributor_id: str
    contributor_name: str
    created_at: str
    is_public: bool = True
    usage_count: int = 0

class ContributeVibeRequest(BaseModel):
    """Request to contribute a vibe to the community"""
    eventId: str
    images: List[str]
    vibeName: str
    description: str
    tags: List[str]
    mood: str
    formality: Literal["casual", "semi-formal", "formal"]
    isPublic: bool = True 