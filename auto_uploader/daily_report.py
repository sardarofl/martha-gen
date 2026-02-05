#!/usr/bin/env python3
import json
from datetime import datetime

print(f'=== DAILY REPORT: {datetime.now().strftime(\"%Y-%m-%d\")} ===')
try:
    with open('content_bank.json') as f:
        posts = json.load(f)
    total = len(posts)
    ig_posted = len([p for p in posts if p.get('posted_ig')])
    tt_posted = len([p for p in posts if p.get('posted_tiktok')])
    with_images = len([p for p in posts if p.get('image')])
    print(f'Total posts: {total}')
    print(f'Images ready: {with_images}')
    print(f'Posted to IG: {ig_posted}')
    print(f'Posted to TT: {tt_posted}')
except:
    print('No data yet')
print('='*40)
