#!/usr/bin/env python3
"""
INSTAGRAM SESSION SAVER
Saves login session for automation
"""

import json
from playwright.sync_api import sync_playwright
import time

creds = json.load(open('/home/ubuntu/clawd/auto_uploader/.creds.json'))

print("📸 SAVING INSTAGRAM SESSION")
print("="*50)
print()
print(f"Account: {creds['instagram']['username']}")
print()
print("Opening browser... Please wait...")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, args=['--no-sandbox'])
    context = browser.new_context()
    page = context.new_page()
    
    # Go to Instagram
    page.goto("https://www.instagram.com")
    time.sleep(3)
    
    # Check if already logged in
    if "login" not in page.url:
        print("✅ Already logged in!")
    else:
        print()
        print("⚠️  Please login manually:")
        print(f"   Username: {creds['instagram']['username']}")
        print(f"   Password: {creds['instagram']['password']}")
        print()
        print("1. Enter credentials in the browser")
        print("2. Handle any 2FA")
        print("3. Go to Instagram home feed")
        print("4. Press ENTER here")
        input()
    
    # Save session
    storage = context.storage_state()
    with open('/home/ubuntu/clawd/auto_uploader/ig_session.json', 'w') as f:
        json.dump(storage, f)
    
    print()
    print("✅ SESSION SAVED!")
    print("   Instagram automation is now ready!")
    print()
    print("You can close the browser.")
    time.sleep(2)
    browser.close()
