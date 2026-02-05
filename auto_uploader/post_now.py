#!/usr/bin/env python3
"""
POST TO INSTAGRAM - USING SAVED SESSION
"""

import json
import os
import time
from playwright.sync_api import sync_playwright

WORKSPACE = "/home/ubuntu/clawd"
BANK_FILE = f"{WORKSPACE}/auto_uploader/content_bank.json"
SESSION_FILE = f"{WORKSPACE}/auto_uploader/ig_session.json"

def load_bank():
    with open(BANK_FILE, 'r') as f:
        return json.load(f)

def save_bank(posts):
    with open(BANK_FILE, 'w') as f:
        json.dump(posts, f, indent=2)

def post_now():
    print("📸 POSTING TO INSTAGRAM")
    print("="*50)
    
    posts = load_bank()
    unposted = [p for p in posts if p.get('image') and not p.get('posted_ig')]
    
    if not unposted:
        print("❌ No content ready!")
        return False
    
    post = unposted[0]
    print(f"📷 Post #{post['id']}")
    print(f"   Style: {post['style']}")
    print(f"   Setting: {post['setting']}")
    print()
    
    # Check image exists
    if not os.path.exists(post['image']):
        print(f"❌ Image not found: {post['image']}")
        return False
    
    with sync_playwright() as p:
        # Load saved session
        context = p.chromium.launch_persistent_context(
            user_data_dir='/home/ubuntu/clawd/auto_uploader/ig_browser_data',
            args=['--no-sandbox', '--disable-setuid-sandbox'],
            headless=False  # Set to True after testing
        )
        
        # Try to load storage state if exists
        if os.path.exists(SESSION_FILE):
            print("🔐 Loading saved session...")
        
        page = context.new_page()
        
        try:
            # Go to Instagram
            print("🌐 Opening Instagram...")
            page.goto("https://www.instagram.com")
            time.sleep(5)
            
            # Check if logged in
            if "login" in page.url:
                print("⚠️  Not logged in. Session may have expired.")
                print("   Run: python3 save_ig_session.py")
                context.close()
                return False
            
            print("✅ Logged in!")
            
            # Handle popups
            for _ in range(2):
                try:
                    not_now = page.locator('text=Not Now').first
                    if not_now.is_visible(timeout=3000):
                        not_now.click()
                        time.sleep(1)
                except:
                    pass
            
            # Click Create
            print("📤 Creating post...")
            try:
                page.click('svg[aria-label="New post"]', timeout=5000)
            except:
                try:
                    page.click('a[href="#"]:has-text("Create")', timeout=5000)
                except:
                    # Direct URL approach
                    page.goto("https://www.instagram.com/create/select/")
            time.sleep(3)
            
            # Upload file
            print("📎 Uploading image...")
            file_input = page.locator('input[type="file"]').first
            file_input.set_input_files(post['image'])
            time.sleep(5)
            
            # Click Next twice
            for _ in range(2):
                page.click('text=Next', timeout=10000)
                time.sleep(3)
            
            # Add caption
            print("📝 Adding caption...")
            caption = post['caption'] + "\n\n" + post.get('hashtags', '')
            page.fill('textarea[aria-label="Write a caption..."]', caption)
            time.sleep(2)
            
            # Share
            print("🚀 Sharing...")
            page.click('text=Share')
            print("⏳ Waiting for upload...")
            time.sleep(20)
            
            # Check success
            content = page.content()
            if "Your post has been shared" in content or page.url == "https://www.instagram.com/":
                post['posted_ig'] = True
                post['posted_ig_time'] = time.strftime('%Y-%m-%d %H:%M:%S')
                save_bank(posts)
                print()
                print("✅✅✅ POSTED SUCCESSFULLY! ✅✅✅")
                print(f"   Post #{post['id']} is LIVE!")
                print(f"   Account: nour.wellness.cairo")
                return True
            else:
                print(f"⚠️  Status: {page.url}")
                return False
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
        finally:
            context.close()

if __name__ == "__main__":
    result = post_now()
    exit(0 if result else 1)
