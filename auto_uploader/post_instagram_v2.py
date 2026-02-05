#!/usr/bin/env python3
"""
IMPROVED INSTAGRAM POSTER
Better error handling and selectors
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

def post_to_instagram_v2():
    print("📸 POSTING TO INSTAGRAM (v2)")
    print("="*50)
    
    posts = load_bank()
    creds = load_creds()
    
    unposted = [p for p in posts if p.get('image') and not p.get('posted_ig')]
    
    if not unposted:
        print("❌ No images ready!")
        print("   Generate images first: python3 generate_images.py")
        return False
    
    post = unposted[0]
    print(f"📷 Post #{post['id']}: {post['style']} at {post['setting']}")
    print(f"   File: {os.path.basename(post['image'])}")
    print()
    
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,  # Set to True after testing
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        context = browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()
        
        try:
            # Go directly to login
            print("🌐 Loading Instagram...")
            page.goto("https://www.instagram.com/accounts/login/")
            time.sleep(5)
            
            # Take screenshot for debugging
            page.screenshot(path='/home/ubuntu/clawd/auto_uploader/debug_login.png')
            print("📸 Screenshot saved: debug_login.png")
            
            # Find username input (multiple possible selectors)
            username_selectors = [
                'input[name="username"]',
                'input[aria-label="Phone number, username, or email"]',
                'input[type="text"]',
            ]
            
            username_found = False
            for selector in username_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        print(f"   Found username field: {selector}")
                        page.fill(selector, creds['instagram']['username'])
                        username_found = True
                        break
                except:
                    continue
            
            if not username_found:
                print("❌ Could not find username field")
                print("   Check debug_login.png")
                browser.close()
                return False
            
            # Find password input
            page.fill('input[type="password"]', creds['instagram']['password'])
            time.sleep(1)
            
            # Click login
            print("🔐 Logging in...")
            page.click('button[type="submit"]')
            time.sleep(8)
            
            # Check for 2FA
            if "two_factor" in page.url or page.locator('input[name="verificationCode"]').count() > 0:
                print("⚠️  2FA REQUIRED!")
                print("   Check your phone/email for code")
                print("   Enter code and press Enter in terminal...")
                input("   Press Enter after entering 2FA code...")
                time.sleep(5)
            
            # Check if logged in
            if "instagram.com" in page.url and "login" not in page.url:
                print("✅ Logged in successfully!")
            else:
                print(f"⚠️  Current URL: {page.url}")
                page.screenshot(path='/home/ubuntu/clawd/auto_uploader/debug_after_login.png')
            
            # Handle popups
            for _ in range(3):
                try:
                    not_now = page.locator('text=Not Now').first
                    if not_now.is_visible(timeout=2000):
                        not_now.click()
                        time.sleep(1)
                except:
                    break
            
            # Navigate to create
            print("📤 Creating post...")
            page.goto("https://www.instagram.com/create/select/")
            time.sleep(4)
            
            # Upload
            print("📎 Uploading image...")
            file_input = page.locator('input[type="file"]').first
            file_input.set_input_files(post['image'])
            time.sleep(5)
            
            # Next buttons
            for btn_text in ['Next', 'Next']:
                try:
                    btn = page.locator(f'text={btn_text}').first
                    if btn.is_visible(timeout=5000):
                        btn.click()
                        time.sleep(3)
                except:
                    pass
            
            # Caption
            caption_full = post['caption'] + "\n\n" + post.get('hashtags', '')
            print("📝 Adding caption...")
            
            caption_selectors = [
                'textarea[aria-label="Write a caption..."]',
                'textarea[placeholder="Write a caption..."]',
                'div[contenteditable="true"]',
            ]
            
            for selector in caption_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.fill(selector, caption_full)
                        print("   Caption added!")
                        break
                except:
                    continue
            
            time.sleep(2)
            
            # Share
            print("🚀 Sharing post...")
            share_btn = page.locator('text=Share').first
            share_btn.click()
            
            print("⏳ Waiting for upload...")
            time.sleep(20)
            
            # Check result
            page_content = page.content()
            current_url = page.url
            
            if "Your post has been shared" in page_content or current_url == "https://www.instagram.com/":
                post['posted_ig'] = True
                post['posted_ig_time'] = time.strftime('%Y-%m-%d %H:%M:%S')
                save_bank(posts)
                print()
                print("✅✅✅ POSTED SUCCESSFULLY! ✅✅✅")
                print(f"   Post #{post['id']} is LIVE on Instagram!")
                print(f"   Account: nour.wellness.cairo")
                return True
            else:
                print(f"⚠️  Status unclear. URL: {current_url}")
                page.screenshot(path='/home/ubuntu/clawd/auto_uploader/debug_final.png')
                return False
                
        except Exception as e:
            print(f"❌ Error: {e}")
            try:
                page.screenshot(path='/home/ubuntu/clawd/auto_uploader/debug_error.png')
            except:
                pass
            return False
        finally:
            browser.close()

if __name__ == "__main__":
    result = post_to_instagram_v2()
    exit(0 if result else 1)
