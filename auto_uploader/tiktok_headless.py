#!/usr/bin/env python3
"""
TIKTOK POSTER - HEADLESS VERSION
For server without display
"""

import json
import os
import time
from playwright.sync_api import sync_playwright

WORKSPACE = "/home/ubuntu/clawd"
CREDS_FILE = f"{WORKSPACE}/auto_uploader/.creds.json"
BANK_FILE = f"{WORKSPACE}/auto_uploader/content_bank.json"
LOG_FILE = f"{WORKSPACE}/auto_uploader/tiktok_money.log"

def log(msg):
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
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

def post_tiktok_headless():
    log("🎵 TIKTOK POSTING (HEADLESS)")
    log("="*50)
    
    creds = load_creds()
    posts = load_bank()
    
    unposted = [p for p in posts if p.get('image') and not p.get('posted_tiktok')]
    
    if not unposted:
        log("❌ No content ready for TikTok!")
        return False
    
    post = unposted[0]
    log(f"📹 Post #{post['id']}: {post['style']}")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-gpu',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process'
            ]
        )
        
        context = browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        
        page = context.new_page()
        
        try:
            log("🌐 Opening TikTok...")
            page.goto("https://www.tiktok.com/login", timeout=30000)
            time.sleep(3)
            
            # Check if already logged in
            if "login" not in page.url:
                log("✅ Already logged in!")
            else:
                log("🔐 Logging in with Google...")
                
                # Click use phone/email
                page.click('text=Use phone / email / username', timeout=10000)
                time.sleep(2)
                
                # Try to find Google button
                try:
                    page.click('button:has-text("Google")', timeout=5000)
                except:
                    page.click('div:has-text("Google")', timeout=5000)
                
                time.sleep(5)
                
                # Handle Google login in popup or same window
                pages = context.pages
                if len(pages) > 1:
                    google_page = pages[-1]
                    log("📝 Google popup detected...")
                    
                    # Fill Google credentials
                    google_page.fill('input[type="email"]', creds['tiktok']['google_email'])
                    google_page.click('text=Next')
                    time.sleep(2)
                    google_page.fill('input[type="password"]', creds['tiktok']['google_password'])
                    google_page.click('text=Next')
                    time.sleep(5)
                    
                    # Check for 2FA
                    if google_page.locator('text=2-Step Verification').count() > 0 or \
                       'signinoptions' in google_page.url:
                        log("⚠️  GOOGLE 2FA REQUIRED!")
                        log("   Approve on your phone, then restart")
                        browser.close()
                        return False
                else:
                    # Same window
                    log("📝 Entering credentials...")
                    page.fill('input[type="email"]', creds['tiktok']['google_email'])
                    page.click('text=Next')
                    time.sleep(2)
                    page.fill('input[type="password"]', creds['tiktok']['google_password'])
                    page.click('text=Next')
                    time.sleep(5)
            
            # Check login
            page = context.pages[0]
            if "tiktok.com" in page.url and "login" not in page.url:
                log("✅ Logged in!")
            else:
                log(f"⚠️  URL: {page.url}")
            
            # Go to upload
            log("📤 Uploading...")
            page.goto("https://www.tiktok.com/upload")
            time.sleep(5)
            
            # Upload file
            log("📎 Selecting file...")
            file_input = page.locator('input[type="file"]').first
            file_input.set_input_files(post['image'])
            time.sleep(8)
            
            # Add caption
            log("📝 Adding caption...")
            caption = post['caption'] + " #fyp #cairo #wellness #nour2amar"
            try:
                caption_box = page.locator('[contenteditable="true"]').first
                caption_box.fill(caption)
                time.sleep(2)
            except:
                log("   Could not add caption, posting without...")
            
            # Post
            log("🚀 Posting...")
            page.click('text=Post', timeout=15000)
            time.sleep(20)
            
            # Save
            post['posted_tiktok'] = True
            post['posted_tiktok_time'] = time.strftime('%Y-%m-%d %H:%M:%S')
            save_bank(posts)
            
            log("✅ POSTED TO TIKTOK!")
            
            # Save session
            context.storage_state(path=f'{WORKSPACE}/auto_uploader/tiktok_session.json')
            
            return True
            
        except Exception as e:
            log(f"❌ Error: {e}")
            return False
        finally:
            browser.close()

if __name__ == "__main__":
    post_tiktok_headless()
