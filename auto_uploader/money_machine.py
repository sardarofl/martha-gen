#!/usr/bin/env python3
"""
NOUR AUTO-UPLOADER SYSTEM
Automated posting to Instagram & TikTok
Built for Mo by Martha 💰
"""

import os
import json
import time
import random
import requests
from datetime import datetime
from pathlib import Path

# Config
WORKSPACE = "/home/ubuntu/clawd"
MARTHA_GEN = f"{WORKSPACE}/Martha_gen"
UPLOADS_DIR = f"{MARTHA_GEN}/uploads"
GENERATED_DIR = f"{MARTHA_GEN}/generated"
LOG_FILE = f"{WORKSPACE}/auto_uploader/post_log.json"

# Ensure directories exist
os.makedirs(f"{WORKSPACE}/auto_uploader", exist_ok=True)

class ContentBank:
    """Manages generated content ready for posting"""
    
    def __init__(self):
        self.posts = []
        self.load_bank()
    
    def load_bank(self):
        """Load existing content bank"""
        bank_file = f"{WORKSPACE}/auto_uploader/content_bank.json"
        if os.path.exists(bank_file):
            with open(bank_file, 'r') as f:
                self.posts = json.load(f)
        print(f"📦 Content bank: {len(self.posts)} posts ready")
    
    def save_bank(self):
        """Save content bank"""
        bank_file = f"{WORKSPACE}/auto_uploader/content_bank.json"
        with open(bank_file, 'w') as f:
            json.dump(self.posts, f, indent=2)
    
    def add_post(self, image_path, caption, hashtags, style, setting):
        """Add new post to bank"""
        post = {
            "id": len(self.posts) + 1,
            "image": image_path,
            "caption": caption,
            "hashtags": hashtags,
            "style": style,
            "setting": setting,
            "created": datetime.now().isoformat(),
            "posted_ig": False,
            "posted_tiktok": False,
            "ig_url": None,
            "tiktok_url": None
        }
        self.posts.append(post)
        self.save_bank()
        return post["id"]
    
    def get_unposted(self, platform):
        """Get posts not yet posted to platform"""
        key = f"posted_{platform}"
        return [p for p in self.posts if not p.get(key, False)]

class InstagramPoster:
    """Instagram posting automation"""
    
    def __init__(self, username=None, password=None):
        self.username = username
        self.password = password
        self.session = None
        
    def login(self):
        """Login to Instagram (will use browser automation)"""
        print(f"🔐 Instagram login for: {self.username}")
        # TODO: Implement actual login with Playwright
        return True
    
    def post_image(self, image_path, caption):
        """Post image with caption"""
        print(f"📸 Posting to Instagram: {os.path.basename(image_path)}")
        print(f"📝 Caption: {caption[:50]}...")
        # TODO: Implement actual posting
        return {"success": True, "url": "placeholder_url"}

class TikTokPoster:
    """TikTok posting automation"""
    
    def __init__(self, username=None, password=None):
        self.username = username
        self.password = password
        
    def login(self):
        """Login to TikTok"""
        print(f"🎵 TikTok login for: {self.username}")
        return True
    
    def post_video(self, video_path, caption):
        """Post video with caption"""
        print(f"🎬 Posting to TikTok: {os.path.basename(video_path)}")
        print(f"📝 Caption: {caption[:50]}...")
        return {"success": True, "url": "placeholder_url"}

class MoneyMachine:
    """Main automation system"""
    
    def __init__(self):
        self.bank = ContentBank()
        self.ig = None
        self.tiktok = None
        self.stats = {
            "posts_today": 0,
            "total_earnings": 0,
            "followers_ig": 0,
            "followers_tiktok": 0
        }
    
    def setup_accounts(self, ig_user, ig_pass, tt_user, tt_pass):
        """Setup social accounts"""
        self.ig = InstagramPoster(ig_user, ig_pass)
        self.tiktok = TikTokPoster(tt_user, tt_pass)
        
        # Save credentials securely
        creds = {
            "instagram": {"username": ig_user, "password": ig_pass},
            "tiktok": {"username": tt_user, "password": tt_pass}
        }
        creds_file = f"{WORKSPACE}/auto_uploader/.creds.json"
        with open(creds_file, 'w') as f:
            json.dump(creds, f)
        os.chmod(creds_file, 0o600)
        print("🔐 Credentials saved securely")
    
    def generate_content_batch(self, count=10):
        """Generate batch of content using Martha_gen"""
        print(f"🎨 Generating {count} new posts...")
        
        # Call Martha_gen API to generate content
        styles = [
            "casual summer dress",
            "yoga outfit",
            "sportswear",
            "elegant evening wear",
            "beachwear",
            "gym clothes",
            "street style",
            "traditional modern fusion"
        ]
        settings = [
            "Cairo cafe",
            "Tagammo3 park",
            "Nile view",
            "modern gym",
            "yoga studio",
            "beach in Alexandria",
            "Zamalek streets",
            "home interior"
        ]
        
        generated = []
        for i in range(count):
            style = random.choice(styles)
            setting = random.choice(settings)
            
            # This would call the actual generation API
            print(f"  ✨ Generated: {style} at {setting}")
            generated.append({"style": style, "setting": setting})
        
        return generated
    
    def post_to_instagram(self):
        """Post next available content to Instagram"""
        unposted = self.bank.get_unposted("ig")
        if not unposted:
            print("⚠️ No unposted content for Instagram")
            return False
        
        post = unposted[0]
        result = self.ig.post_image(post["image"], post["caption"] + "\n" + post["hashtags"])
        
        if result["success"]:
            post["posted_ig"] = True
            post["ig_url"] = result["url"]
            self.bank.save_bank()
            self.stats["posts_today"] += 1
            print(f"✅ Posted to Instagram: {result['url']}")
            return True
        return False
    
    def post_to_tiktok(self):
        """Post next available content to TikTok"""
        unposted = self.bank.get_unposted("tiktok")
        if not unposted:
            print("⚠️ No unposted content for TikTok")
            return False
        
        post = unposted[0]
        # Convert image to video for TikTok
        print(f"🎬 Converting to video format for TikTok...")
        result = self.tiktok.post_video(post["image"], post["caption"] + "\n" + post["hashtags"])
        
        if result["success"]:
            post["posted_tiktok"] = True
            post["tiktok_url"] = result["url"]
            self.bank.save_bank()
            self.stats["posts_today"] += 1
            print(f"✅ Posted to TikTok: {result['url']}")
            return True
        return False
    
    def run_daily_schedule(self):
        """Run the daily posting schedule"""
        print("\n" + "="*50)
        print(f"🚀 DAILY SCHEDULE - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print("="*50)
        
        # Morning post (IG)
        print("\n☀️ MORNING POST (Instagram)")
        self.post_to_instagram()
        
        # Afternoon post (TikTok)
        print("\n🌅 AFTERNOON POST (TikTok)")
        self.post_to_tiktok()
        
        # Evening post (IG)
        print("\n🌙 EVENING POST (Instagram)")
        self.post_to_instagram()
        
        print(f"\n📊 STATS: {self.stats['posts_today']} posts today")
        print("="*50)
    
    def check_monetization_eligibility(self):
        """Check if we can apply for monetization"""
        print("\n💰 MONETIZATION CHECK")
        print(f"Instagram followers: {self.stats['followers_ig']}")
        print(f"TikTok followers: {self.stats['followers_tiktok']}")
        
        if self.stats["followers_tiktok"] >= 10000:
            print("✅ ELIGIBLE for TikTok Creator Rewards!")
            print("   Apply at: TikTok app → Creator Tools → Creator Rewards")
        else:
            print(f"🎯 Need {10000 - self.stats['followers_tiktok']} more TikTok followers")

# Main execution
if __name__ == "__main__":
    mm = MoneyMachine()
    
    print("💰 NOUR MONEY MACHINE 💰")
    print("Automated content system for Instagram & TikTok")
    print()
    
    # Show current status
    print(f"📦 Content in bank: {len(mm.bank.posts)}")
    print(f"📸 Unposted (IG): {len(mm.bank.get_unposted('ig'))}")
    print(f"🎵 Unposted (TikTok): {len(mm.bank.get_unposted('tiktok'))}")
    
    # TODO: Load credentials and run
    # mm.setup_accounts("user", "pass", "user", "pass")
    # mm.run_daily_schedule()
