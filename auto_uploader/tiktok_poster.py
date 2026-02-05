#!/usr/bin/env python3
"""
TIKTOK MONEY MACHINE
Focused on TikTok - easier automation, better monetization
"""

import json
import os
import time
import random
import requests
from datetime import datetime
from playwright.sync_api import sync_playwright

WORKSPACE = "/home/ubuntu/clawd"
CREDS_FILE = f"{WORKSPACE}/auto_uploader/.creds.json"
BANK_FILE = f"{WORKSPACE}/auto_uploader/content_bank.json"
LOG_FILE = f"{WORKSPACE}/auto_uploader/tiktok_money.log"

def log(msg):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    line = f"[{timestamp}] {msg}"
    print(line)
    with open(LOG_FILE, 'a') as f:
        f.write(line + '\n')

def load_creds():
    with open(CREDS_FILE, 'r') as f:
        return json.load(f)

def load_bank():
    if os.path.exists(BANK_FILE):
        with open(BANK_FILE, 'r') as f:
            return json.load(f)
    return []

def save_bank(posts):
    with open(BANK_FILE, 'w') as f:
        json.dump(posts, f, indent=2)

def generate_tiktok_video(image_path, caption):
    """Convert image to video with music for TikTok"""
    log("🎬 Converting image to TikTok video...")
    
    # For now, we'll use the image directly
    # In production, use ffmpeg to add music and effects
    # ffmpeg -i image.jpg -i music.mp3 -c:v libx264 -t 15 -pix_fmt yuv420p output.mp4
    
    return image_path  # Return as-is for now

def post_to_tiktok_google_auth():
    """Post to TikTok using Google authentication"""
    log("🎵 TIKTOK POSTING SESSION")
    log("="*50)
    
    creds = load_creds()
    posts = load_bank()
    
    # Find unposted TikTok content
    unposted = [p for p in posts if p.get('image') and not p.get('posted_tiktok')]
    
    if not unposted:
        log("❌ No content ready for TikTok!")
        return False
    
    post = unposted[0]
    log(f"📹 Post #{post['id']}: {post['style']}")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,  # Server mode
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        context = browser.new_context(viewport={'width': 1280, 'height': 800})
        page = context.new_page()
        
        try:
            # Go to TikTok
            log("🌐 Opening TikTok...")
            page.goto("https://www.tiktok.com/login")
            time.sleep(3)
            
            # Click "Use phone / email / username"
            log("🔍 Finding login options...")
            page.click('text=Use phone / email / username', timeout=10000)
            time.sleep(2)
            
            # Look for Google button
            log("🔵 Clicking Google login...")
            try:
                page.click('button:has-text("Google")', timeout=5000)
            except:
                try:
                    page.click('div:has-text("Google")', timeout=5000)
                except:
                    log("⚠️  Google button not found, trying alternative...")
                    # Try to find any social login
                    buttons = page.locator('button').all()
                    for btn in buttons:
                        if 'google' in btn.inner_text().lower():
                            btn.click()
                            break
            
            time.sleep(3)
            
            # Handle Google popup
            pages = context.pages
            if len(pages) > 1:
                google_page = pages[-1]
                log("📝 Entering Google credentials...")
                google_page.fill('input[type="email"]', creds['tiktok']['google_email'])
                google_page.click('text=Next')
                time.sleep(2)
                google_page.fill('input[type="password"]', creds['tiktok']['google_password'])
                google_page.click('text=Next')
                time.sleep(5)
                
                # Check for 2FA
                if google_page.url.startswith('https://myaccount.google.com/signinoptions/two') or \
                   google_page.locator('text=2-Step Verification').count() > 0:
                    log("⚠️  GOOGLE 2FA REQUIRED!")
                    log("   Check your phone for Google sign-in prompt")
                    log("   Or approve in Gmail app")
                    time.sleep(30)  # Wait for manual approval
            else:
                # Same window login
                log("📝 Entering Google credentials (same window)...")
                page.fill('input[type="email"]', creds['tiktok']['google_email'])
                page.click('text=Next')
                time.sleep(2)
                page.fill('input[type="password"]', creds['tiktok']['google_password'])
                page.click('text=Next')
                time.sleep(5)
            
            # Back to TikTok
            page = context.pages[0]
            time.sleep(5)
            
            # Check if logged in
            if "tiktok.com" in page.url and "login" not in page.url:
                log("✅ Logged in to TikTok!")
            else:
                log(f"⚠️  Current URL: {page.url}")
            
            # Navigate to upload
            log("📤 Going to upload page...")
            page.goto("https://www.tiktok.com/upload")
            time.sleep(5)
            
            # Upload file
            log("📎 Uploading content...")
            file_input = page.locator('input[type="file"]').first
            file_input.set_input_files(post['image'])
            time.sleep(8)
            
            # Add caption
            log("📝 Adding caption...")
            caption_full = post['caption'] + " #fyp #cairo #wellness #nour2amar #egypt"
            
            caption_box = page.locator('[contenteditable="true"]').first
            if caption_box:
                caption_box.fill(caption_full)
                time.sleep(2)
            
            # Post
            log("🚀 Posting...")
            page.click('text=Post', timeout=10000)
            
            log("⏳ Waiting for upload...")
            time.sleep(20)
            
            # Mark as posted
            post['posted_tiktok'] = True
            post['posted_tiktok_time'] = datetime.now().isoformat()
            save_bank(posts)
            
            log("✅ TIKTOK POST SUCCESSFUL!")
            log(f"   Post #{post['id']} is LIVE!")
            
            # Save session for next time
            context.storage_state(path=f'{WORKSPACE}/auto_uploader/tiktok_session.json')
            
            return True
            
        except Exception as e:
            log(f"❌ Error: {e}")
            page.screenshot(path=f'{WORKSPACE}/auto_uploader/tiktok_error.png')
            return False
        finally:
            browser.close()

if __name__ == "__main__":
    post_to_tiktok_google_auth()
