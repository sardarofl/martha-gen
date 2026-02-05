#!/usr/bin/env python3
"""
MANUAL LOGIN HELPER
Run this once to save session, then automation works
"""

import json
import time
from playwright.sync_api import sync_playwright

WORKSPACE = "/home/ubuntu/clawd"
CREDS_FILE = f"{WORKSPACE}/auto_uploader/.creds.json"

def load_creds():
    with open(CREDS_FILE, 'r') as f:
        return json.load(f)

def manual_login():
    print("📸 INSTAGRAM MANUAL LOGIN")
    print("="*50)
    print()
    print("This will open a browser for you to login manually.")
    print("Once logged in, I'll save the session for automation.")
    print()
    
    creds = load_creds()
    
    with sync_playwright() as p:
        # Launch VISIBLE browser for manual login
        browser = p.chromium.launch(
            headless=False,  # VISIBLE so you can interact
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        context = browser.new_context(viewport={'width': 1280, 'height': 800})
        page = context.new_page()
        
        try:
            print("🌐 Opening Instagram...")
            page.goto("https://www.instagram.com/accounts/login/")
            print()
            print("👤 Username:", creds['instagram']['username'])
            print("🔒 Password:", creds['instagram']['password'])
            print()
            print("⚠️  ACTION REQUIRED:")
            print("   1. Login manually in the browser")
            print("   2. Handle any 2FA/captcha")
            print("   3. Go to Instagram home page")
            print("   4. Press ENTER here when done")
            print()
            
            input("   Press ENTER after you're logged in...")
            
            # Verify logged in
            if "instagram.com" in page.url and "login" not in page.url:
                # Save cookies/session
                cookies = context.cookies()
                storage = context.storage_state()
                
                with open(f"{WORKSPACE}/auto_uploader/ig_cookies.json", 'w') as f:
                    json.dump(cookies, f)
                
                with open(f"{WORKSPACE}/auto_uploader/ig_storage.json", 'w') as f:
                    json.dump(storage, f)
                
                print()
                print("✅ SESSION SAVED!")
                print("   Automation will use this session.")
                print("   You can close the browser now.")
                return True
            else:
                print("❌ Not logged in properly. Try again.")
                return False
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
        finally:
            print()
            print("Press ENTER to close browser...")
            input()
            browser.close()

if __name__ == "__main__":
    manual_login()
