#!/usr/bin/env python3
"""
GENERATE IMAGES - Uses Martha_gen to create actual images
"""

import os
import sys
import json
import random
import requests
import sqlite3
from datetime import datetime

WORKSPACE = "/home/ubuntu/clawd"
MARTHA_GEN = f"{WORKSPACE}/Martha_gen"
BANK_FILE = f"{WORKSPACE}/auto_uploader/content_bank.json"
UPLOADS_DIR = f"{MARTHA_GEN}/uploads"

# API Keys from env
REPLICATE_TOKEN = "YOUR_REPLICATE_TOKEN"
GEMINI_KEY = "YOUR_GEMINI_API_KEY"

def load_bank():
    if os.path.exists(BANK_FILE):
        with open(BANK_FILE, 'r') as f:
            return json.load(f)
    return []

def save_bank(posts):
    with open(BANK_FILE, 'w') as f:
        json.dump(posts, f, indent=2)

def generate_caption(style, setting):
    """Generate caption using Gemini"""
    prompt = f"""You are Nour 2amar, a 24-year-old Egyptian wellness influencer from Tagammo3, Cairo. 
You love yoga, pilates, healthy food, and mindful living. 
Write an authentic, warm Instagram caption about {style} at {setting}.
Keep it under 150 characters. Add 2-3 relevant emojis. 
Be genuine, inspiring, and showcase your potential as a model."""
    
    try:
        url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}'
        data = {
            'contents': [{'role': 'user', 'parts': [{'text': prompt}]}],
            'generationConfig': {'maxOutputTokens': 200, 'temperature': 0.7}
        }
        response = requests.post(url, json=data, timeout=30)
        result = response.json()
        
        if 'candidates' in result and result['candidates']:
            return result['candidates'][0]['content']['parts'][0]['text'].strip()
    except Exception as e:
        print(f"   ⚠️ Gemini error: {e}")
    
    # Fallback captions
    fallbacks = [
        f"Living my best life in {setting} ✨🧘‍♀️",
        f"{style} vibes today 💫 #Nour2amar",
        f"Finding balance at {setting} 🌅",
        f"Egyptian wellness journey continues 🇪🇬✨"
    ]
    return random.choice(fallbacks)

def generate_image_replicate(prompt):
    """Generate image using Replicate"""
    headers = {
        'Authorization': f'Token {REPLICATE_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    # Enhanced prompt for Nour
    full_prompt = f"professional photo of Nour 2amar, 24 year old Egyptian woman from Tagammo3 Cairo, long dark brown wavy hair, hazel brown eyes, slim toned athletic body, wearing {prompt}, natural lighting, photorealistic, 8k, Instagram aesthetic, highly detailed"
    
    data = {
        'version': 'black-forest-labs/flux-schnell',
        'input': {
            'prompt': full_prompt,
            'num_outputs': 1,
            'aspect_ratio': '4:5'
        }
    }
    
    try:
        # Start prediction
        response = requests.post(
            'https://api.replicate.com/v1/predictions',
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code != 201:
            print(f"   ⚠️ Replicate error: {response.text}")
            return None
        
        result = response.json()
        prediction_id = result['id']
        
        # Poll for result
        poll_url = f'https://api.replicate.com/v1/predictions/{prediction_id}'
        for _ in range(30):
            time.sleep(2)
            poll = requests.get(poll_url, headers=headers, timeout=30).json()
            
            if poll['status'] == 'succeeded':
                image_url = poll['output'][0] if isinstance(poll['output'], list) else poll['output']
                return image_url
            elif poll['status'] == 'failed':
                print(f"   ⚠️ Generation failed: {poll.get('error')}")
                return None
        
        print("   ⚠️ Timeout waiting for image")
        return None
        
    except Exception as e:
        print(f"   ⚠️ Error: {e}")
        return None

def download_image(url, filename):
    """Download image to uploads folder"""
    try:
        response = requests.get(url, timeout=30)
        if response.status_code == 200:
            filepath = os.path.join(UPLOADS_DIR, filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)
            return filepath
    except Exception as e:
        print(f"   ⚠️ Download error: {e}")
    return None

import time

def generate_images(count=5):
    """Generate actual images for unposted content"""
    
    print("🎨 GENERATING ACTUAL IMAGES FOR NOUR")
    print("="*50)
    print()
    
    posts = load_bank()
    unposted = [p for p in posts if p.get('image') is None]
    
    if not unposted:
        print("⚠️ No posts need images!")
        return
    
    to_generate = min(count, len(unposted))
    print(f"Generating images for {to_generate} posts...")
    print()
    
    generated_count = 0
    for i, post in enumerate(unposted[:to_generate]):
        print(f"[{i+1}/{to_generate}] Post #{post['id']}")
        print(f"   Style: {post['style']}")
        print(f"   Setting: {post['setting']}")
        
        # Generate caption if default
        if not post.get('custom_caption'):
            caption = generate_caption(post['style'], post['setting'])
            post['caption'] = caption
            print(f"   Caption: {caption[:50]}...")
        
        # Generate image prompt
        prompt = f"{post['style']}, at {post['setting']}"
        print(f"   Generating image...")
        
        image_url = generate_image_replicate(prompt)
        
        if image_url:
            # Download image
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"nour_auto_{post['id']}_{timestamp}.jpg"
            filepath = download_image(image_url, filename)
            
            if filepath:
                post['image'] = filepath
                post['image_url'] = image_url
                generated_count += 1
                print(f"   ✅ Saved: {filename}")
            else:
                print(f"   ⚠️ Failed to download")
        else:
            print(f"   ⚠️ Failed to generate")
        
        print()
        time.sleep(1)  # Rate limiting
    
    save_bank(posts)
    print("="*50)
    print(f"✅ Generated {generated_count} images!")
    print(f"📦 Total posts ready: {len([p for p in posts if p.get('image')])}")
    print()
    print("🚀 NEXT: Run 'bash start_money.sh' to post to Instagram!")

if __name__ == "__main__":
    count = 5
    if len(sys.argv) > 1:
        count = int(sys.argv[1])
    
    generate_images(count)
