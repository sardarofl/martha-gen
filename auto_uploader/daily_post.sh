#!/bin/bash
# DAILY MONEY MACHINE - Runs automatically
# This posts content every day

cd /home/ubuntu/clawd/auto_uploader

echo "=========================================="
echo "💰 DAILY MONEY MACHINE - $(date)"
echo "=========================================="
echo ""

# Check if we have content
CONTENT_COUNT=$(python3 -c "
import json
import os
if os.path.exists('content_bank.json'):
    with open('content_bank.json') as f:
        posts = json.load(f)
    unposted_ig = len([p for p in posts if p.get('image') and not p.get('posted_ig')])
    print(unposted_ig)
else:
    print(0)
" 2>/dev/null)

if [ "$CONTENT_COUNT" -lt 3 ]; then
    echo "⚠️  Low on content ($CONTENT_COUNT posts left)"
    echo "   Generating more images..."
    python3 generate_images.py 3 >> /home/ubuntu/clawd/auto_uploader/daily.log 2>&1
fi

# Post to Instagram
echo "📸 Posting to Instagram..."
python3 post_instagram_v2.py >> /home/ubuntu/clawd/auto_uploader/daily.log 2>&1

if [ $? -eq 0 ]; then
    echo "   ✅ Instagram post successful!"
else
    echo "   ⚠️  Instagram post may have failed (check daily.log)"
fi

# Post to TikTok (if credentials are set)
echo "🎵 Posting to TikTok..."
python3 post_tiktok.py >> /home/ubuntu/clawd/auto_uploader/daily.log 2>&1

echo ""
echo "=========================================="
echo "✅ Daily posts completed!"
echo "📊 Check daily.log for details"
echo "⏰ Next run: Tomorrow same time"
echo "=========================================="
