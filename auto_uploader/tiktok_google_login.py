#!/usr/bin/env python3
"""
TIKTOK GOOGLE AUTH LOGIN
For accounts created with Google sign-in
"""

import json
import time
from playwright.sync_api import sync_playwright

WORKSPACE = "/home/ubuntu/clawd"

def tiktok_google_login():
    print("🎵 TIKTOK GOOGLE AUTH LOGIN")
    print("="*50)
    print()
    print("For TikTok accounts created with Google.")
    print()
    
    google_email = input("Your Google email: ")
    google_pass = input("Your Google password: ")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        context = browser.new_context()
        page = context.new_page()
        
        try:
            print()
            print("🌐 Opening TikTok...")
            page.goto("https://www.tiktok.com/login")
            time.sleep(3)
            
            # Click "Use phone/email/username"
            page.click('text=Use phone / email / username')
            time.sleep(2)
            
            # Look for Google button
            print("🔍 Looking for Google login button...")
            
            # Try different selectors for Google button
            google_selectors = [
                'button:has-text("Google")',
                'div:has-text("Google")',
                'svg[aria-label="google"]',
                'a[href*="google"]',
            ]
            
            for selector in google_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        print(f"   Found Google button: {selector}")
                        page.click(selector)
                        break
                except:
                    continue
            
            time.sleep(3)
            
            # Handle Google popup
            print("📝 Entering Google credentials...")
            
            # Switch to Google popup if opened
            pages = context.pages
            if len(pages) > 1:
                google_page = pages[-1]
                google_page.fill('input[type="email"]', google_email)
                google_page.click('text=Next')
                time.sleep(2)
                google_page.fill('input[type="password"]', google_pass)
                google_page.click('text=Next')
                time.sleep(5)
            else:
                # Login on same page
                page.fill('input[type="email"]', google_email)
                page.click('text=Next')
                time.sleep(2)
                page.fill('input[type="password"]', google_pass)
                page.click('text=Next')
                time.sleep(5)
            
            print()
            print("⚠️  ACTION REQUIRED:")
            print("   Complete any 2FA/captcha in browser")
            print("   Go to TikTok home page")
            print("   Press ENTER when done")
            input()
            
            # Save session
            cookies = context.cookies()
            with open(f"{WORKSPACE}/auto_uploader/tiktok_cookies.json", 'w') as f:
                json.dump(cookies, f)
            
            print()
            print("✅ TIKTOK SESSION SAVED!")
            
        except Exception as e:
            print(f"❌ Error: {e}")
        finally:
            browser.close()

if __name__ == "__main__":
    tiktok_google_login()
