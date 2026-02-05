#!/usr/bin/env python3
"""
MANUAL POST HELPER
Give you everything to post manually RIGHT NOW
"""

import json
import base64

WORKSPACE = "/home/ubuntu/clawd"
BANK_FILE = f"{WORKSPACE}/auto_uploader/content_bank.json"

def load_bank():
    with open(BANK_FILE, 'r') as f:
        return json.load(f)

def main():
    posts = load_bank()
    ready = [p for p in posts if p.get('image') and not p.get('posted_tiktok')]
    
    if not ready:
        print("No posts ready!")
        return
    
    post = ready[0]
    
    print("="*60)
    print("📱 POST THIS TO TIKTOK RIGHT NOW")
    print("="*60)
    print()
    print(f"📷 Image file: {post['image']}")
    print()
    print("📝 COPY THIS CAPTION:")
    print("-"*60)
    print(f"{post['caption']}")
    print()
    print("#fyp #cairo #wellness #nour2amar #egypt #tagammo3 #yoga #mindfulliving #cairofitness #egyptianbeauty")
    print("-"*60)
    print()
    print("🔥 SOUNDS TO USE:")
    print("   - Search: 'trending' or 'viral'")
    print("   - Use popular Egyptian/Arabic songs")
    print()
    print("📤 STEPS:")
    print("   1. Open TikTok app")
    print("   2. Tap '+' to create")
    print("   3. Upload the image file above")
    print("   4. Add caption")
    print("   5. Post!")
    print()
    print(f"Image location: {post['image']}")
    print()
    print("Download it from the server or I'll base64 encode it.")
    print("="*60)

if __name__ == "__main__":
    main()
