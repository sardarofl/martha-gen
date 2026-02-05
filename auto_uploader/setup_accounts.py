#!/usr/bin/env python3
"""
SETUP ACCOUNTS
Run this first to configure the money machine
"""

import json
import os
import getpass

WORKSPACE = "/home/ubuntu/clawd"

def main():
    print("💰 NOUR MONEY MACHINE - SETUP")
    print("="*50)
    print()
    print("I need your social media credentials to auto-post.")
    print("They'll be saved securely (only you can read them).")
    print()
    
    # Instagram
    print("📸 INSTAGRAM ACCOUNT")
    ig_user = input("Username: ").strip()
    ig_pass = getpass.getpass("Password: ")
    print()
    
    # TikTok
    print("🎵 TIKTOK ACCOUNT")
    tt_user = input("Username: ").strip()
    tt_pass = getpass.getpass("Password: ")
    print()
    
    # Save securely
    creds = {
        "instagram": {
            "username": ig_user,
            "password": ig_pass
        },
        "tiktok": {
            "username": tt_user,
            "password": tt_pass
        },
        "setup_date": "2026-02-04",
        "version": "1.0"
    }
    
    creds_file = f"{WORKSPACE}/auto_uploader/.creds.json"
    with open(creds_file, 'w') as f:
        json.dump(creds, f, indent=2)
    
    # Secure the file
    os.chmod(creds_file, 0o600)
    
    print("✅ Credentials saved securely!")
    print(f"   File: {creds_file}")
    print(f"   Permissions: Only owner can read")
    print()
    print("🚀 NEXT STEPS:")
    print("   1. Run: bash start_money.sh")
    print("   2. Generate content")
    print("   3. Start posting!")
    print()
    print("💰 Let's make that $100!")

if __name__ == "__main__":
    main()
