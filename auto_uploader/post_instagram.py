#!/usr/bin/env python3
"""
POST TO INSTAGRAM NOW
Uses Playwright to actually post content
"""

import json
import os
import sys
from playwright.sync_api import sync_playwright
import time

WORKSPACE = "/home/ubuntu/clawd"
BANK_FILE = f"{WORKSPACE}/auto_uploader/content_bank.json"
CREDS_FILE = f"{WORKSPACE}/auto_uploader/.creds.json"

def load_bank():
    if os.path.exists(BANK_FILE):
        with open(BANK_FILE, 'r') as f:
            return json.load(f)
    return []

def save_bank(posts):
    with open(BANK_FILE, 'w') as f:
        json.dump(posts, f, indent=2)

def load_creds():
    with open(CREDS_FILE, 'r') as f:
        return json.load(f)

def post_to_instagram():
    print("📸 POSTING TO INSTAGRAM")
    print("="*50)
    
    # Load data
    posts = load_bank()
    creds = load_creds()
    
    # Find first unposted image
    unposted = [p for p in posts if p.get('image') and not p.get('posted_ig')]
    
    if not unposted:
        print("❌ No images ready to post!")
        print("   Run: python3 generate_images.py")
        return False
    
    post = unposted[0]
    print(f"📷 Post #{post['id']}")
    print(f"   Image: {post['image']}")
    print(f"   Caption: {post['caption'][:60]}...")
    print()
    
    # Check if image exists
    if not os.path.exists(post['image']):
        print(f"❌ Image file not found: {post['image']}")
        return False
    
    # Launch browser
    print("🚀 Launching browser...")
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        context = browser.new_context(viewport={'width': 1280, 'height': 800})
        page = context.new_page()
        
        try:
            # Login
            print("🔐 Logging in...")
            page.goto("https://www.instagram.com/accounts/login/")
            time.sleep(3)
            
            # Accept cookies
            try:
                page.click('button:has-text("Allow all cookies")', timeout=5000)
            except:
                pass
            
            # Fill login
            page.fill('input[name="username"]', creds['instagram']['username'])
            page.fill('input[name="password"]', creds['instagram']['password'])
            page.click('button[type="submit"]')
            time.sleep(5)
            
            # Check login success
            if "login" in page.url:
                print("❌ Login failed! Check credentials.")
                browser.close()
                return False
            
            print("✅ Logged in!")
            
            # Handle popups
            try:
                page.click('text=Not Now', timeout=3000)
            except:
                pass
            
            # Click Create
            print("📤 Uploading post...")
            page.goto("https://www.instagram.com/create/select/")
            time.sleep(3)
            
            # Upload file
            file_input = page.locator('input[type="file"]')
            file_input.set_input_files(post['image'])
            time.sleep(4)
            
            # Click through
            page.click('text=Next', timeout=10000)
            time.sleep(2)
            page.click('text=Next', timeout=10000)
            time.sleep(2)
            
            # Add caption
            caption_full = post['caption'] + "\n\n" + post.get('hashtags', '')
            page.fill('textarea[aria-label="Write a caption..."]', caption_full)
            time.sleep(1)
            
            # Share
            page.click('text=Share')
            print("⏳ Posting...")
            time.sleep(15)
            
            # Check success
            page_content = page.content()
            if "Your post has been shared" in page_content or page.url == "https://www.instagram.com/":
                post['posted_ig'] = True
                post['posted_ig_time'] = time.strftime('%Y-%m-%d %H:%M:%S')
                save_bank(posts)
                print("✅ POSTED SUCCESSFULLY!")
                print(f"   Post #{post['id']} is live on Instagram!")
                return True
            else:
                print("⚠️ Post status unclear")
                print(f"   Current URL: {page.url}")
                return False
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
        finally:
            browser.close()

if __name__ == "__main__":
    success = post_to_instagram()
    sys.exit(0 if success else 1)
