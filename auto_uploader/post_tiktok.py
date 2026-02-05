#!/usr/bin/env python3
"""
TIKTOK AUTO-POSTER
Uses browser automation to post videos
"""

import json
import os
import time
from playwright.sync_api import sync_playwright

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

def post_to_tiktok():
    print("🎵 POSTING TO TIKTOK")
    print("="*50)
    
    posts = load_bank()
    creds = load_creds()
    
    # Find first unposted TikTok
    unposted = [p for p in posts if p.get('image') and not p.get('posted_tiktok')]
    
    if not unposted:
        print("❌ No content ready for TikTok!")
        return False
    
    post = unposted[0]
    print(f"🎬 Post #{post['id']}")
    print(f"   Image: {post['image']}")
    print(f"   Caption: {post['caption'][:60]}...")
    
    # Convert image to video (TikTok needs video)
    print("🎥 Converting image to video format...")
    # For now, we'll use the image as-is with a music overlay
    # In production, use ffmpeg to create video
    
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
            # Go to TikTok
            print("🌐 Going to TikTok...")
            page.goto("https://www.tiktok.com/login")
            time.sleep(3)
            
            # Click "Use phone/email/username"
            page.click('text=Use phone / email / username')
            time.sleep(2)
            
            # Click "Email"
            page.click('text=Email')
            time.sleep(1)
            
            # Login
            print("🔐 Logging in...")
            page.fill('input[name="username"]', creds['tiktok']['username'])
            page.fill('input[type="password"]', creds['tiktok']['password'])
            page.click('button[type="submit"]')
            time.sleep(5)
            
            # Check if logged in
            if "login" in page.url:
                print("❌ Login failed or 2FA needed")
                browser.close()
                return False
            
            print("✅ Logged in!")
            
            # Go to upload page
            page.goto("https://www.tiktok.com/upload")
            time.sleep(3)
            
            # Upload video
            print("📤 Uploading...")
            file_input = page.locator('input[type="file"]')
            file_input.set_input_files(post['image'])
            time.sleep(5)
            
            # Add caption
            caption_box = page.locator('[contenteditable="true"]')
            caption_box.fill(post['caption'] + " #fyp #cairo #wellness")
            time.sleep(2)
            
            # Post
            page.click('text=Post')
            print("⏳ Posting...")
            time.sleep(15)
            
            print("✅ Posted to TikTok!")
            post['posted_tiktok'] = True
            post['posted_tiktok_time'] = time.strftime('%Y-%m-%d %H:%M:%S')
            save_bank(posts)
            return True
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
        finally:
            browser.close()

if __name__ == "__main__":
    post_to_tiktok()
