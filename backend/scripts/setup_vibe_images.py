#!/usr/bin/env python3
"""
Setup script to fetch vibe images from Pexels and update the database.
This script will:
1. Install required packages
2. Fetch images from Pexels API
3. Update the vibe database
"""

import os
import subprocess
import sys

def run_command(command: str, description: str):
    """Run a command and handle errors."""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"   Error: {e.stderr}")
        return False

def check_api_key():
    """Check if Pexels API key is set."""
    api_key = os.getenv('PEXELS_API_KEY')
    if not api_key:
        print("❌ PEXELS_API_KEY environment variable not set!")
        print("\n📝 To get your API key:")
        print("   1. Go to https://www.pexels.com/api/")
        print("   2. Sign up for a free account")
        print("   3. Get your API key")
        print("   4. Set the environment variable:")
        print("      export PEXELS_API_KEY='your_api_key_here'")
        return False
    return True

def main():
    """Main setup function."""
    print("🎨 Vibe Image Setup Script")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists("requirements.txt"):
        print("❌ Error: Please run this script from the backend directory")
        print("   cd backend && python scripts/setup_vibe_images.py")
        return
    
    # Step 1: Install required packages
    if not run_command("pip install pexels-api-py==0.0.5", "Installing Pexels API library"):
        return
    
    # Step 2: Check API key
    if not check_api_key():
        return
    
    # Step 3: Fetch images
    if not run_command("python scripts/fetch_vibe_images.py", "Fetching vibe images from Pexels"):
        return
    
    # Step 4: Update database
    if not run_command("python scripts/update_vibe_database.py", "Updating vibe database"):
        return
    
    print("\n🎉 Setup completed successfully!")
    print("\n📝 Next steps:")
    print("   1. Review the generated vibe_store_updated.py file")
    print("   2. Replace your current vibe_store.py with the updated version")
    print("   3. Restart your backend server")
    print("   4. Test the vibe selection in your frontend")

if __name__ == "__main__":
    main() 