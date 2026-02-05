#!/usr/bin/env python3
"""
AI Model Content Generator - Phase 1 & 2 Test Script
Run this to verify your APIs are working
"""

import os
import json
import requests
from pathlib import Path

# Load environment variables
def load_env():
    """Load .env file"""
    env_path = Path('.env')
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                if '=' in line and not line.startswith('#'):
                    key, value = line.strip().split('=', 1)
                    os.environ[key] = value

# Load character profile
def load_character(character_id):
    """Load character JSON"""
    char_path = Path(f'characters/{character_id}.json')
    if char_path.exists():
        with open(char_path) as f:
            return json.load(f)
    return None

# Test Replicate API
def test_replicate():
    """Test Replicate image generation"""
    token = os.getenv('REPLICATE_API_TOKEN')
    if not token or token == 'your_token_here':
        print("❌ REPLICATE_API_TOKEN not set in .env")
        return False
    
    print("🎨 Testing Replicate API...")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    data = {
        "version": "black-forest-labs/flux-schnell",
        "input": {
            "prompt": "professional photo of a 24 year old fitness model, gym setting, natural lighting, photorealistic",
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
            print(f"✅ Replicate API working! Prediction ID: {result.get('id', 'N/A')}")
            print(f"   Status: {result.get('status', 'unknown')}")
            print(f"   Cost per image: ~$0.003")
            return True
        else:
            print(f"❌ Replicate API error: {response.status_code}")
            print(f"   {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Replicate API failed: {e}")
        return False

# Test OpenAI API
def test_openai():
    """Test OpenAI caption generation"""
    token = os.getenv('OPENAI_API_KEY')
    if not token or token == 'sk-your_key_here':
        print("❌ OPENAI_API_KEY not set in .env")
        return False
    
    print("📝 Testing OpenAI API...")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "gpt-4o-mini",
        "messages": [
            {
                "role": "system",
                "content": "You are a flirty fitness influencer writing Instagram captions."
            },
            {
                "role": "user",
                "content": "Write a caption about morning workout. Keep under 100 words, add 3 emojis."
            }
        ],
        "max_tokens": 150
    }
    
    try:
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            caption = result['choices'][0]['message']['content']
            print(f"✅ OpenAI API working!")
            print(f"   Generated caption: {caption[:100]}...")
            print(f"   Cost: ~$0.0001 per caption")
            return True
        else:
            print(f"❌ OpenAI API error: {response.status_code}")
            print(f"   {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ OpenAI API failed: {e}")
        return False

# Test Gemini API
def test_gemini():
    """Test Google Gemini API"""
    token = os.getenv('GOOGLE_API_KEY')
    if not token or token == 'your_gemini_key_here':
        print("❌ GOOGLE_API_KEY not set in .env (optional but recommended)")
        return False
    
    print("🤖 Testing Gemini API...")
    
    try:
        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={token}",
            json={
                "contents": [{
                    "parts": [{"text": "Write a short Instagram caption for a gym selfie. 2 sentences, flirty tone, 2 emojis."}]
                }]
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            caption = result['candidates'][0]['content']['parts'][0]['text']
            print(f"✅ Gemini API working!")
            print(f"   Generated caption: {caption[:100]}...")
            print(f"   Cost: ~$0.00005 per caption (50% cheaper)")
            return True
        else:
            print(f"❌ Gemini API error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Gemini API failed: {e}")
        return False

# Main
def main():
    print("=" * 60)
    print("🚀 AI MODEL CONTENT GENERATOR - API TEST")
    print("=" * 60)
    print()
    
    # Load environment
    load_env()
    
    # Load character
    character = load_character('sophia_chen')
    if character:
        print(f"👤 Character loaded: {character['name']}")
        print(f"   Niche: {character['niche']}")
        print(f"   Age: {character['age']}, Style: {character['style']}")
        print()
    else:
        print("⚠️  Character file not found at characters/sophia_chen.json")
        print()
    
    # Test APIs
    results = []
    
    results.append(("Replicate (Images)", test_replicate()))
    print()
    
    results.append(("OpenAI (Captions)", test_openai()))
    print()
    
    results.append(("Gemini (Captions - optional)", test_gemini()))
    print()
    
    # Summary
    print("=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    for name, status in results:
        icon = "✅" if status else "❌"
        print(f"{icon} {name}")
    
    print()
    
    # Next steps
    working_apis = sum(1 for _, status in results if status)
    
    if working_apis >= 2:
        print("🎉 You have enough APIs working to start!")
        print()
        print("NEXT STEPS:")
        print("1. Run: docker-compose up -d")
        print("2. Open: http://localhost:5678 (n8n)")
        print("3. Login: admin / changeme123")
        print("4. Import workflow JSON")
        print()
    else:
        print("⚠️  You need at least Replicate + OpenAI to proceed")
        print()
        print("TODO:")
        print("1. Get API keys from the services above")
        print("2. Add them to .env file")
        print("3. Run this test again: python3 test_apis.py")

if __name__ == "__main__":
    main()
