#!/bin/bash
# MONEY MACHINE LAUNCHER
# Run this to start making money

cd /home/ubuntu/clawd/auto_uploader

echo "💰 NOUR MONEY MACHINE 💰"
echo "========================"
echo ""

# Check if credentials exist
if [ ! -f "/home/ubuntu/clawd/auto_uploader/.creds.json" ]; then
    echo "❌ CREDENTIALS NOT FOUND"
    echo "Run: python3 setup_accounts.py"
    echo ""
    echo "I need from you:"
    echo "  1. Instagram username & password"
    echo "  2. TikTok username & password"
    exit 1
fi

# Check content bank
python3 -c "
import json
import os
bank_file = '/home/ubuntu/clawd/auto_uploader/content_bank.json'
if os.path.exists(bank_file):
    with open(bank_file) as f:
        posts = json.load(f)
    unposted_ig = len([p for p in posts if not p.get('posted_ig')])
    unposted_tt = len([p for p in posts if not p.get('posted_tiktok')])
    print(f'📦 Content bank: {len(posts)} total')
    print(f'📸 Ready for Instagram: {unposted_ig}')
    print(f'🎵 Ready for TikTok: {unposted_tt}')
else:
    print('⚠️  No content bank yet. Generate content first!')
"

echo ""
echo "Choose action:"
echo "  1) Generate 10 new posts"
echo "  2) Post to Instagram NOW"
echo "  3) Post to TikTok NOW"
echo "  4) Run full daily schedule"
echo "  5) Check monetization status"
echo "  6) View stats"
echo ""

read -p "Enter number (1-6): " choice

case $choice in
    1)
        echo "🎨 Generating content..."
        python3 generate_content.py --count 10
        ;;
    2)
        echo "📸 Posting to Instagram..."
        python3 post_now.py --platform instagram
        ;;
    3)
        echo "🎵 Posting to TikTok..."
        python3 post_now.py --platform tiktok
        ;;
    4)
        echo "🚀 Running full schedule..."
        python3 daily_schedule.py
        ;;
    5)
        echo "💰 Checking monetization..."
        python3 check_monetization.py
        ;;
    6)
        echo "📊 Viewing stats..."
        python3 view_stats.py
        ;;
    *)
        echo "Invalid choice"
        ;;
esac
