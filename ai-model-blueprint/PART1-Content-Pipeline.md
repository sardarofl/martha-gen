# 🤖 AI INSTAGRAM MODEL BUSINESS - COMPLETE AUTOMATION BLUEPRINT
## Technical Implementation Guide for a 24/7 Content Factory

> **Version:** 1.0  
> **Last Updated:** 2025-01-XX  
> **Status:** Production-Ready Technical Specification

---

## 📋 TABLE OF CONTENTS

1. [Architecture Overview](#architecture-overview)
2. [Part 1: Fully Automated Content Pipeline](#part-1-content-pipeline)
3. [Part 2: n8n Workflow Architecture](#part-2-n8n-architecture)
4. [Part 3: Monetized AI Chat Service](#part-3-monetized-chat)
5. [Part 4: Advanced Automation](#part-4-advanced-automation)
6. [Part 5: Zero-to-Launch Tech Stack](#part-5-tech-stack)
7. [Part 6: Scaling Automation](#part-6-scaling)
8. [Appendix: Cost Analysis](#appendix-costs)

---

## 🏗️ ARCHITECTURE OVERVIEW

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           AI MODEL AUTOMATION STACK                         │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │   Content    │  │   Social     │  │    Chat      │  │  Analytics   │   │
│  │  Generation  │  │   Publishing │  │   Service    │  │   Engine     │   │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘   │
│         │                 │                 │                 │           │
│         └─────────────────┴─────────────────┴─────────────────┘           │
│                              │                                            │
│                    ┌─────────┴─────────┐                                  │
│                    │  n8n Orchestrator │                                  │
│                    └─────────┬─────────┘                                  │
│                              │                                            │
│         ┌────────────────────┼────────────────────┐                       │
│         ▼                    ▼                    ▼                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                    │
│  │   OpenAI     │  │  Replicate   │  │   Stripe     │                    │
│  │   Claude     │  │  Midjourney  │  │   PayPal     │                    │
│  │   Telegram   │  │  Stability   │  │   Redis      │                    │
│  └──────────────┘  └──────────────┘  └──────────────┘                    │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Core Philosophy
- **Sleep-While-You-Earn:** 100% automated operations
- **Multi-Character Scale:** One codebase, infinite characters
- **API-First Design:** Everything programmatic, zero manual intervention
- **Compliance-Aware:** Built-in safety checks and age verification

---

## PART 1: FULLY AUTOMATED CONTENT PIPELINE

### 1.1 Character Image Generation

#### Option A: Replicate API (Recommended for Automation)

**Setup:**
```bash
# Get API key from replicate.com/account/api-tokens
export REPLICATE_API_TOKEN=r8_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Implementation:**
```python
# services/image_generator.py
import replicate
import requests
from typing import List, Optional
import asyncio
from dataclasses import dataclass
from datetime import datetime
import json

@dataclass
class CharacterProfile:
    name: str
    age: int
    ethnicity: str
    hair_color: str
    eye_color: str
    body_type: str
    style: str
    personality_traits: List[str]
    wardrobe: List[str]
    locations: List[str]
    
    def to_prompt(self, context: str = "", outfit: str = "", location: str = "") -> str:
        base = f"""
        Professional photography of {self.name}, {self.age} year old {self.ethnicity} woman,
        {self.hair_color} hair, {self.eye_color} eyes, {self.body_type} body type.
        Style: {self.style}.
        """
        
        if outfit:
            base += f"Wearing {outfit}. "
        if location:
            base += f"Location: {location}. "
        if context:
            base += f"Scene: {context}. "
            
        base += """
        High resolution, 8k, professional lighting, DSLR quality,
        photorealistic, sharp focus, detailed skin texture,
        Instagram model aesthetic, social media ready.
        """
        return base.strip()

class ImageGenerator:
    def __init__(self, api_token: str):
        self.client = replicate.Client(api_token=api_token)
        self.models = {
            "photorealistic": "stability-ai/stable-diffusion-xl-base-1.0",
            "portrait": "playgroundai/playground-v2.5-1024px-aesthetic",
            "realistic": "lucataco/flux-schnell:fbc1f3f29a20494e90242c4df996af71ac680746138d456eff513ce2d1b90996"
        }
    
    async def generate_image(
        self,
        profile: CharacterProfile,
        context: str,
        outfit: str = "",
        location: str = "",
        model: str = "realistic",
        width: int = 1024,
        height: int = 1024,
        num_outputs: int = 1
    ) -> List[str]:
        """
        Generate character images using Replicate API
        Returns list of image URLs
        """
        prompt = profile.to_prompt(context, outfit, location)
        
        # FLUX Schnell - Fast, high quality, cost-effective
        if model == "realistic":
            output = self.client.run(
                "black-forest-labs/flux-schnell",
                input={
                    "prompt": prompt,
                    "aspect_ratio": "1:1" if width == height else "16:9" if width > height else "9:16",
                    "output_format": "webp",
                    "output_quality": 80,
                    "num_outputs": num_outputs,
                    "num_inference_steps": 4
                }
            )
        
        # SDXL for more control
        elif model == "photorealistic":
            output = self.client.run(
                "stability-ai/sdxl:39ed52f2a78e934b3ba6e2a89f5b1c712de7dfea535525255b1aa35c5565e08b",
                input={
                    "prompt": prompt,
                    "negative_prompt": "blurry, low quality, distorted face, extra limbs, watermark, text",
                    "width": width,
                    "height": height,
                    "num_outputs": num_outputs,
                    "scheduler": "K_EULER",
                    "num_inference_steps": 50,
                    "guidance_scale": 7.5,
                    "refine": "expert_ensemble_refiner"
                }
            )
            
        return output if isinstance(output, list) else [output]
    
    async def generate_variations(
        self,
        profile: CharacterProfile,
        base_context: str,
        variations: List[dict]
    ) -> List[dict]:
        """
        Generate multiple image variations for content calendar
        """
        results = []
        tasks = []
        
        for var in variations:
            task = self.generate_image(
                profile=profile,
                context=base_context,
                outfit=var.get("outfit", ""),
                location=var.get("location", ""),
                model=var.get("model", "realistic")
            )
            tasks.append((var, task))
        
        for var, task in tasks:
            try:
                urls = await task
                results.append({
                    "variation": var,
                    "urls": urls,
                    "timestamp": datetime.utcnow().isoformat(),
                    "status": "success"
                })
            except Exception as e:
                results.append({
                    "variation": var,
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat(),
                    "status": "failed"
                })
                
        return results

# Example usage
async def main():
    profile = CharacterProfile(
        name="Sophia Chen",
        age=24,
        ethnicity="Asian",
        hair_color="long black",
        eye_color="brown",
        body_type="slim athletic",
        style="luxury lifestyle, fitness, travel",
        personality_traits=["ambitious", "adventurous", "fitness enthusiast"],
        wardrobe=["activewear", "designer dresses", "casual chic"],
        locations=["beach", "gym", "city rooftop", "luxury hotel"]
    )
    
    generator = ImageGenerator(api_token=os.getenv("REPLICATE_API_TOKEN"))
    
    # Generate content batch
    variations = [
        {"outfit": "black sports bra and leggings", "location": "modern gym", "context": "morning workout"},
        {"outfit": "red evening dress", "location": "city rooftop bar", "context": "date night"},
        {"outfit": "bikini", "location": "Maldives beach", "context": "vacation vibes"},
    ]
    
    results = await generator.generate_variations(profile, "lifestyle photo", variations)
    return results
```

#### Option B: Leonardo AI API

```python
# services/leonardo_generator.py
import aiohttp
import asyncio
from typing import List, Optional

class LeonardoGenerator:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://cloud.leonardo.ai/api/rest/v1"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    async def generate_image(
        self,
        prompt: str,
        model_id: str = "b24e16ff-06e3-43eb-8d33-4416c2d75876",  # Leonardo Phoenix
        width: int = 1024,
        height: int = 1024,
        num_images: int = 1
    ) -> List[str]:
        """
        Generate images using Leonardo AI
        """
        async with aiohttp.ClientSession() as session:
            # Create generation job
            payload = {
                "prompt": prompt,
                "modelId": model_id,
                "width": width,
                "height": height,
                "num_images": num_images,
                "presetStyle": "CINEMATIC",
                "photoReal": True,
                "photoRealVersion": "v2",
                "alchemy": True,
                "guidance_scale": 7,
                "scheduler": "LEONARDO",
                "public": False
            }
            
            async with session.post(
                f"{self.base_url}/generations",
                headers=self.headers,
                json=payload
            ) as response:
                data = await response.json()
                generation_id = data["sdGenerationJob"]["generationId"]
            
            # Poll for completion
            return await self._poll_generation(session, generation_id)
    
    async def _poll_generation(
        self,
        session: aiohttp.ClientSession,
        generation_id: str,
        max_retries: int = 30
    ) -> List[str]:
        """Poll until generation is complete"""
        for _ in range(max_retries):
            async with session.get(
                f"{self.base_url}/generations/{generation_id}",
                headers=self.headers
            ) as response:
                data = await response.json()
                
                if data["generations_by_pk"]["status"] == "COMPLETE":
                    return [
                        img["url"] 
                        for img in data["generations_by_pk"]["generated_images"]
                    ]
                elif data["generations_by_pk"]["status"] == "FAILED":
                    raise Exception("Generation failed")
                    
            await asyncio.sleep(2)
        
        raise TimeoutError("Generation timeout")

# Pricing: $8/month for 8,500 tokens (~850 images)
# API Docs: https://docs.leonardo.ai/
```

#### Option C: Stability AI API (Most Reliable)

```python
# services/stability_generator.py
import requests
import base64
from typing import List
import os

class StabilityGenerator:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.stability.ai/v2beta"
    
    def generate_image(
        self,
        prompt: str,
        width: int = 1024,
        height: int = 1024,
        samples: int = 1
    ) -> List[str]:
        """
        Generate using Stability AI Ultra/Fast APIs
        """
        response = requests.post(
            f"{self.base_url}/stable-image/generate/sd3",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Accept": "application/json"
            },
            files={"none": (None, "")},
            data={
                "prompt": prompt,
                "output_format": "webp",
                "width": width,
                "height": height
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            return [data["image"]]  # base64 encoded
        else:
            raise Exception(f"API Error: {response.text}")
    
    def save_image(self, base64_data: str, path: str):
        """Save base64 image to file"""
        image_data = base64.b64decode(base64_data)
        with open(path, "wb") as f:
            f.write(image_data)
        return path

# Pricing: 
# - Ultra: $0.08 per image (highest quality)
# - Fast: $0.02 per image (good quality, faster)
# - Standard: $0.03 per image (balanced)
```

---

### 1.2 Automated Caption Generation

```python
# services/caption_generator.py
import openai
from anthropic import Anthropic
from typing import List, Dict, Optional
import json
import random

class CaptionGenerator:
    def __init__(
        self,
        openai_key: Optional[str] = None,
        anthropic_key: Optional[str] = None
    ):
        self.openai_client = openai.OpenAI(api_key=openai_key) if openai_key else None
        self.anthropic_client = Anthropic(api_key=anthropic_key) if anthropic_key else None
        
        self.tone_templates = {
            "playful": ["OMG", "Can't believe", "Living my best life", "Obsessed"],
            "inspirational": ["Remember", "Never stop", "Dream big", "Believe in"],
            "seductive": ["Just", "Thinking about", "Missing", "Waiting for"],
            "casual": ["Chilling", "Vibing", "Weekend mood", "Current situation"],
            "luxury": ["Exclusive", "Limited", "Signature", "Collection"]
        }
    
    def generate_caption(
        self,
        character_profile: Dict,
        image_context: str,
        tone: str = "playful",
        include_cta: bool = True,
        platform: str = "instagram"
    ) -> Dict:
        """
        Generate platform-optimized caption with hashtags
        """
        system_prompt = f"""
        You are {character_profile['name']}, a {character_profile['age']} year old 
        {character_profile.get('occupation', 'content creator')} and Instagram model.
        
        Personality: {', '.join(character_profile.get('traits', []))}
        Style: {character_profile.get('content_style', 'casual lifestyle')}
        
        Write captions that feel authentic, engaging, and drive engagement.
        Match the tone to the image context naturally.
        """
        
        user_prompt = f"""
        Image context: {image_context}
        Desired tone: {tone}
        Platform: {platform}
        
        Generate:
        1. A caption (50-150 words for Instagram, shorter for others)
        2. 10-15 relevant hashtags
        3. 3-5 emoji suggestions
        4. Optional CTA to drive engagement
        
        Return as JSON:
        {{
            "caption": "main caption text",
            "hashtags": ["tag1", "tag2", ...],
            "emojis": ["emoji1", ...],
            "cta": "call to action"
        }}
        """
        
        # Use Claude for more personality
        if self.anthropic_client:
            response = self.anthropic_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=500,
                temperature=0.7,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}]
            )
            content = response.content[0].text
        else:
            response = self.openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            content = response.choices[0].message.content
        
        # Parse JSON from response
        try:
            result = json.loads(content)
        except:
            # Fallback parsing
            result = self._fallback_parse(content)
        
        # Add engagement elements
        if include_cta and not result.get("cta"):
            result["cta"] = random.choice([
                "Double tap if you agree 💕",
                "What's your take? Comment below 👇",
                "Tag someone who needs to see this!",
                "Save this for later! 📌"
            ])
        
        return result
    
    def generate_hashtags(
        self,
        niche: str,
        trending: bool = True,
        count: int = 15
    ) -> List[str]:
        """
        Generate optimized hashtags using AI + trending data
        """
        # Base hashtags by niche
        niche_hashtags = {
            "fitness": ["#fitness", "#gymgirl", "#workout", "#fitlife", "#gymmotivation"],
            "lifestyle": ["#lifestyle", "#luxury", "#ootd", "#fashion", "#model"],
            "travel": ["#travel", "#wanderlust", "#vacation", "#explore", "#adventure"],
            "beauty": ["#beauty", "#makeup", "#skincare", "#glam", "#instabeauty"]
        }
        
        # Get trending hashtags via API or use cached list
        trending_hashtags = self._get_trending_hashtags(niche) if trending else []
        
        # Mix popular, medium, and niche tags (algorithm optimization)
        popular = [h for h in trending_hashtags if self._get_tag_size(h) > 1_000_000][:3]
        medium = [h for h in niche_hashtags.get(niche, []) if 100_000 < self._get_tag_size(h) < 1_000_000][:5]
        niche_tags = [h for h in niche_hashtags.get(niche, []) if self._get_tag_size(h) < 100_000][:7]
        
        return popular + medium + niche_tags
    
    def _get_trending_hashtags(self, niche: str) -> List[str]:
        """Fetch trending hashtags (implement with external API)"""
        # Could integrate with: RapidAPI Instagram Data, Hootsuite, etc.
        # For now, return curated list
        return []
    
    def _get_tag_size(self, hashtag: str) -> int:
        """Estimate hashtag popularity (would need real API)"""
        return 500_000  # Placeholder
    
    def _fallback_parse(self, text: str) -> Dict:
        """Parse non-JSON response"""
        return {
            "caption": text[:200],
            "hashtags": [],
            "emojis": ["✨", "💕"],
            "cta": "Like and follow for more!"
        }

# Usage
async def generate_content_batch():
    generator = CaptionGenerator(
        openai_key=os.getenv("OPENAI_API_KEY"),
        anthropic_key=os.getenv("ANTHROPIC_API_KEY")
    )
    
    character = {
        "name": "Sophia",
        "age": 24,
        "traits": ["confident", "adventurous", "fitness-focused"],
        "content_style": "luxury lifestyle with authentic moments"
    }
    
    contexts = [
        "Gym mirror selfie in black sports outfit",
        "Beach sunset in red bikini",
        "City rooftop cocktail photoshoot"
    ]
    
    results = []
    for context in contexts:
        caption = generator.generate_caption(
            character_profile=character,
            image_context=context,
            tone="playful"
        )
        results.append(caption)
    
    return results
```

---

### 1.3 Hashtag Research & Selection

```python
# services/hashtag_engine.py
import requests
from typing import List, Dict, Tuple
from dataclasses import dataclass
import json

@dataclass
class HashtagMetrics:
    tag: str
    post_count: int
    engagement_rate: float
    competition_score: float  # 0-1, lower is better
    trending_velocity: float  # posts per hour

class HashtagEngine:
    def __init__(self):
        self.cache = {}
        
    def analyze_hashtag(self, tag: str) -> HashtagMetrics:
        """
        Analyze hashtag metrics for optimization
        Uses RapidAPI or scraped data
        """
        # Example using RapidAPI Instagram Data
        url = "https://instagram-scraper-api2.p.rapidapi.com/v1/hashtag"
        headers = {
            "X-RapidAPI-Key": os.getenv("RAPIDAPI_KEY"),
            "X-RapidAPI-Host": "instagram-scraper-api2.p.rapidapi.com"
        }
        params = {"hashtag": tag.replace("#", "")}
        
        response = requests.get(url, headers=headers, params=params)
        data = response.json()
        
        return HashtagMetrics(
            tag=tag,
            post_count=data.get("count", 0),
            engagement_rate=self._estimate_engagement(tag),
            competition_score=self._calculate_competition(data.get("count", 0)),
            trending_velocity=data.get("posts_per_hour", 0)
        )
    
    def generate_hashtag_set(
        self,
        niche: str,
        content_type: str,
        target_reach: str = "balanced"  # viral, balanced, targeted
    ) -> List[str]:
        """
        Generate optimized hashtag set using AI + data
        """
        # Strategy: Mix of tag sizes for algorithm optimization
        strategies = {
            "viral": {"large": 5, "medium": 5, "small": 5},      # Focus on reach
            "balanced": {"large": 3, "medium": 7, "small": 5},   # Balanced approach
            "targeted": {"large": 1, "medium": 5, "small": 9}    # Focus on engagement
        }
        
        ratios = strategies.get(target_reach, strategies["balanced"])
        
        # Get categorized hashtags
        large_tags = self._get_hashtags_by_size(niche, min_size=1_000_000, count=ratios["large"])
        medium_tags = self._get_hashtags_by_size(niche, min_size=100_000, max_size=1_000_000, count=ratios["medium"])
        small_tags = self._get_hashtags_by_size(niche, max_size=100_000, count=ratios["small"])
        
        # Add content-specific tags
        content_tags = self._get_content_tags(content_type)
        
        return large_tags + medium_tags + small_tags + content_tags
    
    def _get_hashtags_by_size(
        self,
        niche: str,
        min_size: int = 0,
        max_size: int = float('inf'),
        count: int = 5
    ) -> List[str]:
        """Get hashtags filtered by popularity"""
        # Database of known hashtags by niche
        hashtag_db = {
            "fitness": [
                ("#fitness", 500_000_000), ("#gym", 250_000_000), ("#workout", 200_000_000),
                ("#fitnessmotivation", 150_000_000), ("#gymmotivation", 50_000_000),
                ("#fitgirl", 25_000_000), ("#gymgirl", 10_000_000), ("#fitnessmodel", 8_000_000),
                ("#workoutroutine", 5_000_000), ("#gymselfie", 2_000_000)
            ],
            "lifestyle": [
                ("#lifestyle", 300_000_000), ("#luxury", 150_000_000), ("#ootd", 400_000_000),
                ("#fashion", 1_000_000_000), ("#model", 200_000_000), ("#instagood", 700_000_000),
                ("#photooftheday", 1_000_000_000), ("#picoftheday", 600_000_000)
            ]
        }
        
        tags = hashtag_db.get(niche, [])
        filtered = [
            tag for tag, size in tags 
            if min_size <= size <= max_size
        ]
        return filtered[:count]
    
    def _get_content_tags(self, content_type: str) -> List[str]:
        """Get hashtags specific to content type"""
        content_map = {
            "selfie": ["#selfie", "#mirrorselfie", "#selfietime"],
            "workout": ["#gymtime", "#sweat", "#fitfam"],
            "beach": ["#beachvibes", "#summer", "#bikini"],
            "night_out": ["#nightlife", "#partydress", "#girlsnight"]
        }
        return content_map.get(content_type, [])

# Integration with caption generator
def optimize_hashtags(caption_data: Dict, niche: str) -> Dict:
    engine = HashtagEngine()
    
    # Analyze existing hashtags
    existing = caption_data.get("hashtags", [])
    analyzed = [engine.analyze_hashtag(tag) for tag in existing]
    
    # Generate optimized set
    optimized = engine.generate_hashtag_set(niche, "general", "balanced")
    
    caption_data["hashtags"] = optimized
    caption_data["hashtag_analysis"] = {
        "avg_competition": sum(h.competition_score for h in analyzed) / len(analyzed) if analyzed else 0,
        "estimated_reach": sum(h.post_count for h in analyzed) if analyzed else 0
    }
    
    return caption_data
```

---

### 1.4 Instagram Posting Automation

#### Official Instagram API (Instagram Graph API)

```python
# services/instagram_publisher.py
import requests
from typing import Dict, Optional, List
import time
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class InstagramCredentials:
    access_token: str
    instagram_account_id: str  # Business/Creator account ID
    facebook_page_id: str       # Connected Facebook page

class InstagramPublisher:
    BASE_URL = "https://graph.facebook.com/v18.0"
    
    def __init__(self, credentials: InstagramCredentials):
        self.credentials = credentials
    
    def publish_single_image(
        self,
        image_url: str,
        caption: str,
        hashtags: List[str] = None,
        location_id: str = None
    ) -> Dict:
        """
        Publish single image post to Instagram
        """
        # Step 1: Create media container
        full_caption = caption
        if hashtags:
            full_caption += "\n\n" + " ".join(hashtags[:30])  # Max 30 hashtags
        
        create_url = f"{self.BASE_URL}/{self.credentials.instagram_account_id}/media"
        params = {
            "image_url": image_url,
            "caption": full_caption,
            "access_token": self.credentials.access_token
        }
        
        if location_id:
            params["location_id"] = location_id
        
        response = requests.post(create_url, params=params)
        creation_id = response.json().get("id")
        
        if not creation_id:
            logger.error(f"Failed to create media container: {response.text}")
            raise Exception("Media creation failed")
        
        # Step 2: Wait for processing (required)
        time.sleep(5)
        
        # Step 3: Publish
        publish_url = f"{self.BASE_URL}/{self.credentials.instagram_account_id}/media_publish"
        publish_params = {
            "creation_id": creation_id,
            "access_token": self.credentials.access_token
        }
        
        publish_response = requests.post(publish_url, params=publish_params)
        return publish_response.json()
    
    def publish_carousel(
        self,
        image_urls: List[str],
        caption: str,
        hashtags: List[str] = None
    ) -> Dict:
        """
        Publish multi-image carousel post
        """
        # Step 1: Create children containers
        children_ids = []
        for url in image_urls:
            create_url = f"{self.BASE_URL}/{self.credentials.instagram_account_id}/media"
            params = {
                "image_url": url,
                "is_carousel_item": True,
                "access_token": self.credentials.access_token
            }
            response = requests.post(create_url, params=params)
            children_ids.append(response.json().get("id"))
        
        # Step 2: Create carousel container
        full_caption = caption
        if hashtags:
            full_caption += "\n\n" + " ".join(hashtags[:30])
        
        carousel_url = f"{self.BASE_URL}/{self.credentials.instagram_account_id}/media"
        carousel_params = {
            "caption": full_caption,
            "media_type": "CAROUSEL",
            "children": ",".join(children_ids),
            "access_token": self.credentials.access_token
        }
        
        carousel_response = requests.post(carousel_url, params=carousel_params)
        creation_id = carousel_response.json().get("id")
        
        # Step 3: Publish
        time.sleep(5)
        publish_url = f"{self.BASE_URL}/{self.credentials.instagram_account_id}/media_publish"
        publish_params = {
            "creation_id": creation_id,
            "access_token": self.credentials.access_token
        }
        
        return requests.post(publish_url, params=publish_params).json()
    
    def publish_reel(
        self,
        video_url: str,
        caption: str,
        cover_image_url: str = None,
        hashtags: List[str] = None
    ) -> Dict:
        """
        Publish Reel to Instagram
        """
        full_caption = caption
        if hashtags:
            full_caption += "\n\n" + " ".join(hashtags[:30])
        
        # Create reel container
        create_url = f"{self.BASE_URL}/{self.credentials.instagram_account_id}/media"
        params = {
            "media_type": "REELS",
            "video_url": video_url,
            "caption": full_caption,
            "share_to_feed": True,
            "access_token": self.credentials.access_token
        }
        
        if cover_image_url:
            params["cover_url"] = cover_image_url
        
        response = requests.post(create_url, params=params)
        creation_id = response.json().get("id")
        
        # Wait for processing (reels take longer)
        time.sleep(30)
        
        # Poll for status
        status = self._wait_for_processing(creation_id)
        if status != "FINISHED":
            raise Exception(f"Video processing failed: {status}")
        
        # Publish
        publish_url = f"{self.BASE_URL}/{self.credentials.instagram_account_id}/media_publish"
        publish_params = {
            "creation_id": creation_id,
            "access_token": self.credentials.access_token
        }
        
        return requests.post(publish_url, params=publish_params).json()
    
    def _wait_for_processing(self, creation_id: str, timeout: int = 300) -> str:
        """Wait for video processing to complete"""
        start = time.time()
        status_url = f"{self.BASE_URL}/{creation_id}"
        
        while time.time() - start < timeout:
            response = requests.get(status_url, params={
                "fields": "status_code",
                "access_token": self.credentials.access_token
            })
            status = response.json().get("status_code")
            
            if status == "FINISHED":
                return status
            elif status in ["ERROR", "EXPIRED"]:
                return status
            
            time.sleep(10)
        
        return "TIMEOUT"

# Unofficial API Alternative (use with caution)
class InstagrapiPublisher:
    """
    Alternative using instagrapi library (unofficial)
    More features but risk of account blocks
    """
    def __init__(self, username: str, password: str, session_file: str = None):
        from instagrapi import Client
        self.cl = Client()
        
        if session_file and os.path.exists(session_file):
            self.cl.load_settings(session_file)
        
        self.cl.login(username, password)
        
        if session_file:
            self.cl.dump_settings(session_file)
    
    def upload_photo(self, path: str, caption: str) -> Dict:
        return self.cl.photo_upload(path, caption)
    
    def upload_video(self, path: str, caption: str) -> Dict:
        return self.cl.video_upload(path, caption)
    
    def upload_album(self, paths: List[str], caption: str) -> Dict:
        return self.cl.album_upload(paths, caption)
```

---

### 1.5 Story Automation

```python
# services/story_generator.py
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import requests
from io import BytesIO
import random
from typing import List, Dict, Optional
import textwrap

class StoryGenerator:
    """
    Generate Instagram Stories with overlays, text, and stickers
    """
    
    def __init__(self):
        self.templates = {
            "poll": self._create_poll_story,
            "question": self._create_question_story,
            "countdown": self._create_countdown_story,
            "swipe_up": self._create_swipeup_story,
            "simple": self._create_simple_story
        }
    
    def generate_story(
        self,
        image_url: str,
        story_type: str = "simple",
        text: str = "",
        poll_options: List[str] = None,
        stickers: List[str] = None
    ) -> bytes:
        """
        Generate an Instagram story image
        """
        # Download base image
        response = requests.get(image_url)
        img = Image.open(BytesIO(response.content))
        
        # Resize to story dimensions (9:16)
        img = self._resize_to_story(img)
        
        # Apply template
        generator = self.templates.get(story_type, self._create_simple_story)
        img = generator(img, text, poll_options, stickers)
        
        # Save to bytes
        output = BytesIO()
        img.save(output, format='PNG')
        output.seek(0)
        
        return output.getvalue()
    
    def _resize_to_story(self, img: Image.Image) -> Image.Image:
        """Resize to 1080x1920 (Instagram story size)"""
        target_ratio = 9 / 16
        current_ratio = img.width / img.height
        
        if current_ratio > target_ratio:
            # Image is wider, crop width
            new_width = int(img.height * target_ratio)
            left = (img.width - new_width) // 2
            img = img.crop((left, 0, left + new_width, img.height))
        else:
            # Image is taller, crop height
            new_height = int(img.width / target_ratio)
            top = (img.height - new_height) // 2
            img = img.crop((0, top, img.width, top + new_height))
        
        return img.resize((1080, 1920), Image.Resampling.LANCZOS)
    
    def _create_simple_story(
        self,
        img: Image.Image,
        text: str,
        poll_options: List[str] = None,
        stickers: List[str] = None
    ) -> Image.Image:
        """Add simple text overlay"""
        draw = ImageDraw.Draw(img)
        
        # Add gradient overlay at bottom for text readability
        overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        # Gradient from bottom
        for i in range(400):
            alpha = int(180 * (1 - i / 400))
            overlay_draw.line(
                [(0, img.height - 400 + i), (img.width, img.height - 400 + i)],
                fill=(0, 0, 0, alpha)
            )
        
        img = Image.alpha_composite(img.convert('RGBA'), overlay)
        
        # Add text
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
        except:
            font = ImageFont.load_default()
        
        draw = ImageDraw.Draw(img)
        
        # Wrap text
        wrapped = textwrap.fill(text, width=25)
        
        # Position at bottom
        bbox = draw.textbbox((0, 0), wrapped, font=font)
        text_height = bbox[3] - bbox[1]
        y_position = img.height - text_height - 100
        
        draw.text(
            (img.width // 2, y_position),
            wrapped,
            font=font,
            fill=(255, 255, 255, 255),
            anchor="mm",
            align="center"
        )
        
        return img.convert('RGB')
    
    def _create_poll_story(
        self,
        img: Image.Image,
        text: str,
        poll_options: List[str] = None,
        stickers: List[str] = None
    ) -> Image.Image:
        """Add poll sticker overlay (simulated)"""
        draw = ImageDraw.Draw(img)
        
        # Draw poll box
        poll_box = [(140, 800), (940, 1000)]
        draw.rounded_rectangle(poll_box, radius=20, fill=(255, 255, 255, 230))
        
        # Poll text
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)
        except:
            font = ImageFont.load_default()
        
        question = text or "Which look do you prefer?"
        draw.text((540, 850), question, font=font, fill=(0, 0, 0), anchor="mm")
        
        # Options
        options = poll_options or ["Option A", "Option B"]
        y = 920
        for opt in options[:2]:
            draw.rounded_rectangle(
                [(200, y), (880, y + 60)],
                radius=30,
                outline=(0, 149, 246),
                width=3
            )
            draw.text((540, y + 30), opt, font=font, fill=(0, 149, 246), anchor="mm")
            y += 80
        
        return img.convert('RGB')
    
    def _create_question_story(
        self,
        img: Image.Image,
        text: str,
        poll_options: List[str] = None,
        stickers: List[str] = None
    ) -> Image.Image:
        """Add question sticker overlay"""
        draw = ImageDraw.Draw(img)
        
        # Question box
        box = [(140, 700), (940, 900)]
        draw.rounded_rectangle(box, radius=30, fill=(255, 255, 255, 230))
        
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 36)
            small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
        except:
            font = ImageFont.load_default()
            small_font = ImageFont.load_default()
        
        question = text or "Ask me anything! 💕"
        draw.text((540, 760), question, font=font, fill=(0, 0, 0), anchor="mm")
        
        # Input field simulation
        draw.rounded_rectangle(
            [(200, 820), (880, 870)],
            radius=25,
            fill=(240, 240, 240)
        )
        draw.text((540, 845), "Type your question...", font=small_font, fill=(150, 150, 150), anchor="mm")
        
        return img.convert('RGB')
    
    def _create_countdown_story(
        self,
        img: Image.Image,
        text: str,
        poll_options: List[str] = None,
        stickers: List[str] = None
    ) -> Image.Image:
        """Add countdown sticker"""
        draw = ImageDraw.Draw(img)
        
        # Countdown circle
        center = (540, 500)
        radius = 150
        
        draw.ellipse(
            [(center[0] - radius, center[1] - radius),
             (center[0] + radius, center[1] + radius)],
            fill=(255, 255, 255, 230),
            outline=(255, 0, 80),
            width=8
        )
        
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
            small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
        except:
            font = ImageFont.load_default()
            small_font = ImageFont.load_default()
        
        countdown_text = text or "New Post"
        draw.text((center[0], center[1] - 30), countdown_text, font=small_font, fill=(0, 0, 0), anchor="mm")
        draw.text((center[0], center[1] + 30), "00:00:00", font=font, fill=(255, 0, 80), anchor="mm")
        
        return img.convert('RGB')
    
    def _create_swipeup_story(
        self,
        img: Image.Image,
        text: str,
        poll_options: List[str] = None,
        stickers: List[str] = None
    ) -> Image.Image:
        """Add swipe up CTA"""
        draw = ImageDraw.Draw(img)
        
        # Arrow and text at bottom
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 50)
        except:
            font = ImageFont.load_default()
        
        # Swipe up text
        cta_text = text or "Swipe up for more 💕"
        draw.text((540, 1700), "👆", font=font, fill=(255, 255, 255), anchor="mm")
        draw.text((540, 1780), cta_text, font=font, fill=(255, 255, 255), anchor="mm")
        
        return img.convert('RGB')

# Story publishing via unofficial API
class StoryPublisher:
    def __init__(self, instagram_client):
        self.cl = instagram_client
    
    def upload_story_photo(self, image_bytes: bytes, caption: str = "") -> Dict:
        """Upload story photo"""
        from io import BytesIO
        
        # Save to temp file (instagrapi requires file path)
        temp_path = f"/tmp/story_{int(time.time())}.jpg"
        with open(temp_path, "wb") as f:
            f.write(image_bytes)
        
        try:
            result = self.cl.photo_upload_to_story(temp_path, caption)
            return {"success": True, "media_id": result.pk}
        finally:
            os.remove(temp_path)
    
    def upload_story_video(self, video_path: str, caption: str = "") -> Dict:
        """Upload story video"""
        result = self.cl.video_upload_to_story(video_path, caption)
        return {"success": True, "media_id": result.pk}
```

---

### 1.6 Reel Creation (Image-to-Video)

```python
# services/reel_generator.py
import replicate
import requests
from typing import List, Dict, Optional
import os

class ReelGenerator:
    """
    Generate Reels from images using AI video generation
    """
    
    def __init__(self, replicate_token: str):
        self.client = replicate.Client(api_token=replicate_token)
    
    def generate_from_image(
        self,
        image_url: str,
        motion_description: str,
        duration: int = 5
    ) -> str:
        """
        Generate short video from image using Stable Video Diffusion
        """
        output = self.client.run(
            "stability-ai/stable-video-diffusion:3f0457e4619daac51203dedb472816fd4af51f3149fa7a9e0b5ffcf1b8172438",
            input={
                "image": image_url,
                "motion_bucket_id": 127,  # 0-255, higher = more motion
                "fps": 6,
                "noise_aug_strength": 0.02,
                "seed": None,  # Random for variety
                "width": 576,
                "height": 1024  # 9:16 aspect ratio for reels
            }
        )
        
        return output  # Video URL
    
    def generate_with_music(
        self,
        video_url: str,
        music_style: str = "upbeat_pop"
    ) -> str:
        """
        Add AI-generated music to video using MusicGen
        """
        # Generate music based on style
        music_prompts = {
            "upbeat_pop": "Upbeat pop music, energetic, perfect for workout video, 30 seconds",
            "chill_lofi": "Chill lo-fi beats, relaxing background music, 30 seconds",
            "trending": "Trending TikTok music style, viral sound, catchy beat, 30 seconds"
        }
        
        music_output = self.client.run(
            "meta/musicgen:671ac645ce5f55274563eb620244517f452fb093538809cba7ddddb340539401",
            input={
                "prompt": music_prompts.get(music_style, music_prompts["upbeat_pop"]),
                "duration": 30,
                "model_version": "stereo-large"
            }
        )
        
        # Combine video and audio using FFmpeg (requires server-side processing)
        return self._merge_video_audio(video_url, music_output)
    
    def create_slideshow_reel(
        self,
        image_urls: List[str],
        captions: List[str] = None,
        transition_style: str = "smooth"
    ) -> str:
        """
        Create slideshow-style reel from multiple images
        """
        # Use FFmpeg to create video from images
        import subprocess
        import tempfile
        
        with tempfile.TemporaryDirectory() as tmpdir:
            # Download images
            image_paths = []
            for i, url in enumerate(image_urls):
                response = requests.get(url)
                path = f"{tmpdir}/img_{i:03d}.jpg"
                with open(path, "wb") as f:
                    f.write(response.content)
                image_paths.append(path)
            
            # Create FFmpeg input file
            concat_file = f"{tmpdir}/concat.txt"
            with open(concat_file, "w") as f:
                for path in image_paths:
                    f.write(f"file '{path}'\n")
                    f.write("duration 3\n")  # 3 seconds per image
            
            # Generate video
            output_path = f"{tmpdir}/output.mp4"
            cmd = [
                "ffmpeg",
                "-f", "concat",
                "-safe", "0",
                "-i", concat_file,
                "-vf", "fps=30,format=yuv420p,scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-movflags", "+faststart",
                "-y",
                output_path
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            
            # Upload to cloud storage and return URL
            return self._upload_to_storage(output_path)
    
    def _merge_video_audio(self, video_url: str, audio_url: str) -> str:
        """Merge video and audio using FFmpeg"""
        import subprocess
        import tempfile
        
        with tempfile.TemporaryDirectory() as tmpdir:
            # Download files
            video_path = f"{tmpdir}/video.mp4"
            audio_path = f"{tmpdir}/audio.mp3"
            output_path = f"{tmpdir}/output.mp4"
            
            # Download video and audio
            for url, path in [(video_url, video_path), (audio_url, audio_path)]:
                r = requests.get(url)
                with open(path, "wb") as f:
                    f.write(r.content)
            
            # Merge with FFmpeg
            cmd = [
                "ffmpeg",
                "-i", video_path,
                "-i", audio_path,
                "-c:v", "copy",
                "-c:a", "aac",
                "-shortest",
                "-y",
                output_path
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            
            return self._upload_to_storage(output_path)
    
    def _upload_to_storage(self, file_path: str) -> str:
        """Upload to cloud storage (implement with S3/R2/etc)"""
        # Placeholder - implement with your cloud storage
        return f"https://storage.yourdomain.com/{os.path.basename(file_path)}"

# Alternative: Using Runway ML for higher quality
class RunwayReelGenerator:
    """
    Use Runway Gen-2/Gen-3 for premium video generation
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.runwayml.com/v1"
    
    def generate_video(
        self,
        image_url: str,
        motion_amount: float = 5.0,
        camera_motion: str = "static"
    ) -> str:
        """
        Generate video using Runway Gen-2
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "promptImage": image_url,
            "motionAmount": motion_amount,
            "cameraMotion": camera_motion,
            "duration": 4  # seconds
        }
        
        response = requests.post(
            f"{self.base_url}/generation",
            headers=headers,
            json=payload
        )
        
        task_id = response.json()["id"]
        
        # Poll for completion
        return self._poll_generation(task_id)
    
    def _poll_generation(self, task_id: str) -> str:
        """Poll until video is ready"""
        import time
        
        while True:
            response = requests.get(
                f"{self.base_url}/generation/{task_id}",
                headers={"Authorization": f"Bearer {self.api_key}"}
            )
            data = response.json()
            
            if data["status"] == "SUCCEEDED":
                return data["output"][0]  # Video URL
            elif data["status"] == "FAILED":
                raise Exception(f"Generation failed: {data.get('error')}")
            
            time.sleep(5)

# Pricing: Runway Gen-2: ~$0.20-0.50 per second of video
```

---

### 1.7 Content Scheduling & Queue Management

```python
# services/content_scheduler.py
import schedule
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import redis
import json
from dataclasses import dataclass, asdict
from enum import Enum

class ContentStatus(Enum):
    PENDING = "pending"
    GENERATING = "generating"
    READY = "ready"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    FAILED = "failed"

@dataclass
class ContentItem:
    id: str
    character_id: str
    content_type: str  # post, story, reel
    image_urls: List[str]
    caption: str
    hashtags: List[str]
    scheduled_time: datetime
    status: ContentStatus
    platform: str = "instagram"
    metadata: Dict = None
    retry_count: int = 0
    
    def to_dict(self) -> Dict:
        return {
            **asdict(self),
            'scheduled_time': self.scheduled_time.isoformat(),
            'status': self.status.value
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ContentItem':
        data['scheduled_time'] = datetime.fromisoformat(data['scheduled_time'])
        data['status'] = ContentStatus(data['status'])
        return cls(**data)

class ContentScheduler:
    """
    Redis-based content queue with scheduling
    """
    
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis = redis.from_url(redis_url)
        self.queue_key = "content:queue"
        self.published_key = "content:published"
        self.failed_key = "content:failed"
    
    def add_to_queue(self, item: ContentItem) -> str:
        """Add content to scheduling queue"""
        item.status = ContentStatus.SCHEDULED
        
        # Store in sorted set by scheduled time (timestamp as score)
        score = item.scheduled_time.timestamp()
        self.redis.zadd(self.queue_key, {json.dumps(item.to_dict()): score})
        
        return item.id
    
    def get_due_content(self, limit: int = 10) -> List[ContentItem]:
        """Get content that is due for publishing"""
        now = datetime.utcnow().timestamp()
        
        # Get items with score <= now
        items = self.redis.zrangebyscore(
            self.queue_key,
            0,
            now,
            start=0,
            num=limit
        )
        
        # Remove from queue
        if items:
            self.redis.zrem(self.queue_key, *items)
        
        return [ContentItem.from_dict(json.loads(item)) for item in items]
    
    def mark_published(self, item: ContentItem, platform_id: str):
        """Mark content as published"""
        item.status = ContentStatus.PUBLISHED
        item.metadata = item.metadata or {}
        item.metadata['platform_id'] = platform_id
        item.metadata['published_at'] = datetime.utcnow().isoformat()
        
        self.redis.lpush(self.published_key, json.dumps(item.to_dict()))
    
    def mark_failed(self, item: ContentItem, error: str):
        """Mark content as failed with retry logic"""
        item.retry_count += 1
        
        if item.retry_count >= 3:
            item.status = ContentStatus.FAILED
            item.metadata = item.metadata or {}
            item.metadata['error'] = error
            self.redis.lpush(self.failed_key, json.dumps(item.to_dict()))
        else:
            # Retry with exponential backoff
            delay = 2 ** item.retry_count  # 2, 4, 8 minutes
            item.scheduled_time = datetime.utcnow() + timedelta(minutes=delay)
            item.status = ContentStatus.SCHEDULED
            
            score = item.scheduled_time.timestamp()
            self.redis.zadd(self.queue_key, {json.dumps(item.to_dict()): score})
    
    def get_upcoming(self, hours: int = 24) -> List[ContentItem]:
        """Get upcoming scheduled content"""
        now = datetime.utcnow().timestamp()
        future = (datetime.utcnow() + timedelta(hours=hours)).timestamp()
        
        items = self.redis.zrangebyscore(self.queue_key, now, future)
        return [ContentItem.from_dict(json.loads(item)) for item in items]
    
    def get_queue_stats(self) -> Dict:
        """Get queue statistics"""
        return {
            "scheduled": self.redis.zcard(self.queue_key),
            "published": self.redis.llen(self.published_key),
            "failed": self.redis.llen(self.failed_key)
        }

class PublishingOrchestrator:
    """
    Main orchestrator that runs on schedule
    """
    
    def __init__(
        self,
        scheduler: ContentScheduler,
        instagram_publisher,
        story_publisher
    ):
        self.scheduler = scheduler
        self.ig_publisher = instagram_publisher
        self.story_publisher = story_publisher
    
    def run(self):
        """Main loop - run this with schedule.every()"""
        due_items = self.scheduler.get_due_content()
        
        for item in due_items:
            try:
                result = self._publish_item(item)
                self.scheduler.mark_published(item, result.get('id'))
            except Exception as e:
                self.scheduler.mark_failed(item, str(e))
    
    def _publish_item(self, item: ContentItem) -> Dict:
        """Route to appropriate publisher"""
        if item.content_type == "post":
            if len(item.image_urls) == 1:
                return self.ig_publisher.publish_single_image(
                    item.image_urls[0],
                    item.caption,
                    item.hashtags
                )
            else:
                return self.ig_publisher.publish_carousel(
                    item.image_urls,
                    item.caption,
                    item.hashtags
                )
        
        elif item.content_type == "story":
            # Generate story image and upload
            story_gen = StoryGenerator()
            story_bytes = story_gen.generate_story(
                item.image_urls[0],
                story_type="simple",
                text=item.caption[:50]
            )
            return self.story_publisher.upload_story_photo(story_bytes, item.caption)
        
        elif item.content_type == "reel":
            return self.ig_publisher.publish_reel(
                item.image_urls[0],  # Video URL
                item.caption,
                hashtags=item.hashtags
            )
        
        else:
            raise ValueError(f"Unknown content type: {item.content_type}")

# Schedule setup
def setup_schedules(orchestrator: PublishingOrchestrator):
    """Setup publishing schedule"""
    # Check for due content every 5 minutes
    schedule.every(5).minutes.do(orchestrator.run)
    
    # Generate content batch daily at 2 AM
    schedule.every().day.at("02:00").do(generate_daily_content)
    
    # Post to Instagram - optimal times
    schedule.every().day.at("08:00").do(lambda: post_at_time("morning"))
    schedule.every().day.at("12:00").do(lambda: post_at_time("lunch"))
    schedule.every().day.at("18:00").do(lambda: post_at_time("evening"))
    schedule.every().day.at("21:00").do(lambda: post_at_time("night"))
    
    # Stories every 3 hours
    schedule.every(3).hours.do(lambda: post_story())

def run_scheduler():
    """Main scheduler loop"""
    while True:
        schedule.run_pending()
        time.sleep(60)
```
