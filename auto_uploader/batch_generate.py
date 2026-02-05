#!/usr/bin/env python3
"""
BATCH IMAGE GENERATOR
Generates multiple images with rate limit handling
"""

import json
import os
import time
import requests
from datetime import datetime

WORKSPACE = "/home/ubuntu/clawd"
BANK_FILE = f"{WORKSPACE}/auto_uploader/content_bank.json"
UPLOADS_DIR = f"{WORKSPACE}/Martha_gen/uploads"
REPLICATE_TOKEN = "YOUR_REPLICATE_TOKEN"

def load_bank():
    if os.path.exists(BANK_FILE):
        with open(BANK_FILE, 'r') as f:
            return json.load(f)
    return []

def save_bank(posts):
    with open(BANK_FILE, 'w') as f:
        json.dump(posts, f, indent=2)

def generate_single_image(prompt, post_id):
    """Generate one image"""
    headers = {
        'Authorization': f'Token {REPLICATE_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    full_prompt = f"professional photo of Nour 2amar, 24 year old Egyptian woman from Tagammo3 Cairo, long dark brown wavy hair, hazel brown eyes, slim toned athletic body, {prompt}, natural lighting, photorealistic, 8k, Instagram aesthetic"
    
    data = {
        'version': 'black-forest-labs/flux-schnell',
        'input': {
            'prompt': full_prompt,
            'num_outputs': 1,
            'aspect_ratio': '4:5'
        }
    }
    
    try:
        response = requests.post(
            'https://api.replicate.com/v1/predictions',
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 429:
            print(f"   ⏳ Rate limited, waiting...")
            time.sleep(15)
            return None
        
        if response.status_code != 201:
            print(f"   ❌ Error: {response.status_code}")
            return None
        
        result = response.json()
        prediction_id = result['id']
        
        # Poll for result
        poll_url = f'https://api.replicate.com/v1/predictions/{prediction_id}'
        for _ in range(20):
            time.sleep(3)
            poll = requests.get(poll_url, headers=headers, timeout=30).json()
            
            if poll['status'] == 'succeeded':
                return poll['output'][0] if isinstance(poll['output'], list) else poll['output']
            elif poll['status'] == 'failed':
                return None
        
        return None
        
    except Exception as e:
        print(f"   ❌ Exception: {e}")
        return None

def download_image(url, filename):
    try:
        response = requests.get(url, timeout=30)
        if response.status_code == 200:
            filepath = os.path.join(UPLOADS_DIR, filename)
            with open(filepath, 'wb') as f:
                f.write(response(content))
            return filepath
    except:
        pass
    return None

def batch_generate(count=5):
    print("🎨 BATCH IMAGE GENERATION")
    print("="*50)
    
    posts = load_bank()
    need_images = [p for p in posts if not p.get('image')]
    
    if not need_images:
        print("✅ All posts have images!")
        return
    
    to_generate = min(count, len(need_images))
    print(f"Generating {to_generate} images...")
    print()
    
    generated = 0
    for i, post in enumerate(need_images[:to_generate]):
        print(f"[{i+1}/{to_generate}] Post #{post['id']}")
        prompt = f"wearing {post['style']}, at {post['setting']}"
        
        url = generate_single_image(prompt, post['id'])
        
        if url:
            # Download
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"nour_{post['id']}_{timestamp}.webp"
            
            try:
                response = requests.get(url, timeout=30)
                if response.status_code == 200:
                    filepath = os.path.join(UPLOADS_DIR, filename)
                    with open(filepath, 'wb') as f:
                        f.write(response.content)
                    
                    post['image'] = filepath
                    post['image_url'] = url
                    generated += 1
                    print(f"   ✅ Saved: {filename}")
            except Exception as e:
                print(f"   ❌ Download failed: {e}")
        else:
            print(f"   ❌ Generation failed")
        
        # Rate limit delay
        if i < to_generate - 1:
            print(f"   ⏳ Waiting 15s for rate limit...")
            time.sleep(15)
        print()
    
    save_bank(posts)
    print("="*50)
    print(f"✅ Generated {generated}/{to_generate} images!")
    print(f"📦 Ready to post: {len([p for p in posts if p.get('image')])}")

if __name__ == "__main__":
    import sys
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    batch_generate(count)
