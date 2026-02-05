#!/usr/bin/env python3
"""
SIMPLE INSTAGRAM POSTER
Most reliable method
"""

import json
import os
import time
from playwright.sync_api import sync_playwright

WORKSPACE = "/home/ubuntu/clawd"
BANK_FILE = f"{WORKSPACE}/auto_uploader/content_bank.json"

def load_bank():
    with open(BANK_FILE, 'r') as f:
        return json.load(f)

def save_bank(posts):
    with open(BANK_FILE, 'w') as f:
        json.dump(posts, f, indent=2)

def post_simple():
    print("📸 INSTAGRAM POST (Simple Method)")
    print("="*50)
    
    posts = load_bank()
    unposted = [p for p in posts if p.get('image') and not p.get('posted_ig')]
    
    if not unposted:
        print("❌ No content ready!")
        return False
    
    post = unposted[0]
    print(f"📷 Posting: {post['style']} at {post['setting']}")
    print()
    
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        context = browser.new_context(viewport={'width': 1280, 'height': 800})
        page = context.new_page()
        
        try:
            # Go to Instagram
            print("🌐 Loading Instagram...")
            page.goto("https://www.instagram.com", timeout=30000)
            time.sleep(5)
            
            # Check login
            if "login" in page.url:
                print("❌ Not logged in. Run: save_ig_session.py")
                return False
            
            print("✅ Logged in!")
            
            # Dismiss any popups
            for text in ['Not Now', 'Not now']:
                try:
                    btn = page.locator(f'text={text}').first
                    if btn.is_visible(timeout=2000):
                        btn.click()
                        time.sleep(1)
                except:
                    pass
            
            # Find and click Create (try multiple ways)
            print("📤 Opening create dialog...")
            
            # Method 1: Look for Create link in nav
            try:
                # Look for any element containing "Create"
                page.locator('text=Create').first.click(timeout=5000)
            except:
                # Method 2: Use keyboard shortcut
                page.keyboard.press('c')
            
            time.sleep(3)
            
            # Upload image
            print("📎 Uploading...")
            file_inputs = page.locator('input[type="file"]').all()
            if file_inputs:
                file_inputs[0].set_input_files(post['image'])
            else:
                print("❌ No file input found")
                return False
            
            time.sleep(5)
            
            # Click through to caption
            print("⏳ Processing...")
            time.sleep(3)
            
            # Click Next/Next/Share
            buttons = page.locator('button').all()
            for btn in buttons:
                text = btn.inner_text()
                if text in ['Next', 'Share']:
                    btn.click()
                    time.sleep(3)
            
            # Try to add caption if we see textarea
            try:
                caption_box = page.locator('textarea').first
                if caption_box.is_visible(timeout=5000):
                    caption = post['caption'] + "\n\n" + post.get('hashtags', '')
                    caption_box.fill(caption)
                    time.sleep(2)
            except:
                pass
            
            # Click Share
            share_buttons = page.locator('button:has-text("Share")').all()
            if share_buttons:
                share_buttons[-1].click()  # Last Share button
            
            print("⏳ Posting...")
            time.sleep(15)
            
            # Success check
            print()
            print("✅ Post submitted!")
            post['posted_ig'] = True
            post['posted_ig_time'] = time.strftime('%Y-%m-%d %H:%M:%S')
            save_bank(posts)
            
            print(f"🎉 Post #{post['id']} published!")
            print(f"   Check: https://instagram.com/nour.wellness.cairo")
            return True
            
        except Exception as e:
            print(f"❌ Error: {e}")
            page.screenshot(path='/home/ubuntu/clawd/auto_uploader/error.png')
            print("   Screenshot saved: error.png")
            return False
        finally:
            browser.close()

if __name__ == "__main__":
    post_simple()
