#!/usr/bin/env python3
"""
Script to update the vibe database with images fetched from Pexels.
This script will update the predefined vibes in vibe_store.py with real images.
"""

import json
import os
import sys

# Add the parent directory to the path so we can import from app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.vibe_store import PREDEFINED_VIBES
from app.vibe_schemas import VibeImage

def load_vibe_images(image_file: str = "vibe_images.json") -> dict:
    """Load the vibe images from the JSON file."""
    if not os.path.exists(image_file):
        print(f"❌ Error: {image_file} not found!")
        print("Please run fetch_vibe_images.py first to get the images.")
        return {}
    
    with open(image_file, 'r') as f:
        return json.load(f)

def update_vibe_store_with_images(vibe_images: dict):
    """Update the vibe_store.py file with the new images."""
    
    # Create the updated vibes list
    updated_vibes = []
    
    for vibe in PREDEFINED_VIBES:
        vibe_name = vibe.name
        if vibe_name in vibe_images:
            # Convert Pexels images to VibeImage objects
            images = []
            for img_data in vibe_images[vibe_name][:3]:  # Take first 3 images
                image = VibeImage(
                    url=img_data['url'],
                    alt_text=img_data['alt_text'],
                    description=img_data['description']
                )
                images.append(image)
            
            # Create updated vibe with new images
            updated_vibe = vibe.model_copy(update={'images': images})
            updated_vibes.append(updated_vibe)
            print(f"✅ Updated '{vibe_name}' with {len(images)} images")
        else:
            # Keep original vibe if no images found
            updated_vibes.append(vibe)
            print(f"⚠️  No images found for '{vibe_name}', keeping original")
    
    return updated_vibes

def generate_vibe_store_code(updated_vibes: list) -> str:
    """Generate the updated vibe_store.py code."""
    
    code = '''"""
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
'''
    
    for vibe in updated_vibes:
        code += f'''    PredefinedVibe(
        id="{vibe.id}",
        name="{vibe.name}",
        description="{vibe.description}",
        images=[
'''
        
        for img in vibe.images:
            code += f'''            VibeImage(
                url="{img.url}",
                alt_text="{img.alt_text}",
                description="{img.description or ''}"
            ),
'''
        
        code += f'''        ],
        tags={vibe.tags},
        mood="{vibe.mood}",
        formality="{vibe.formality}"
    ),
'''
    
    code += ''']

# Rest of the file remains the same...
'''
    
    return code

def main():
    """Main function to update the vibe database."""
    print("🔄 Updating vibe database with Pexels images...")
    
    # Load the vibe images
    vibe_images = load_vibe_images()
    if not vibe_images:
        return
    
    # Update the vibes with new images
    updated_vibes = update_vibe_store_with_images(vibe_images)
    
    # Generate the updated code
    updated_code = generate_vibe_store_code(updated_vibes)
    
    # Write the updated code to a new file
    output_file = "app/vibe_store_updated.py"
    with open(output_file, 'w') as f:
        f.write(updated_code)
    
    print(f"\n✅ Generated updated vibe store: {output_file}")
    print("📝 To apply the changes:")
    print(f"   1. Review {output_file}")
    print("   2. Replace the content of backend/app/vibe_store.py with the new content")
    print("   3. Restart your backend server")
    
    # Print summary
    print("\n📊 Summary:")
    total_images = sum(len(vibe_images.get(vibe.name, [])) for vibe in updated_vibes)
    print(f"   Total vibes: {len(updated_vibes)}")
    print(f"   Total images: {total_images}")
    print(f"   Images per vibe: {total_images // len(updated_vibes)}")

if __name__ == "__main__":
    main() 