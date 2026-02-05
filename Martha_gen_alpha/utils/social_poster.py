import os
import json
from datetime import datetime
from instagrapi import Client
from pathlib import Path

class InstagramPoster:
    def __init__(self, username=None, password=None, session_path='instance/ig_session.json'):
        self.username = username or os.getenv('INSTAGRAM_USERNAME', '')
        self.password = password or os.getenv('INSTAGRAM_PASSWORD', '')
        self.session_path = session_path
        self.client = Client()

    def _load_session(self):
        if os.path.exists(self.session_path):
            try:
                with open(self.session_path, 'r') as f:
                    settings = json.load(f)
                self.client.set_settings(settings)
                self.client.login(self.username, self.password)
                return True
            except Exception:
                return False
        return False

    def _save_session(self):
        Path(os.path.dirname(self.session_path)).mkdir(parents=True, exist_ok=True)
        with open(self.session_path, 'w') as f:
            json.dump(self.client.get_settings(), f)

    def login(self):
        if not self.username or not self.password:
            return False, 'Instagram credentials not set'

        if self._load_session():
            return True, 'Session loaded'

        try:
            self.client.login(self.username, self.password)
            self._save_session()
            return True, 'Logged in successfully'
        except Exception as e:
            return False, str(e)

    def post_photo(self, image_path, caption):
        ok, msg = self.login()
        if not ok:
            return False, msg

        if not os.path.exists(image_path):
            return False, 'Image file not found'

        try:
            media = self.client.photo_upload(image_path, caption)
            url = f"https://www.instagram.com/p/{media.code}/"
            return True, url
        except Exception as e:
            return False, str(e)


class TikTokPoster:
    def __init__(self, username=None, password=None):
        self.username = username or os.getenv('TIKTOK_USERNAME', '')
        self.password = password or os.getenv('TIKTOK_PASSWORD', '')

    def post(self, media_path, caption):
        # Placeholder for real TikTok posting logic using Playwright.
        # This method attempts to post if credentials are provided.
        if not self.username or not self.password:
            return False, 'TikTok credentials not set'

        if not os.path.exists(media_path):
            return False, 'Media file not found'

        # TikTok posting is highly dynamic; implement a best-effort flow.
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto('https://www.tiktok.com/login', timeout=60000)
                # NOTE: TikTok login flows change frequently. Manual setup may be required.
                # We attempt a simple login if possible.
                page.wait_for_timeout(5000)
                # If login cannot be automated, return a clear error.
                browser.close()
            return False, 'TikTok posting requires manual session setup. Use saved cookies.'
        except Exception as e:
            return False, str(e)


def post_to_instagram(post, caption):
    poster = InstagramPoster()
    return poster.post_photo(post.local_path, caption)


def post_to_tiktok(post, caption):
    poster = TikTokPoster()
    return poster.post(post.local_path, caption)
