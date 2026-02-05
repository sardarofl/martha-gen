#!/bin/bash
# TIKTOK DAILY MONEY MACHINE
# Runs 2x daily to post to TikTok

cd /home/ubuntu/clawd/auto_uploader

echo "=========================================="
echo "🎵 TIKTOK MONEY MACHINE - $(date)"
echo "=========================================="
echo ""

# Check content
python3 -c "
import json
import os
if os.path.exists('content_bank.json'):
    with open('content_bank.json') as f:
        posts = json.load(f)
    unposted_tt = len([p for p in posts if p.get('image') and not p.get('posted_tiktok')])
    unposted_ig = len([p for p in posts if p.get('image') and not p.get('posted_ig')])
    print(f'📦 Content bank: {len(posts)} total')
    print(f'🎵 TikTok ready: {unposted_tt}')
    print(f'📸 Instagram ready: {unposted_ig}')
else:
    print('⚠️  No content bank!')
"

echo ""

# Post to TikTok
echo "🎵 Posting to TikTok..."
python3 tiktok_poster.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ TikTok post successful!"
else
    echo ""
    echo "⚠️  TikTok post may need manual approval"
    echo "   Check: tiktok_money.log"
fi

echo ""
echo "=========================================="
echo "Next run: Tomorrow"
echo "=========================================="
