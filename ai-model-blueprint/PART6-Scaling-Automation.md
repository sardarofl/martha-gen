## PART 6: SCALING AUTOMATION

### 6.1 Multi-Character Management System

```python
# services/character_manager.py
from typing import List, Dict, Optional
from dataclasses import dataclass
import asyncio
from datetime import datetime, timedelta
import random

@dataclass
class Character:
    id: str
    name: str
    username: str
    age: int
    niche: str
    personality_profile: Dict
    posting_schedule: Dict
    content_style: Dict
    is_active: bool
    priority: int  # 1-10, higher = more resources
    target_audience: Dict

class MultiCharacterOrchestrator:
    """
    Manage multiple AI characters from single infrastructure
    """
    
    def __init__(self, db, redis_client, content_generator):
        self.db = db
        self.redis = redis_client
        self.content_gen = content_generator
        self.characters = {}
        self.resource_pool = ResourcePool()
    
    async def load_characters(self) -> List[Character]:
        """Load all active characters"""
        query = "SELECT * FROM characters WHERE is_active = true"
        results = await self.db.fetch(query)
        
        for row in results:
            char = Character(
                id=row['id'],
                name=row['name'],
                username=row['username'],
                age=row['age'],
                niche=row['niche'],
                personality_profile=row['personality_config'],
                posting_schedule=row['posting_schedule'],
                content_style=row['content_style'],
                is_active=row['is_active'],
                priority=row['priority'],
                target_audience=row['target_audience']
            )
            self.characters[char.id] = char
        
        return list(self.characters.values())
    
    async def generate_daily_content_batch(self, date: datetime):
        """
        Generate content for all characters for a specific day
        Uses priority-based resource allocation
        """
        characters = await self.load_characters()
        
        # Sort by priority
        sorted_chars = sorted(characters, key=lambda x: x.priority, reverse=True)
        
        # Allocate resources based on priority
        resource_allocation = self._allocate_resources(sorted_chars)
        
        # Generate content in parallel with resource limits
        tasks = []
        for char in sorted_chars:
            allocation = resource_allocation[char.id]
            
            task = self._generate_character_content(
                character=char,
                date=date,
                image_count=allocation['images'],
                quality_tier=allocation['quality'],
                post_count=allocation['posts']
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return {
            "date": date.isoformat(),
            "characters": len(sorted_chars),
            "total_content": sum(r.get('posts_generated', 0) for r in results if isinstance(r, dict)),
            "results": results
        }
    
    def _allocate_resources(self, characters: List[Character]) -> Dict:
        """
        Allocate API/compute resources based on priority and performance
        """
        total_priority = sum(c.priority for c in characters)
        budget = {
            "images_per_day": 300,
            "premium_images": 50,
            "video_generations": 30
        }
        
        allocations = {}
        
        for char in characters:
            # Calculate share based on priority
            share = char.priority / total_priority
            
            # Get performance metrics
            performance = self._get_character_performance(char.id)
            
            # Adjust allocation based on performance
            if performance.get('engagement_rate', 0) > 0.05:
                share *= 1.2  # Boost high performers
            
            allocations[char.id] = {
                'posts': int(char.posting_schedule.get('daily_posts', 3)),
                'images': int(budget['images_per_day'] * share),
                'quality': 'premium' if share > 0.3 else 'standard',
                'videos': int(budget['video_generations'] * share)
            }
        
        return allocations
    
    def _get_character_performance(self, character_id: str) -> Dict:
        """Get character performance metrics from database"""
        # Query analytics_daily for recent performance
        return {
            'engagement_rate': 0.045,
            'follower_growth': 150,
            'revenue': 500
        }
    
    async def _generate_character_content(
        self,
        character: Character,
        date: datetime,
        image_count: int,
        quality_tier: str,
        post_count: int
    ) -> Dict:
        """Generate content for a single character"""
        
        content_ideas = await self._generate_content_ideas(
            character, 
            post_count
        )
        
        generated = []
        
        for idea in content_ideas:
            try:
                # Generate images
                images = await self.content_gen.generate_images(
                    character=character,
                    prompt=idea['image_prompt'],
                    count=3,
                    quality=quality_tier
                )
                
                # Generate caption
                caption = await self.content_gen.generate_caption(
                    character=character,
                    context=idea['context'],
                    tone=idea['tone']
                )
                
                # Store content
                content_id = await self._store_content(
                    character_id=character.id,
                    images=images,
                    caption=caption,
                    scheduled_time=self._calculate_post_time(character, date)
                )
                
                generated.append({
                    'content_id': content_id,
                    'type': idea['type'],
                    'scheduled': self._calculate_post_time(character, date)
                })
                
            except Exception as e:
                print(f"Error generating content for {character.name}: {e}")
                continue
        
        return {
            'character_id': character.id,
            'character_name': character.name,
            'posts_generated': len(generated),
            'content': generated
        }
    
    async def _generate_content_ideas(
        self, 
        character: Character, 
        count: int
    ) -> List[Dict]:
        """
        Generate content ideas using AI
        """
        prompt = f"""
        Generate {count} Instagram post ideas for {character.name}.
        
        Character profile:
        - Niche: {character.niche}
        - Style: {character.content_style.get('description', '')}
        - Personality: {', '.join(character.personality_profile.get('traits', []))}
        
        For each idea, provide:
        1. Image prompt (detailed description for AI image generation)
        2. Context (what's happening in the photo)
        3. Post type (selfie, lifestyle, workout, etc)
        4. Tone (playful, motivational, etc)
        
        Return as JSON array.
        """
        
        response = await self.ai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        
        return json.loads(response.choices[0].message.content).get('ideas', [])
    
    def _calculate_post_time(self, character: Character, date: datetime) -> datetime:
        """Calculate optimal posting time for character"""
        schedule = character.posting_schedule
        times = schedule.get('optimal_times', ['08:00', '12:00', '18:00', '21:00'])
        
        # Pick random time from optimal times
        time_str = random.choice(times)
        hour, minute = map(int, time_str.split(':'))
        
        post_time = date.replace(hour=hour, minute=minute, second=0)
        
        return post_time
    
    async def _store_content(
        self,
        character_id: str,
        images: List[str],
        caption: Dict,
        scheduled_time: datetime
    ) -> str:
        """Store generated content in database"""
        query = """
        INSERT INTO generated_content 
        (character_id, image_urls, caption, hashtags, scheduled_for, status)
        VALUES ($1, $2, $3, $4, $5, 'ready')
        RETURNING id
        """
        
        result = await self.db.fetchrow(
            query,
            character_id,
            images,
            caption['caption'],
            caption['hashtags'],
            scheduled_time
        )
        
        return str(result['id'])

class ResourcePool:
    """
    Manage API rate limits and resource allocation across characters
    """
    
    def __init__(self):
        self.limits = {
            'replicate': {'requests_per_minute': 30, 'current': 0},
            'openai': {'requests_per_minute': 60, 'current': 0},
            'anthropic': {'requests_per_minute': 50, 'current': 0},
            'instagram': {'posts_per_hour': 5, 'current': 0}
        }
        self.locks = {service: asyncio.Lock() for service in self.limits}
    
    async def acquire(self, service: str, count: int = 1):
        """Acquire resource slot with rate limiting"""
        async with self.locks[service]:
            limit = self.limits[service]
            
            # Wait if at limit
            while limit['current'] + count > limit['requests_per_minute']:
                await asyncio.sleep(1)
                # Reset counter every minute
                limit['current'] = max(0, limit['current'] - 1)
            
            limit['current'] += count
    
    def release(self, service: str, count: int = 1):
        """Release resource slot"""
        self.limits[service]['current'] = max(
            0, 
            self.limits[service]['current'] - count
        )
```

### 6.2 Content Variation System

```python
# services/content_spinner.py
from typing import List, Dict, Optional
import random
from anthropic import Anthropic

class ContentSpinner:
    """
    Generate variations of content to avoid repetition
    """
    
    def __init__(self, ai_client):
        self.ai = ai_client
        
        self.style_variations = {
            'caption_starters': [
                "Just", "Currently", "Today's vibe", "Mood:", "POV:",
                "When", "Me:", "Life lately", "Current situation"
            ],
            'emoji_styles': [
                ['✨', '💕', '🥰', '💫'],  # Dreamy
                ['💪', '🔥', '⚡', '💯'],  # Energetic
                ['🌸', '🦋', '🌺', '💐'],  # Feminine
                ['😎', '🌴', '☀️', '🏖️'],  # Chill
            ],
            'cta_variations': [
                "Double tap if you agree!",
                "Comment 💕 if you love this!",
                "Tag someone who needs to see this!",
                "Save this for later! 📌",
                "Follow for more!",
                "Drop a ❤️ in the comments!",
                "Share with your bestie!",
                "What do you think? 👇"
            ]
        }
    
    async def spin_caption(
        self, 
        original_caption: str,
        style: str = "similar"
    ) -> List[str]:
        """
        Generate caption variations
        """
        prompt = f"""
        Create 5 variations of this Instagram caption:
        
        Original: "{original_caption}"
        
        Requirements:
        - Maintain the same core message and tone
        - Use different sentence structures
        - Vary emoji usage slightly
        - Keep under 150 words
        - Each variation should feel fresh but authentic
        - Style: {style}
        
        Return as JSON array of strings.
        """
        
        response = await self.ai.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )
        
        content = response.content[0].text
        
        try:
            variations = json.loads(content)
            return variations
        except:
            # Fallback to simple variations
            return self._simple_caption_spin(original_caption)
    
    def _simple_caption_spin(self, caption: str) -> List[str]:
        """Simple rule-based caption spinning"""
        variations = []
        
        # Remove existing emojis
        import re
        text_only = re.sub(r'[^\w\s.,!?]', '', caption)
        
        # Generate variations
        for i in range(5):
            # Add different starter
            starter = random.choice(self.style_variations['caption_starters'])
            
            # Add different emojis
            emoji_set = random.choice(self.style_variations['emoji_styles'])
            emojis = ' '.join(random.sample(emoji_set, 2))
            
            # Add different CTA
            cta = random.choice(self.style_variations['cta_variations'])
            
            variation = f"{starter}: {text_only} {emojis}\n\n{cta}"
            variations.append(variation)
        
        return variations
    
    async def spin_hashtags(
        self, 
        original_hashtags: List[str],
        niche: str
    ) -> List[List[str]]:
        """
        Generate hashtag variations while maintaining reach
        """
        # Keep core hashtags (high relevance)
        core = original_hashtags[:5]
        
        # Generate alternatives for others
        alternatives = await self._find_hashtag_alternatives(
            original_hashtags[5:],
            niche
        )
        
        # Create 3 variations
        variations = []
        for i in range(3):
            variation = core + random.sample(alternatives, min(10, len(alternatives)))
            variations.append(variation)
        
        return variations
    
    async def _find_hashtag_alternatives(
        self, 
        hashtags: List[str],
        niche: str
    ) -> List[str]:
        """Find similar hashtags"""
        # This would ideally use a hashtag API
        # For now, use predefined alternatives
        
        hashtag_groups = {
            'fitness': [
                '#fitness', '#gym', '#workout', '#fitnessmotivation',
                '#fitfam', '#gymlife', '#training', '#fitgirl',
                '#healthylifestyle', '#fitnessjourney', '#gymmotivation'
            ],
            'lifestyle': [
                '#lifestyle', '#lifestyleblogger', '#dailylife', '#lifegoals',
                '#liveauthentic', '#thatsdarling', '#visualsoflife'
            ],
            'fashion': [
                '#fashion', '#fashionista', '#style', '#ootd',
                '#fashionblogger', '#instafashion', '#fashionstyle'
            ]
        }
        
        return hashtag_groups.get(niche, hashtags)
    
    def create_content_matrix(
        self,
        base_concepts: List[str],
        variations_per_concept: int = 5
    ) -> List[Dict]:
        """
        Create a content matrix for long-term planning
        """
        matrix = []
        
        for concept in base_concepts:
            for i in range(variations_per_concept):
                matrix.append({
                    'concept': concept,
                    'variation': i + 1,
                    'outfit': self._random_outfit(concept),
                    'location': self._random_location(concept),
                    'time_of_day': self._random_time(),
                    'angle': self._random_angle(),
                    'mood': self._random_mood()
                })
        
        return matrix
    
    def _random_outfit(self, concept: str) -> str:
        outfits = {
            'fitness': ['sports bra and leggings', 'gym shorts and tank', 'yoga outfit', 'athletic wear'],
            'casual': ['jeans and t-shirt', 'sundress', 'casual chic', 'loungewear'],
            'glam': ['evening dress', 'cocktail attire', 'designer outfit', 'luxury brands']
        }
        return random.choice(outfits.get(concept, outfits['casual']))
    
    def _random_location(self, concept: str) -> str:
        locations = {
            'fitness': ['gym', 'home gym', 'outdoor park', 'yoga studio'],
            'lifestyle': ['coffee shop', 'city street', 'rooftop', 'beach'],
            'travel': ['hotel room', 'beach', 'mountain', 'city landmark']
        }
        return random.choice(locations.get(concept, locations['lifestyle']))
    
    def _random_time(self) -> str:
        return random.choice(['morning', 'golden hour', 'afternoon', 'evening', 'night'])
    
    def _random_angle(self) -> str:
        return random.choice(['mirror selfie', 'candid shot', 'posed photo', 'action shot'])
    
    def _random_mood(self) -> str:
        return random.choice(['confident', 'playful', 'serene', 'energetic', 'mysterious'])
```

### 6.3 Trend Detection & Jumping

```python
# services/trend_detector.py
from typing import List, Dict, Optional
import requests
from datetime import datetime, timedelta

class TrendDetector:
    """
    Detect and jump on trending topics/hashtags
    """
    
    def __init__(self, rapidapi_key: str):
        self.rapidapi_key = rapidapi_key
        self.twitter_trends_url = "https://twitter-trends5.p.rapidapi.com/twitter/request.php"
        self.instagram_trends_url = "https://instagram-scraper-api2.p.rapidapi.com/v1/trending"
    
    async def get_trending_hashtags(
        self, 
        niche: str,
        location: str = "Global"
    ) -> List[Dict]:
        """
        Fetch trending hashtags relevant to niche
        """
        # Fetch from multiple sources
        twitter_trends = await self._get_twitter_trends(location)
        instagram_trends = await self._get_instagram_trends()
        tiktok_trends = await self._get_tiktok_trends()
        
        # Filter by niche relevance
        relevant_trends = self._filter_by_niche(
            twitter_trends + instagram_trends + tiktok_trends,
            niche
        )
        
        # Score and rank
        scored_trends = self._score_trends(relevant_trends, niche)
        
        return sorted(scored_trends, key=lambda x: x['score'], reverse=True)[:10]
    
    async def _get_twitter_trends(self, location: str) -> List[Dict]:
        """Fetch Twitter trending topics"""
        headers = {
            "X-RapidAPI-Key": self.rapidapi_key,
            "X-RapidAPI-Host": "twitter-trends5.p.rapidapi.com"
        }
        
        response = requests.get(
            self.twitter_trends_url,
            headers=headers,
            params={"woeid": "1"}  # 1 = Global
        )
        
        if response.status_code == 200:
            data = response.json()
            return [
                {
                    'hashtag': trend.get('name', ''),
                    'volume': trend.get('tweet_volume', 0),
                    'source': 'twitter',
                    'detected_at': datetime.utcnow()
                }
                for trend in data.get('trends', [])
            ]
        
        return []
    
    async def _get_instagram_trends(self) -> List[Dict]:
        """Fetch Instagram trending hashtags"""
        # Would use Instagram API or scraping
        # Placeholder implementation
        return []
    
    async def _get_tiktok_trends(self) -> List[Dict]:
        """Fetch TikTok trending sounds/hashtags"""
        # Would use TikTok API
        return []
    
    def _filter_by_niche(
        self, 
        trends: List[Dict], 
        niche: str
    ) -> List[Dict]:
        """Filter trends by niche relevance"""
        niche_keywords = {
            'fitness': ['fitness', 'gym', 'workout', 'health', 'fit', 'training', 'muscle'],
            'lifestyle': ['life', 'living', 'daily', 'routine', 'style', 'vibe'],
            'fashion': ['fashion', 'style', 'outfit', 'ootd', 'look', 'wear'],
            'beauty': ['beauty', 'makeup', 'skincare', 'hair', 'glam']
        }
        
        keywords = niche_keywords.get(niche, [])
        
        relevant = []
        for trend in trends:
            hashtag_lower = trend['hashtag'].lower()
            if any(keyword in hashtag_lower for keyword in keywords):
                trend['relevance'] = 'high'
                relevant.append(trend)
            elif trend.get('volume', 0) > 100000:
                # Include viral trends regardless
                trend['relevance'] = 'viral'
                relevant.append(trend)
        
        return relevant
    
    def _score_trends(
        self, 
        trends: List[Dict], 
        niche: str
    ) -> List[Dict]:
        """Score trends for priority"""
        for trend in trends:
            score = 0
            
            # Volume score
            volume = trend.get('volume', 0)
            if volume > 1000000:
                score += 50
            elif volume > 100000:
                score += 30
            elif volume > 10000:
                score += 10
            
            # Relevance score
            if trend.get('relevance') == 'high':
                score += 40
            elif trend.get('relevance') == 'viral':
                score += 20
            
            # Recency score
            hours_old = (datetime.utcnow() - trend['detected_at']).total_seconds() / 3600
            if hours_old < 6:
                score += 30
            elif hours_old < 24:
                score += 20
            elif hours_old < 48:
                score += 10
            
            trend['score'] = score
        
        return trends
    
    async def generate_trend_content(
        self,
        character: Dict,
        trend: Dict
    ) -> Dict:
        """
        Generate content that jumps on a trend
        """
        prompt = f"""
        Create Instagram content that leverages this trending hashtag: {trend['hashtag']}
        
        Character: {character['name']} ({character['niche']})
        
        Generate:
        1. Image concept that ties the trend to the character's niche
        2. Caption that naturally incorporates the trend
        3. Additional relevant hashtags
        
        Keep it authentic - don't force it if the trend doesn't fit naturally.
        
        Return as JSON.
        """
        
        # Use AI to generate trend-based content
        response = await self.ai.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        
        return json.loads(response.choices[0].message.content)
    
    async def schedule_trend_content(
        self,
        character_id: str,
        trend_content: Dict,
        priority: str = "high"
    ):
        """
        Schedule trend content with high priority
        """
        # Trends need to be posted quickly
        if priority == "high":
            scheduled_time = datetime.utcnow() + timedelta(hours=2)
        else:
            scheduled_time = datetime.utcnow() + timedelta(hours=6)
        
        # Insert into queue with high priority
        await self.db.execute(
            """
            INSERT INTO posting_queue 
            (character_id, content_type, scheduled_for, priority, metadata)
            VALUES ($1, 'trend_post', $2, 10, $3)
            """,
            character_id,
            scheduled_time,
            json.dumps(trend_content)
        )
```

### 6.4 Viral Hook Generator

```python
# services/viral_hooks.py
from typing import List, Dict
import random

class ViralHookGenerator:
    """
    Generate viral hooks using proven formulas
    """
    
    def __init__(self, ai_client):
        self.ai = ai_client
        
        self.hook_templates = {
            'pov': [
                "POV: You {action} and {result}",
                "POV: You're the girl who {description}",
                "POV: Everyone's {reaction} but you're {action}"
            ],
            'curiosity_gap': [
                "The one thing nobody tells you about {topic}...",
                "Why I stopped {common_action} and started {new_action}",
                "I thought {belief} until I {revelation}",
                "Things I wish I knew before {milestone}"
            ],
            'controversy': [
                "Unpopular opinion: {controversial_take}",
                "Hot take: {opinion}",
                "Why {popular_thing} is actually {opposite}"
            ],
            'storytelling': [
                "So this happened...",
                "Nobody talks about this but...",
                "Story time: How I {achievement}",
                "The day everything changed..."
            ],
            'listicle': [
                "5 things that {result}",
                "3 secrets to {goal}",
                "7 signs you're {description}",
                "Things that {category} always do"
            ],
            'challenge': [
                "Trying {trend} for 30 days",
                "Can I {challenge}? Day {number}",
                "{Action} until {goal}",
                "I bet you can't {challenge}"
            ],
            'transformation': [
                "Before vs After: {journey}",
                "How I went from {before} to {after}",
                "My {timeframe} transformation",
                "{Number} {unit} progress"
            ]
        }
    
    async def generate_viral_caption(
        self,
        character: Dict,
        content_type: str,
        niche: str
    ) -> Dict:
        """
        Generate caption with viral hook
        """
        # Select appropriate hook type
        hook_type = self._select_hook_type(content_type, niche)
        
        # Generate using AI
        prompt = f"""
        Create a viral Instagram caption for {character['name']}.
        
        Hook type: {hook_type}
        Content type: {content_type}
        Niche: {niche}
        
        Requirements:
        - Start with a powerful hook using the {hook_type} format
        - Keep total caption under 150 words
        - Include emotional trigger
        - End with clear CTA
        - Use 2-3 relevant emojis
        
        Proven viral elements:
        - Relatability
        - Aspiration
        - Controversy (mild)
        - Curiosity
        - Transformation
        
        Return as JSON with: hook, body, cta, emojis
        """
        
        response = await self.ai.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        
        return json.loads(response.choices[0].message.content)
    
    def _select_hook_type(self, content_type: str, niche: str) -> str:
        """Select appropriate hook type for content"""
        mapping = {
            'workout': ['transformation', 'challenge', 'listicle'],
            'selfie': ['pov', 'storytelling', 'curiosity_gap'],
            'lifestyle': ['storytelling', 'controversy', 'curiosity_gap'],
            'before_after': ['transformation'],
            'tutorial': ['listicle', 'curiosity_gap']
        }
        
        options = mapping.get(content_type, ['storytelling', 'pov'])
        return random.choice(options)
    
    def apply_hook_template(
        self,
        template: str,
        context: Dict
    ) -> str:
        """Fill in hook template with context"""
        # Simple template filling
        filled = template
        for key, value in context.items():
            filled = filled.replace(f"{{{key}}}", str(value))
        return filled
    
    def analyze_viral_potential(self, caption: str) -> Dict:
        """
        Analyze caption's viral potential
        """
        score = 0
        factors = []
        
        # Check for viral elements
        viral_elements = {
            'curiosity_gap': ['nobody tells you', 'secret', 'truth', 'wish I knew'],
            'emotional': ['love', 'hate', 'amazing', 'shocked', 'cry', 'happy'],
            'urgency': ['now', 'today', 'right now', 'immediately'],
            'social_proof': ['everyone', 'nobody', 'all', 'most people'],
            'numbers': ['5', '7', '10', 'day', 'week']
        }
        
        caption_lower = caption.lower()
        
        for element, keywords in viral_elements.items():
            if any(kw in caption_lower for kw in keywords):
                score += 20
                factors.append(element)
        
        # Check length (sweet spot: 50-150 words)
        word_count = len(caption.split())
        if 50 <= word_count <= 150:
            score += 10
            factors.append('optimal_length')
        
        # Check for emojis
        if any(ord(char) > 10000 for char in caption):
            score += 10
            factors.append('emojis')
        
        # Check for question (engagement)
        if '?' in caption:
            score += 15
            factors.append('question')
        
        return {
            'score': min(score, 100),
            'factors': factors,
            'recommendation': 'high_potential' if score > 60 else 'moderate' if score > 40 else 'low'
        }
```

### 6.5 Automated Collaboration System

```python
# services/collaboration_finder.py
from typing import List, Dict, Optional
import requests

class CollaborationFinder:
    """
    Find and reach out to other AI accounts for cross-promotion
    """
    
    def __init__(self, db, ai_client):
        self.db = db
        self.ai = ai_client
    
    async def find_collaboration_candidates(
        self,
        character_id: str,
        min_followers: int = 5000,
        max_followers: int = 500000
    ) -> List[Dict]:
        """
        Find accounts suitable for collaboration
        """
        character = await self._get_character(character_id)
        
        # Search for accounts in similar niche
        candidates = await self._search_similar_accounts(
            niche=character['niche'],
            follower_range=(min_followers, max_followers)
        )
        
        # Score candidates
        scored = []
        for candidate in candidates:
            score = await self._score_collaboration_fit(character, candidate)
            if score > 60:
                scored.append({
                    **candidate,
                    'collab_score': score
                })
        
        return sorted(scored, key=lambda x: x['collab_score'], reverse=True)
    
    async def _search_similar_accounts(
        self,
        niche: str,
        follower_range: tuple
    ) -> List[Dict]:
        """Search for similar accounts"""
        # Use Instagram API or scraping
        # Search by hashtags, locations, etc.
        
        hashtags_to_search = {
            'fitness': ['#fitnessmodel', '#fitgirl', '#gymmotivation'],
            'lifestyle': ['#lifestyleinfluencer', '#contentcreator'],
            'fashion': ['#fashionmodel', '#fashioninfluencer']
        }
        
        # Placeholder - would implement actual search
        return []
    
    async def _score_collaboration_fit(
        self,
        character: Dict,
        candidate: Dict
    ) -> int:
        """Score how good a fit the candidate is for collaboration"""
        score = 0
        
        # Similar follower count (avoid huge disparities)
        char_followers = character.get('follower_count', 0)
        cand_followers = candidate.get('follower_count', 0)
        
        ratio = max(char_followers, cand_followers) / min(char_followers, cand_followers)
        if ratio < 2:
            score += 30
        elif ratio < 5:
            score += 15
        
        # Similar engagement rate
        char_eng = character.get('engagement_rate', 0)
        cand_eng = candidate.get('engagement_rate', 0)
        
        if abs(char_eng - cand_eng) < 0.02:
            score += 20
        
        # Complementary niches
        if candidate.get('niche') == character.get('niche'):
            score += 25
        
        # Activity level
        if candidate.get('posts_per_week', 0) >= 3:
            score += 15
        
        # Audience overlap (not too much)
        overlap = await self._estimate_audience_overlap(character, candidate)
        if 0.2 < overlap < 0.5:  # Some overlap but not complete
            score += 10
        
        return score
    
    async def _estimate_audience_overlap(
        self,
        char1: Dict,
        char2: Dict
    ) -> float:
        """Estimate audience overlap between two accounts"""
        # Would analyze mutual followers, engagement patterns
        # Placeholder
        return 0.3
    
    async def create_collaboration_proposal(
        self,
        character: Dict,
        candidate: Dict,
        collab_type: str = "shoutout"
    ) -> str:
        """
        Generate collaboration proposal message
        """
        prompt = f"""
        Write a collaboration proposal DM from {character['name']} to {candidate['username']}.
        
        Type: {collab_type}
        
        Character details:
        - Niche: {character['niche']}
        - Followers: {character.get('follower_count', 'N/A')}
        - Engagement: {character.get('engagement_rate', 'N/A')}
        
        Candidate details:
        - Username: {candidate['username']}
        - Niche: {candidate.get('niche')}
        - Followers: {candidate.get('follower_count')}
        
        Message requirements:
        - Friendly and professional
        - Acknowledge their content/brand
        - Propose mutual benefit (shoutout exchange, joint content, etc)
        - Keep under 300 characters
        - Include clear next step
        
        Return just the message text.
        """
        
        response = await self.ai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )
        
        return response.choices[0].message.content
    
    async def send_collaboration_dm(
        self,
        character_id: str,
        candidate_username: str,
        message: str
    ) -> Dict:
        """
        Send collaboration DM
        """
        # Use Instagram API to send DM
        # Log in collaboration_requests table
        
        await self.db.execute(
            """
            INSERT INTO collaboration_requests
            (character_id, target_username, message, status, sent_at)
            VALUES ($1, $2, $3, 'sent', NOW())
            """,
            character_id,
            candidate_username,
            message
        )
        
        return {
            'status': 'sent',
            'target': candidate_username,
            'message': message
        }
    
    async def track_collaboration_responses(self):
        """
        Monitor DMs for collaboration responses
        """
        # Check Instagram DMs
        # Update collaboration_requests table
        # Notify when response received
        pass
```

### 6.6 Performance Optimization Dashboard

```python
# services/performance_optimizer.py
from typing import Dict, List
from datetime import datetime, timedelta

class PerformanceOptimizer:
    """
    Analyze performance and optimize content strategy
    """
    
    def __init__(self, db):
        self.db = db
    
    async def analyze_character_performance(
        self,
        character_id: str,
        timeframe_days: int = 30
    ) -> Dict:
        """
        Comprehensive performance analysis
        """
        start_date = datetime.utcnow() - timedelta(days=timeframe_days)
        
        # Fetch analytics
        analytics = await self.db.fetch(
            """
            SELECT 
                DATE(collected_at) as date,
                SUM(likes) as total_likes,
                SUM(comments) as total_comments,
                SUM(shares) as total_shares,
                SUM(saves) as total_saves,
                SUM(reach) as total_reach,
                COUNT(*) as posts_count,
                AVG(engagement_rate) as avg_engagement
            FROM analytics_posts
            WHERE character_id = $1 
            AND collected_at >= $2
            GROUP BY DATE(collected_at)
            ORDER BY date
            """,
            character_id,
            start_date
        )
        
        # Calculate metrics
        metrics = {
            'total_engagement': sum(row['total_likes'] + row['total_comments'] for row in analytics),
            'avg_engagement_rate': sum(row['avg_engagement'] for row in analytics) / len(analytics) if analytics else 0,
            'total_reach': sum(row['total_reach'] for row in analytics),
            'posts_count': sum(row['posts_count'] for row in analytics),
            'growth_trend': self._calculate_trend([row['total_reach'] for row in analytics])
        }
        
        # Identify best performing content
        best_content = await self._identify_top_content(character_id, start_date)
        
        # Generate recommendations
        recommendations = await self._generate_recommendations(
            character_id,
            metrics,
            best_content
        )
        
        return {
            'timeframe': f'Last {timeframe_days} days',
            'metrics': metrics,
            'best_content': best_content,
            'recommendations': recommendations,
            'optimal_times': await self._calculate_optimal_times(character_id),
            'hashtag_performance': await self._analyze_hashtag_performance(character_id)
        }
    
    def _calculate_trend(self, values: List[float]) -> str:
        """Calculate if trend is up, down, or stable"""
        if not values or len(values) < 2:
            return "insufficient_data"
        
        first_half = sum(values[:len(values)//2]) / (len(values)//2)
        second_half = sum(values[len(values)//2:]) / (len(values) - len(values)//2)
        
        change = ((second_half - first_half) / first_half) * 100 if first_half > 0 else 0
        
        if change > 10:
            return "growing"
        elif change < -10:
            return "declining"
        else:
            return "stable"
    
    async def _identify_top_content(
        self,
        character_id: str,
        start_date: datetime
    ) -> List[Dict]:
        """Identify top performing posts"""
        top_posts = await self.db.fetch(
            """
            SELECT 
                c.id,
                c.caption,
                c.hashtags,
                c.content_type,
                a.likes,
                a.comments,
                a.saves,
                a.engagement_rate
            FROM generated_content c
            JOIN analytics_posts a ON c.id = a.content_id
            WHERE c.character_id = $1 
            AND a.collected_at >= $2
            ORDER BY a.engagement_rate DESC
            LIMIT 10
            """,
            character_id,
            start_date
        )
        
        return [dict(row) for row in top_posts]
    
    async def _generate_recommendations(
        self,
        character_id: str,
        metrics: Dict,
        best_content: List[Dict]
    ) -> List[str]:
        """Generate optimization recommendations"""
        recommendations = []
        
        # Engagement rate recommendations
        if metrics['avg_engagement_rate'] < 0.03:
            recommendations.append("Engagement rate is below average. Try more interactive content (polls, questions).")
        
        # Posting frequency
        if metrics['posts_count'] < 20:
            recommendations.append("Increase posting frequency to 3-4 times per week for better reach.")
        
        # Content type recommendations
        content_types = {}
        for post in best_content:
            ctype = post.get('content_type', 'post')
            content_types[ctype] = content_types.get(ctype, 0) + 1
        
        if content_types:
            best_type = max(content_types, key=content_types.get)
            recommendations.append(f"Focus more on {best_type} content - it's performing best.")
        
        # Growth trend
        if metrics.get('growth_trend') == 'declining':
            recommendations.append("Growth is declining. Consider new content themes or collaborations.")
        
        return recommendations
    
    async def _calculate_optimal_times(self, character_id: str) -> List[str]:
        """Calculate optimal posting times based on historical data"""
        results = await self.db.fetch(
            """
            SELECT 
                EXTRACT(HOUR FROM published_at) as hour,
                AVG(a.engagement_rate) as avg_engagement
            FROM posting_queue pq
            JOIN analytics_posts a ON pq.content_id = a.content_id
            WHERE pq.character_id = $1 
            AND pq.status = 'published'
            AND pq.published_at >= NOW() - INTERVAL '30 days'
            GROUP BY EXTRACT(HOUR FROM published_at)
            ORDER BY avg_engagement DESC
            LIMIT 4
            """,
            character_id
        )
        
        optimal_hours = [f"{int(row['hour']):02d}:00" for row in results]
        
        return optimal_hours if optimal_hours else ["08:00", "12:00", "18:00", "21:00"]
    
    async def _analyze_hashtag_performance(self, character_id: str) -> Dict:
        """Analyze which hashtags perform best"""
        # This would be more complex in reality
        # Would track individual hashtag performance
        
        return {
            "best_hashtags": ["#fitness", "#lifestyle", "#motivation"],
            "avg_reach_increase": 15.5,
            "recommendation": "Use mix of popular and niche hashtags"
        }
    
    async def auto_adjust_strategy(self, character_id: str):
        """
        Automatically adjust content strategy based on performance
        """
        analysis = await self.analyze_character_performance(character_id)
        
        adjustments = []
        
        # Adjust posting times
        optimal_times = analysis['optimal_times']
        await self.db.execute(
            """
            UPDATE characters
            SET posting_schedule = jsonb_set(
                posting_schedule,
                '{optimal_times}',
                $1::jsonb
            )
            WHERE id = $2
            """,
            json.dumps(optimal_times),
            character_id
        )
        adjustments.append(f"Updated posting times to: {', '.join(optimal_times)}")
        
        # Adjust content mix based on performance
        if analysis['best_content']:
            best_types = {}
            for post in analysis['best_content'][:5]:
                ctype = post.get('content_type', 'post')
                best_types[ctype] = best_types.get(ctype, 0) + 1
            
            # Update content distribution
            adjustments.append(f"Prioritizing {max(best_types, key=best_types.get)} content")
        
        return {
            'character_id': character_id,
            'adjustments_made': adjustments,
            'next_review': (datetime.utcnow() + timedelta(days=7)).isoformat()
        }
```

---

## Summary: Complete Scaling Strategy

### Key Scaling Principles

1. **Resource Pooling**: Share API calls and compute across all characters
2. **Priority-Based Allocation**: High-performing characters get more resources
3. **Content Variation**: Avoid repetition with spinning and templates
4. **Trend Jumping**: Quick response to viral opportunities
5. **Performance Optimization**: Continuous learning from analytics
6. **Automation Layers**: Each character benefits from collective intelligence

### Scaling Milestones

```yaml
Phase 1 - Single Character (Month 1-2):
  - 1 character
  - 3 posts/day
  - Basic automation
  - Manual monitoring
  - Cost: ~$50/month
  - Goal: 10K followers

Phase 2 - Multi-Character (Month 3-6):
  - 3-5 characters
  - 10-15 posts/day total
  - Full automation
  - Basic analytics
  - Cost: ~$200/month
  - Goal: 50K followers total

Phase 3 - Scale (Month 7-12):
  - 10+ characters
  - 30+ posts/day
  - Advanced optimization
  - Auto-collaboration
  - Cost: ~$500/month
  - Goal: 200K+ followers total
  - Revenue: $2K-10K/month

Phase 4 - Empire (Year 2+):
  - 50+ characters
  - 100+ posts/day
  - Full AI autonomy
  - Brand partnerships
  - Cost: ~$2K/month
  - Goal: 1M+ followers total
  - Revenue: $20K-100K/month
```

This scaling architecture allows you to grow from a single automated character to a full content empire with minimal additional effort per character.
