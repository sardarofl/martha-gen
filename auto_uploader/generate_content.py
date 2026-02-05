#!/usr/bin/env python3
"""
GENERATE CONTENT
Creates posts for Nour using Martha_gen
"""

import json
import os
import random
import requests
from datetime import datetime

WORKSPACE = "/home/ubuntu/clawd"
MARTHA_GEN = f"{WORKSPACE}/Martha_gen"
BANK_FILE = f"{WORKSPACE}/auto_uploader/content_bank.json"

# Nour's content themes
STYLES = [
    "casual summer dress",
    "yoga outfit", 
    "sportswear",
    "elegant evening wear",
    "beachwear",
    "gym clothes",
    "street style",
    "traditional modern fusion",
    "workout leggings and sports bra",
    "comfortable loungewear"
]

SETTINGS = [
    "Cairo cafe",
    "Tagammo3 park",
    "Nile view at sunset",
    "modern gym",
    "yoga studio",
    "beach in Alexandria",
    "Zamalek streets",
    "Maadi villa garden",
    "New Cairo rooftop",
    "Giza pyramids view",
    "Downtown Cairo architecture"
]

CAPTIONS = [
    "Finding peace in the chaos of Cairo ✨🧘‍♀️ #Nour2amar",
    "Morning yoga vibes in Tagammo3 🌅 #WellnessJourney",
    "Healthy body, healthy mind 🌿 #CairoFitness",
    "Egyptian girl living her best life 💫 #Nour2amar",
    "Chasing sunsets and dreams 🌇 #CairoLife",
    "Wellness is a lifestyle, not a destination 🧘‍♀️",
    "Proud to represent Egyptian beauty 🇪🇬✨",
    "Strong women lift each other up 💪 #GirlPower",
    "Morning workout done! 💪 #FitnessMotivation",
    "Self-care Sunday in Cairo 🌸 #SelfLove"
]

HASHTAGS = "#CairoFitness #EgyptWellness #Nour2amar #Tagammo3 #CairoLife #EgyptianBeauty #FitnessMotivation #HealthyLifestyle #YogaLife #WellnessJourney #AIInfluencer #Egypt"

def load_bank():
    if os.path.exists(BANK_FILE):
        with open(BANK_FILE, 'r') as f:
            return json.load(f)
    return []

def save_bank(posts):
    with open(BANK_FILE, 'w') as f:
        json.dump(posts, f, indent=2)

def generate_content(count=10):
    """Generate content using Martha_gen API"""
    print(f"🎨 Generating {count} new posts for Nour...")
    print()
    
    posts = load_bank()
    start_id = len(posts) + 1
    
    for i in range(count):
        style = random.choice(STYLES)
        setting = random.choice(SETTINGS)
        caption = random.choice(CAPTIONS)
        
        # This would call the actual Martha_gen API
        # For now, we create placeholder entries
        post = {
            "id": start_id + i,
            "style": style,
            "setting": setting,
            "caption": caption,
            "hashtags": HASHTAGS,
            "image": None,  # Will be filled by actual generation
            "video": None,  # For TikTok
            "created": datetime.now().isoformat(),
            "posted_ig": False,
            "posted_tiktok": False,
            "ig_url": None,
            "tiktok_url": None
        }
        
        posts.append(post)
        print(f"  ✨ Post {post['id']}: {style} at {setting}")
    
    save_bank(posts)
    print()
    print(f"✅ Generated {count} new posts!")
    print(f"📦 Total in bank: {len(posts)}")
    print()
    print("📝 Next:")
    print("   - Generate actual images using Martha_gen dashboard")
    print("   - Or run: bash start_money.sh → Post to Instagram")

if __name__ == "__main__":
    import sys
    count = 10
    if len(sys.argv) > 1 and sys.argv[1] == "--count":
        count = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    
    generate_content(count)
