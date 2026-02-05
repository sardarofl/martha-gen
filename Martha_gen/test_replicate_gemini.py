#!/usr/bin/env python3
"""
Test Script - Replicate + Gemini Only (No OpenAI)
Run this to verify your APIs are working
"""

import os
import json
import time

# Load environment variables
def load_env():
    with open('.env') as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                os.environ[key] = value

load_env()

print("=" * 60)
print("🚀 TESTING: Replicate + Gemini (No OpenAI)")
print("=" * 60)
print()

# Test 1: Replicate Image Generation
print("🎨 Testing Replicate Image Generation...")
print("-" * 60)

import requests

token = os.getenv('REPLICATE_API_TOKEN')
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

data = {
    "version": "black-forest-labs/flux-schnell",
    "input": {
        "prompt": "professional photo of Sophia Chen, 24 year old Asian fitness model, wearing black sports bra and leggings, modern gym setting, natural lighting, photorealistic, Instagram model aesthetic",
        "num_outputs": 1,
        "aspect_ratio": "4:5"
    }
}

try:
    response = requests.post(
        "https://api.replicate.com/v1/predictions",
        headers=headers,
        json=data,
        timeout=30
    )
    
    if response.status_code == 201:
        result = response.json()
        print(f"✅ SUCCESS! Prediction created")
        print(f"   ID: {result.get('id')}")
        print(f"   Status: {result.get('status')}")
        print(f"   Cost: ~$0.003 per image")
        print()
        print("⏳ Waiting for image to generate (10-15 seconds)...")
        
        # Poll for result
        prediction_id = result.get('id')
        poll_url = f"https://api.replicate.com/v1/predictions/{prediction_id}"
        
        for i in range(20):  # Max 20 attempts
            time.sleep(2)
            poll_response = requests.get(poll_url, headers=headers)
            poll_result = poll_response.json()
            
            if poll_result.get('status') == 'succeeded':
                image_url = poll_result.get('output', [''])[0] if isinstance(poll_result.get('output'), list) else poll_result.get('output')
                print(f"✅ IMAGE READY!")
                print(f"   URL: {image_url[:80]}...")
                print()
                break
            elif poll_result.get('status') == 'failed':
                print(f"❌ Generation failed: {poll_result.get('error')}")
                break
            else:
                print(f"   Still processing... ({i+1}/20)")
        else:
            print(f"   Check manually at: https://replicate.com/p/{prediction_id}")
            
    elif response.status_code == 402:
        print("❌ FAILED: No credit on Replicate account")
        print("   Go to: https://replicate.com/account/billing#billing")
        print()
    else:
        print(f"❌ FAILED: HTTP {response.status_code}")
        print(f"   {response.text}")
        
except Exception as e:
    print(f"❌ ERROR: {e}")

print()
print("=" * 60)
print()

# Test 2: Gemini Caption Generation
print("📝 Testing Gemini Caption Generation...")
print("-" * 60)

gemini_key = os.getenv('GOOGLE_API_KEY')

gemini_data = {
    "contents": [{
        "role": "user",
        "parts": [{
            "text": "You are Sophia Chen, a 24-year-old flirty fitness influencer. Write an Instagram caption about gym workout. Keep it under 150 characters. Add 2-3 emojis. Be playful and confident."
        }]
    }],
    "generationConfig": {
        "maxOutputTokens": 200,
        "temperature": 0.7
    }
}

try:
    response = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}",
        json=gemini_data,
        timeout=30
    )
    
    if response.status_code == 200:
        result = response.json()
        caption = result['candidates'][0]['content']['parts'][0]['text']
        print(f"✅ SUCCESS!")
        print(f"   Caption: {caption}")
        print(f"   Cost: ~$0.00005 (FREE tier available)")
    else:
        print(f"❌ FAILED: HTTP {response.status_code}")
        print(f"   {response.text}")
        
except Exception as e:
    print(f"❌ ERROR: {e}")

print()
print("=" * 60)
print("🎉 ALL TESTS COMPLETE")
print("=" * 60)
print()
print("If both tests passed, you're ready to:")
print("1. Start n8n: docker-compose up -d")
print("2. Open: http://localhost:5678")
print("3. Import: workflow-gemini-replicate.json")
print("4. Click 'Execute Workflow' to test!")
