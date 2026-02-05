#!/usr/bin/env python3
"""
INSTAGRAM AUTO-POSTER
Uses Playwright for reliable browser automation
"""

import os
import time
import json
from playwright.sync_api import sync_playwright
from pathlib import Path

class InstagramAutoPoster:
    def __init__(self, username, password, headless=True):
        self.username = username
        self.password = password
        self.headless = headless
        self.browser = None
        self.context = None
        self.page = None
        self.cookies_file = f"/home/ubuntu/clawd/auto_uploader/ig_cookies_{username}.json"
        
    def start(self):
        """Start browser"""
        playwright = sync_playwright().start()
        self.browser = playwright.chromium.launch(
            headless=self.headless,
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        self.context = self.browser.new_context(
            viewport={'width': 1280, 'height': 800}
        )
        self.page = self.context.new_page()
        
        # Try to load cookies
        if os.path.exists(self.cookies_file):
            with open(self.cookies_file, 'r') as f:
                cookies = json.load(f)
                self.context.add_cookies(cookies)
            print("🍪 Loaded saved session")
        
    def login(self):
        """Login to Instagram"""
        print(f"🔐 Logging in as {self.username}...")
        
        # Check if already logged in
        self.page.goto("https://www.instagram.com/")
        time.sleep(3)
        
        if "instagram.com/" in self.page.url and "login" not in self.page.url:
            print("✅ Already logged in!")
            return True
        
        # Go to login page
        self.page.goto("https://www.instagram.com/accounts/login/")
        time.sleep(2)
        
        # Accept cookies if prompted
        try:
            accept_btn = self.page.locator('button:has-text("Allow all cookies")')
            if accept_btn.is_visible():
                accept_btn.click()
                time.sleep(1)
        except:
            pass
        
        # Fill login form
        self.page.fill('input[name="username"]', self.username)
        self.page.fill('input[name="password"]', self.password)
        
        # Click login
        self.page.click('button[type="submit"]')
        time.sleep(5)
        
        # Check for 2FA
        if "two_factor" in self.page.url or "accounts/login/two_factor" in self.page.url:
            print("⚠️ 2FA required! Check your phone/email.")
            input("Press Enter after entering 2FA code...")
        
        # Handle "Save Login Info" popup
        try:
            not_now = self.page.locator('text=Not Now')
            if not_now.is_visible():
                not_now.click()
                time.sleep(1)
        except:
            pass
        
        # Handle notifications popup
        try:
            not_now = self.page.locator('text=Not Now').last
            if not_now.is_visible():
                not_now.click()
                time.sleep(1)
        except:
            pass
        
        # Save cookies
        cookies = self.context.cookies()
        with open(self.cookies_file, 'w') as f:
            json.dump(cookies, f)
        
        print("✅ Login successful!")
        return True
    
    def post_image(self, image_path, caption):
        """Post an image with caption"""
        print(f"📸 Uploading: {os.path.basename(image_path)}")
        
        # Click "Create" button
        self.page.goto("https://www.instagram.com/")
        time.sleep(2)
        
        # Click New Post button (may vary, trying multiple selectors)
        try:
            create_btn = self.page.locator('svg[aria-label="New post"]').first
            create_btn.click()
        except:
            try:
                create_btn = self.page.locator('a[href="#"]').filter(has_text="Create")
                create_btn.click()
            except:
                # Direct URL approach
                self.page.goto("https://www.instagram.com/create/select/")
        
        time.sleep(2)
        
        # Upload file
        file_input = self.page.locator('input[type="file"]')
        file_input.set_input_files(image_path)
        time.sleep(3)
        
        # Click Next (if editing screen appears)
        try:
            next_btn = self.page.locator('text=Next').first
            if next_btn.is_visible():
                next_btn.click()
                time.sleep(2)
        except:
            pass
        
        # Click Next again
        try:
            next_btn = self.page.locator('text=Next').first
            if next_btn.is_visible():
                next_btn.click()
                time.sleep(2)
        except:
            pass
        
        # Add caption
        caption_box = self.page.locator('textarea[aria-label="Write a caption..."], div[contenteditable="true"]')
        caption_box.fill(caption)
        time.sleep(1)
        
        # Share post
        share_btn = self.page.locator('text=Share')
        share_btn.click()
        
        # Wait for upload
        print("⏳ Uploading...")
        time.sleep(10)
        
        # Check success
        if "Your post has been shared" in self.page.content() or self.page.url == "https://www.instagram.com/":
            print("✅ Posted successfully!")
            return True
        
        print("⚠️ Post status unclear, check manually")
        return False
    
    def close(self):
        """Close browser"""
        if self.browser:
            self.browser.close()

if __name__ == "__main__":
    # Test
    poster = InstagramAutoPoster("test", "test", headless=False)
    poster.start()
    poster.login()
    poster.close()
