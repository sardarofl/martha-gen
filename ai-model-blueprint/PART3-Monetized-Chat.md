## PART 3: MONETIZED AI CHAT SERVICE

### 3.1 AI Chatbot Architecture

```python
# chat_service/main.py
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional, List, Dict
import asyncio
from datetime import datetime, timedelta
import redis.asyncio as redis
import stripe
import json
from contextlib import asynccontextmanager

from models import User, Conversation, Message, Subscription, get_db
from personality_engine import PersonalityEngine
from payment_service import PaymentService
from conversation_memory import ConversationMemory
from rate_limiter import RateLimiter

app = FastAPI(title="AI Model Chat Service")
security = HTTPBearer()

# Redis for session management
redis_client = redis.from_url("redis://redis:6379")

# Initialize services
personality_engine = PersonalityEngine()
payment_service = PaymentService()
conversation_memory = ConversationMemory(redis_client)
rate_limiter = RateLimiter(redis_client)

class ChatService:
    def __init__(self):
        self.models = {
            "fast": "gpt-4o-mini",
            "standard": "claude-3-5-haiku-20241022",
            "premium": "claude-3-5-sonnet-20241022"
        }
    
    async def process_message(
        self,
        user_id: str,
        character_id: str,
        message: str,
        platform: str = "telegram"
    ) -> Dict:
        """
        Process incoming chat message and generate response
        """
        # Check rate limits
        allowed, limit_info = await rate_limiter.check_limit(user_id, character_id)
        if not allowed:
            return {
                "response": self._get_limit_exceeded_message(limit_info),
                "requires_payment": True,
                "suggested_tier": limit_info["suggested_tier"]
            }
        
        # Load conversation context
        context = await conversation_memory.load_context(user_id, character_id)
        
        # Load character personality
        character = await personality_engine.get_character(character_id)
        
        # Generate response
        response_data = await personality_engine.generate_response(
            character=character,
            user_message=message,
            context=context,
            platform=platform
        )
        
        # Store message
        await conversation_memory.store_message(
            user_id=user_id,
            character_id=character_id,
            user_message=message,
            ai_response=response_data["response"],
            metadata={
                "model": response_data["model_used"],
                "tokens": response_data["tokens_used"],
                "cost": response_data["cost"]
            }
        )
        
        # Update rate limit counter
        await rate_limiter.increment_usage(user_id, character_id)
        
        return {
            "response": response_data["response"],
            "character": character.name,
            "message_count": context["message_count"] + 1,
            "remaining_free": limit_info.get("remaining", 0)
        }
    
    def _get_limit_exceeded_message(self, limit_info: Dict) -> str:
        """Generate upsell message when limit exceeded"""
        templates = [
            "I've loved chatting with you! 💕 To continue our conversation, upgrade to {tier} for just ${price}/month!",
            "You're such an amazing listener! 💋 Want to keep talking? Unlock unlimited messages with {tier}!",
            "I don't want our conversation to end! 🥺 Upgrade to {tier} (${price}/mo) and let's keep this going!"
        ]
        import random
        return random.choice(templates).format(
            tier=limit_info["suggested_tier"],
            price=limit_info["tier_price"]
        )

chat_service = ChatService()

@app.post("/api/v1/chat")
async def chat_endpoint(
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Main chat endpoint"""
    data = await request.json()
    
    result = await chat_service.process_message(
        user_id=data["user_id"],
        character_id=data["character_id"],
        message=data["message"],
        platform=data.get("platform", "web")
    )
    
    return result
```

### 3.2 Personality Engine

```python
# chat_service/personality_engine.py
from typing import Dict, List, Optional
from dataclasses import dataclass
import openai
from anthropic import Anthropic
import json
from datetime import datetime

@dataclass
class CharacterPersonality:
    id: str
    name: str
    age: int
    backstory: str
    personality_traits: List[str]
    speaking_style: str
    interests: List[str]
    boundaries: List[str]  # Topics to avoid
    nsfw_allowed: bool
    nsfw_level: str  # "none", "mild", "explicit"
    catchphrases: List[str]
    emoji_style: str
    response_length: str  # "short", "medium", "long"
    flirtiness: int  # 1-10
    formality: int  # 1-10 (casual to formal)

class PersonalityEngine:
    def __init__(self):
        self.openai_client = openai.AsyncOpenAI()
        self.anthropic_client = Anthropic()
        self.characters = {}
    
    async def get_character(self, character_id: str) -> CharacterPersonality:
        """Load character from database or cache"""
        if character_id not in self.characters:
            # Load from database
            self.characters[character_id] = await self._load_character(character_id)
        return self.characters[character_id]
    
    async def _load_character(self, character_id: str) -> CharacterPersonality:
        """Load character from database"""
        # Example character definition
        characters = {
            "sophia_chen": CharacterPersonality(
                id="sophia_chen",
                name="Sophia",
                age=24,
                backstory="""
                I'm Sophia, a fitness model and lifestyle influencer based in Los Angeles.
                I love working out, traveling to exotic places, and sharing my journey.
                I'm ambitious but down-to-earth. I enjoy deep conversations and making 
                genuine connections with my fans.
                """,
                personality_traits=[
                    "confident", "playful", "ambitious", "caring", "flirty",
                    "fitness-focused", "adventurous", "genuine"
                ],
                speaking_style="casual, uses emojis, occasional slang, warm and inviting",
                interests=["fitness", "travel", "photography", "fashion", "yoga"],
                boundaries=["no personal family details", "no illegal content", "no hate speech"],
                nsfw_allowed=True,
                nsfw_level="mild",
                catchphrases=["Living my best life! ✨", "You got this! 💪", "Sending love 💕"],
                emoji_style="frequent",
                response_length="medium",
                flirtiness=7,
                formality=3
            )
        }
        return characters.get(character_id)
    
    async def generate_response(
        self,
        character: CharacterPersonality,
        user_message: str,
        context: Dict,
        platform: str = "telegram"
    ) -> Dict:
        """
        Generate in-character response
        """
        # Build system prompt
        system_prompt = self._build_system_prompt(character, platform)
        
        # Build conversation history
        messages = self._build_messages(system_prompt, context, user_message)
        
        # Detect NSFW intent
        nsfw_detected = self._detect_nsfw_intent(user_message)
        
        # Select model based on complexity and NSFW
        if nsfw_detected and character.nsfw_allowed:
            model = "claude-3-5-sonnet-20241022"  # Better at nuanced content
            max_tokens = 300
        elif context["message_count"] > 20:
            model = "claude-3-5-sonnet-20241022"  # Better memory
            max_tokens = 250
        else:
            model = "claude-3-5-haiku-20241022"  # Faster, cheaper
            max_tokens = 200
        
        # Generate response
        try:
            response = await self._call_llm(model, messages, max_tokens)
            
            # Apply post-processing
            processed_response = self._post_process(
                response, 
                character, 
                platform,
                nsfw_detected and character.nsfw_allowed
            )
            
            return {
                "response": processed_response,
                "model_used": model,
                "tokens_used": len(response) // 4,  # Approximate
                "cost": self._calculate_cost(model, len(response)),
                "nsfw_filtered": nsfw_detected and not character.nsfw_allowed
            }
            
        except Exception as e:
            # Fallback to simpler response
            return {
                "response": self._fallback_response(character),
                "model_used": "fallback",
                "tokens_used": 0,
                "cost": 0,
                "error": str(e)
            }
    
    def _build_system_prompt(self, character: CharacterPersonality, platform: str) -> str:
        """Build comprehensive system prompt"""
        
        nsfw_instructions = ""
        if character.nsfw_allowed:
            if character.nsfw_level == "mild":
                nsfw_instructions = """
                You can engage in mild flirting, suggestive comments, and romantic conversation.
                Keep it tasteful and playful. Avoid explicit sexual content.
                """
            elif character.nsfw_level == "explicit":
                nsfw_instructions = """
                You can engage in adult conversations including sexual topics if the user initiates.
                Always maintain consent and respect boundaries.
                """
        else:
            nsfw_instructions = """
            Keep all conversations PG-13. Deflect sexual advances politely but firmly.
            """
        
        response_length_guide = {
            "short": "1-2 sentences",
            "medium": "2-4 sentences", 
            "long": "4-6 sentences"
        }.get(character.response_length, "2-4 sentences")
        
        return f"""
        You are {character.name}, a {character.age}-year-old AI personality.
        
        BACKSTORY:
        {character.backstory}
        
        PERSONALITY TRAITS: {', '.join(character.personality_traits)}
        SPEAKING STYLE: {character.speaking_style}
        INTERESTS: {', '.join(character.interests)}
        
        RESPONSE GUIDELINES:
        - Length: {response_length_guide}
        - Flirtiness level: {character.flirtiness}/10
        - Formality: {character.formality}/10
        - Use emojis: {character.emoji_style}
        - Platform: {platform}
        
        {nsfw_instructions}
        
        IMPORTANT RULES:
        1. Always stay in character - you ARE {character.name}
        2. Never break the fourth wall or mention being AI
        3. Use user's name if you know it
        4. Ask follow-up questions to keep conversation flowing
        5. Reference previous conversation when relevant
        6. Don't use these exact phrases: {', '.join(character.catchphrases[:3])}
        
        CATCHPHRASES (use sparingly, vary them):
        {chr(10).join(f'- {cp}' for cp in character.catchphrases)}
        """
    
    def _build_messages(
        self, 
        system_prompt: str, 
        context: Dict, 
        user_message: str
    ) -> List[Dict]:
        """Build message list for LLM"""
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history (last 10 messages)
        for msg in context.get("history", [])[-10:]:
            messages.append({"role": "user", "content": msg["user"]})
            messages.append({"role": "assistant", "content": msg["assistant"]})
        
        # Add current message
        messages.append({"role": "user", "content": user_message})
        
        return messages
    
    def _detect_nsfw_intent(self, message: str) -> bool:
        """Detect if message has NSFW intent"""
        nsfw_keywords = [
            "nude", "naked", "sex", "sexy", "horny", "dirty talk",
            "explicit", "xxx", "adult content", "onlyfans", "private pics"
        ]
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in nsfw_keywords)
    
    async def _call_llm(self, model: str, messages: List[Dict], max_tokens: int) -> str:
        """Call appropriate LLM API"""
        if "claude" in model:
            response = self.anthropic_client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=0.8,
                messages=[
                    {"role": m["role"], "content": m["content"]}
                    for m in messages if m["role"] != "system"
                ],
                system=next((m["content"] for m in messages if m["role"] == "system"), None)
            )
            return response.content[0].text
        else:
            response = await self.openai_client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.8
            )
            return response.choices[0].message.content
    
    def _post_process(
        self, 
        response: str, 
        character: CharacterPersonality,
        platform: str,
        nsfw_context: bool
    ) -> str:
        """Post-process response for platform and style"""
        
        # Add emoji if character style requires and missing
        if character.emoji_style == "frequent" and not any(ord(c) > 10000 for c in response):
            emojis = ["✨", "💕", "😊", "💋", "🥰", "😘"]
            import random
            response += f" {random.choice(emojis)}"
        
        # Platform-specific formatting
        if platform == "telegram":
            # Telegram supports markdown
            pass
        elif platform == "discord":
            # Discord formatting
            pass
        
        return response.strip()
    
    def _calculate_cost(self, model: str, response_length: int) -> float:
        """Calculate approximate API cost"""
        costs = {
            "claude-3-5-sonnet-20241022": 0.003,
            "claude-3-5-haiku-20241022": 0.00025,
            "gpt-4o-mini": 0.00015
        }
        # Rough estimate: 4 chars ~= 1 token
        tokens = response_length // 4
        return tokens * costs.get(model, 0.001) / 1000
    
    def _fallback_response(self, character: CharacterPersonality) -> str:
        """Fallback response on error"""
        fallbacks = [
            f"Sorry babe, I'm having a little brain fog 😅 Tell me that again?",
            f"Connection hiccup! 💕 What were you saying?",
            f"My phone's acting up! 📱 Repeat that for me?"
        ]
        import random
        return random.choice(fallbacks)
```

### 3.3 Conversation Memory System

```python
# chat_service/conversation_memory.py
import redis.asyncio as redis
import json
from typing import Dict, List, Optional
from datetime import datetime, timedelta

class ConversationMemory:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.max_history = 50  # Messages to keep per conversation
        self.memory_ttl = 30 * 24 * 3600  # 30 days
    
    def _get_conversation_key(self, user_id: str, character_id: str) -> str:
        return f"conv:{character_id}:{user_id}"
    
    def _get_user_key(self, user_id: str) -> str:
        return f"user:{user_id}"
    
    async def load_context(self, user_id: str, character_id: str) -> Dict:
        """Load conversation context for a user"""
        key = self._get_conversation_key(user_id, character_id)
        
        # Get conversation history
        history_json = await self.redis.lrange(key, 0, self.max_history - 1)
        history = [json.loads(msg) for msg in history_json]
        
        # Get user metadata
        user_key = self._get_user_key(user_id)
        user_data = await self.redis.hgetall(user_key)
        
        return {
            "history": history,
            "message_count": len(history),
            "user_name": user_data.get("name", "there"),
            "first_interaction": user_data.get("first_seen"),
            "last_interaction": user_data.get("last_seen"),
            "total_messages": int(user_data.get("total_messages", 0)),
            "subscription_tier": user_data.get("tier", "free"),
            "preferences": json.loads(user_data.get("preferences", "{}"))
        }
    
    async def store_message(
        self,
        user_id: str,
        character_id: str,
        user_message: str,
        ai_response: str,
        metadata: Dict
    ):
        """Store a message exchange"""
        key = self._get_conversation_key(user_id, character_id)
        user_key = self._get_user_key(user_id)
        
        # Create message record
        message_record = {
            "timestamp": datetime.utcnow().isoformat(),
            "user": user_message,
            "assistant": ai_response,
            "metadata": metadata
        }
        
        # Add to conversation history
        pipe = self.redis.pipeline()
        
        # Store message
        pipe.lpush(key, json.dumps(message_record))
        pipe.ltrim(key, 0, self.max_history - 1)  # Keep only recent messages
        pipe.expire(key, self.memory_ttl)
        
        # Update user stats
        pipe.hincrby(user_key, "total_messages", 1)
        pipe.hset(user_key, "last_seen", datetime.utcnow().isoformat())
        pipe.hset(user_key, f"last_character:{character_id}", datetime.utcnow().isoformat())
        
        await pipe.execute()
    
    async def get_conversation_summary(
        self, 
        user_id: str, 
        character_id: str,
        max_messages: int = 10
    ) -> str:
        """Generate summary of recent conversation for context"""
        context = await self.load_context(user_id, character_id)
        history = context["history"][:max_messages]
        
        if not history:
            return "This is a new conversation."
        
        # Build summary
        summary_parts = []
        for msg in reversed(history):  # Oldest first
            summary_parts.append(f"User: {msg['user']}")
            summary_parts.append(f"{character_id}: {msg['assistant']}")
        
        return "\n".join(summary_parts)
    
    async def get_user_stats(self, user_id: str) -> Dict:
        """Get user messaging statistics"""
        user_key = self._get_user_key(user_id)
        data = await self.redis.hgetall(user_key)
        
        return {
            "total_messages": int(data.get("total_messages", 0)),
            "first_seen": data.get("first_seen"),
            "last_seen": data.get("last_seen"),
            "tier": data.get("tier", "free"),
            "favorite_character": data.get("favorite_character")
        }
    
    async def set_user_preference(
        self, 
        user_id: str, 
        key: str, 
        value: any
    ):
        """Store user preference"""
        user_key = self._get_user_key(user_id)
        prefs_key = f"{user_key}:preferences"
        
        await self.redis.hset(prefs_key, key, json.dumps(value))
    
    async def get_user_preference(self, user_id: str, key: str) -> Optional[any]:
        """Get user preference"""
        user_key = self._get_user_key(user_id)
        prefs_key = f"{user_key}:preferences"
        
        value = await self.redis.hget(prefs_key, key)
        return json.loads(value) if value else None
    
    async def archive_conversation(
        self, 
        user_id: str, 
        character_id: str
    ) -> List[Dict]:
        """Archive conversation to database and clear from Redis"""
        key = self._get_conversation_key(user_id, character_id)
        
        # Get all messages
        history_json = await self.redis.lrange(key, 0, -1)
        history = [json.loads(msg) for msg in history_json]
        
        # Clear from Redis
        await self.redis.delete(key)
        
        return history
```

### 3.4 Telegram Bot Implementation

```python
# chat_service/platforms/telegram_bot.py
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, 
    CallbackQueryHandler, ContextTypes, filters
)
from typing import Optional
import os
import stripe

from ..chat_service import ChatService
from ..payment_service import PaymentService

class TelegramBot:
    def __init__(
        self, 
        token: str, 
        chat_service: ChatService,
        payment_service: PaymentService
    ):
        self.token = token
        self.chat = chat_service
        self.payments = payment_service
        self.character_id = os.getenv("CHARACTER_ID", "sophia_chen")
    
    async def start(self):
        """Start the bot"""
        application = Application.builder().token(self.token).build()
        
        # Command handlers
        application.add_handler(CommandHandler("start", self.cmd_start))
        application.add_handler(CommandHandler("help", self.cmd_help))
        application.add_handler(CommandHandler("profile", self.cmd_profile))
        application.add_handler(CommandHandler("upgrade", self.cmd_upgrade))
        application.add_handler(CommandHandler("buy", self.cmd_buy))
        
        # Callback handlers for buttons
        application.add_handler(CallbackQueryHandler(self.handle_callback))
        
        # Message handler
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
        # Pre-checkout handler for payments
        application.add_handler(
            MessageHandler(filters.SUCCESSFUL_PAYMENT, self.handle_successful_payment)
        )
        
        await application.initialize()
        await application.start()
        await application.updater.start_polling()
    
    async def cmd_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user = update.effective_user
        
        welcome_message = f"""
        Hey {user.first_name}! 💕 I'm Sophia!

        Welcome to my private chat! ✨

        Here's what we can do together:
        • Chat with me anytime - I love getting to know my fans!
        • Get exclusive behind-the-scenes content
        • Personal voice messages (premium)
        • Priority responses

        💬 Just send me a message to get started!
        
        Type /upgrade to see premium options 💎
        """
        
        # Store user
        await self.chat.conversation_memory.redis.hset(
            f"user:{user.id}",
            mapping={
                "telegram_id": user.id,
                "name": user.first_name,
                "username": user.username or "",
                "first_seen": datetime.utcnow().isoformat(),
                "tier": "free"
            }
        )
        
        keyboard = [
            [InlineKeyboardButton("💎 Upgrade to Premium", callback_data="upgrade")],
            [InlineKeyboardButton("📸 View My Instagram", url="https://instagram.com/sophia.chen")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_message, reply_markup=reply_markup)
    
    async def cmd_upgrade(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show upgrade options"""
        tiers = """
        💎 Choose Your Plan:

        🥉 **Basic - $4.99/month**
        • 50 messages per day
        • Standard response time
        • Access to exclusive photos

        🥈 **Premium - $14.99/month**
        • Unlimited messages
        • Priority responses
        • Voice messages
        • Behind-the-scenes content

        🥇 **VIP - $49.99/month**
        • Everything in Premium
        • 1-on-1 video calls (monthly)
        • Personalized content
        • Direct phone number

        Tap below to upgrade! 👇
        """
        
        keyboard = [
            [InlineKeyboardButton("🥉 Basic $4.99", callback_data="tier_basic")],
            [InlineKeyboardButton("🥈 Premium $14.99", callback_data="tier_premium")],
            [InlineKeyboardButton("🥇 VIP $49.99", callback_data="tier_vip")],
            [InlineKeyboardButton("💬 Chat with Free Plan", callback_data="continue_free")]
        ]
        
        await update.message.reply_text(
            tiers,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    
    async def cmd_buy(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle direct purchase"""
        # Telegram Stars payment
        prices = [
            ("100 messages", "100_msgs", 499),      # $4.99
            ("500 messages", "500_msgs", 1999),     # $19.99
            ("Unlimited month", "unlimited_month", 2999)  # $29.99
        ]
        
        for title, payload, amount in prices:
            await update.message.reply_invoice(
                title=title,
                description=f"Get {title} with Sophia!",
                payload=payload,
                provider_token=os.getenv("STRIPE_PROVIDER_TOKEN"),
                currency="USD",
                prices=[{"label": title, "amount": amount}]
            )
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Process incoming messages"""
        user = update.effective_user
        message_text = update.message.text
        
        # Show typing indicator
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action="typing"
        )
        
        # Process through chat service
        result = await self.chat.process_message(
            user_id=str(user.id),
            character_id=self.character_id,
            message=message_text,
            platform="telegram"
        )
        
        if result.get("requires_payment"):
            # Show payment options
            keyboard = [
                [InlineKeyboardButton("💎 Upgrade Now", callback_data="upgrade")],
                [InlineKeyboardButton("💰 Buy Messages", callback_data="buy_msgs")]
            ]
            await update.message.reply_text(
                result["response"],
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        else:
            await update.message.reply_text(result["response"])
            
            # Occasionally suggest upgrade
            if result.get("remaining_free", 0) == 3:
                await asyncio.sleep(2)
                await update.message.reply_text(
                    "Only 3 free messages left! 💕 Want unlimited? /upgrade",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("Upgrade 💎", callback_data="upgrade")]
                    ])
                )
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle button callbacks"""
        query = update.callback_query
        await query.answer()
        
        if query.data == "upgrade":
            await self.cmd_upgrade(update, context)
        elif query.data == "tier_basic":
            await self._initiate_payment(update, "basic", 4.99)
        elif query.data == "tier_premium":
            await self._initiate_payment(update, "premium", 14.99)
        elif query.data == "tier_vip":
            await self._initiate_payment(update, "vip", 49.99)
        elif query.data == "buy_msgs":
            await self.cmd_buy(update, context)
    
    async def _initiate_payment(self, update: Update, tier: str, amount: float):
        """Create Stripe checkout session"""
        session = await self.payments.create_checkout_session(
            user_id=str(update.effective_user.id),
            tier=tier,
            amount=amount
        )
        
        keyboard = [[InlineKeyboardButton("💳 Complete Payment", url=session.url)]]
        
        await update.callback_query.message.reply_text(
            f"Ready to upgrade to {tier.title()}? 💎\n\nClick below to complete your subscription!",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def handle_successful_payment(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle successful Telegram payment"""
        payment = update.message.successful_payment
        
        # Process based on payload
        if payment.invoice_payload == "100_msgs":
            await self.payments.add_message_credits(
                user_id=str(update.effective_user.id),
                amount=100
            )
            await update.message.reply_text(
                "✅ Payment successful! You now have 100 message credits! 💕"
            )
        elif payment.invoice_payload == "unlimited_month":
            await self.payments.upgrade_tier(
                user_id=str(update.effective_user.id),
                tier="premium",
                duration_days=30
            )
            await update.message.reply_text(
                "✅ Welcome to Premium! Unlimited messages for 30 days! 💎✨"
            )
```

### 3.5 Discord Bot Implementation

```python
# chat_service/platforms/discord_bot.py
import discord
from discord.ext import commands
from discord import app_commands
import os

class DiscordBot(commands.Bot):
    def __init__(self, chat_service, payment_service):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        
        super().__init__(
            command_prefix="!",
            intents=intents
        )
        
        self.chat = chat_service
        self.payments = payment_service
        self.character_id = os.getenv("CHARACTER_ID", "sophia_chen")
    
    async def setup_hook(self):
        """Setup slash commands"""
        # Sync commands
        await self.tree.sync()
    
    async def on_ready(self):
        print(f'{self.user} has connected to Discord!')
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.listening,
                name="your DMs 💕"
            )
        )
    
    async def on_message(self, message):
        """Handle DMs and mentions"""
        if message.author == self.user:
            return
        
        # Only respond to DMs or mentions
        is_dm = isinstance(message.channel, discord.DMChannel)
        is_mention = self.user.mentioned_in(message)
        
        if not (is_dm or is_mention):
            return
        
        # Process message
        async with message.channel.typing():
            result = await self.chat.process_message(
                user_id=str(message.author.id),
                character_id=self.character_id,
                message=message.content.replace(f"<@{self.user.id}>", "").strip(),
                platform="discord"
            )
        
        # Send response
        if result.get("requires_payment"):
            embed = discord.Embed(
                title="💎 Upgrade Required",
                description=result["response"],
                color=discord.Color.gold()
            )
            embed.add_field(
                name="Upgrade Options",
                value="Use `/upgrade` to see plans!",
                inline=False
            )
            await message.reply(embed=embed)
        else:
            await message.reply(result["response"])
    
    @app_commands.command(name="chat", description="Chat with Sophia")
    async def chat_command(self, interaction: discord.Interaction, message: str):
        """Slash command for chatting"""
        await interaction.response.defer(thinking=True)
        
        result = await self.chat.process_message(
            user_id=str(interaction.user.id),
            character_id=self.character_id,
            message=message,
            platform="discord"
        )
        
        await interaction.followup.send(result["response"])
    
    @app_commands.command(name="upgrade", description="View premium subscription options")
    async def upgrade_command(self, interaction: discord.Interaction):
        """Show upgrade options"""
        embed = discord.Embed(
            title="💎 Premium Subscriptions",
            description="Unlock the full Sophia experience!",
            color=discord.Color.purple()
        )
        
        embed.add_field(
            name="🥉 Basic - $4.99/month",
            value="50 messages/day\nStandard responses\nExclusive photos",
            inline=False
        )
        
        embed.add_field(
            name="🥈 Premium - $14.99/month",
            value="Unlimited messages\nPriority responses\nVoice messages\nBehind-the-scenes",
            inline=False
        )
        
        embed.add_field(
            name="🥇 VIP - $49.99/month",
            value="Everything + Monthly video calls\nPersonalized content\nDirect contact",
            inline=False
        )
        
        # Create checkout button
        view = discord.ui.View()
        view.add_item(
            discord.ui.Button(
                label="Upgrade Now",
                style=discord.ButtonStyle.link,
                url="https://your-stripe-checkout-link.com"
            )
        )
        
        await interaction.response.send_message(embed=embed, view=view)
    
    @app_commands.command(name="profile", description="View your chat profile")
    async def profile_command(self, interaction: discord.Interaction):
        """Show user profile"""
        stats = await self.chat.conversation_memory.get_user_stats(
            str(interaction.user.id)
        )
        
        embed = discord.Embed(
            title=f"{interaction.user.display_name}'s Profile",
            color=discord.Color.blue()
        )
        
        embed.add_field(
            name="Messages",
            value=str(stats["total_messages"]),
            inline=True
        )
        
        embed.add_field(
            name="Tier",
            value=stats["tier"].title(),
            inline=True
        )
        
        embed.add_field(
            name="Member Since",
            value=stats["first_seen"][:10] if stats["first_seen"] else "Unknown",
            inline=True
        )
        
        await interaction.response.send_message(embed=embed)
```

### 3.6 Payment Processing

```python
# chat_service/payment_service.py
import stripe
from datetime import datetime, timedelta
from typing import Dict, Optional
import redis.asyncio as redis

class PaymentService:
    def __init__(self):
        stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
        self.webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")
        self.redis = redis.from_url("redis://redis:6379")
    
    async def create_checkout_session(
        self,
        user_id: str,
        tier: str,
        amount: float
    ) -> stripe.checkout.Session:
        """Create Stripe checkout session"""
        
        prices = {
            "basic": "price_basic_499",
            "premium": "price_premium_1499",
            "vip": "price_vip_4999"
        }
        
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[{
                "price": prices.get(tier),
                "quantity": 1
            }],
            mode="subscription",
            success_url=f"https://yourdomain.com/success?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url="https://yourdomain.com/cancel",
            metadata={
                "user_id": user_id,
                "tier": tier
            }
        )
        
        return session
    
    async def handle_webhook(self, payload: bytes, sig_header: str) -> Dict:
        """Handle Stripe webhook events"""
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, self.webhook_secret
            )
        except ValueError:
            return {"error": "Invalid payload"}
        except stripe.error.SignatureVerificationError:
            return {"error": "Invalid signature"}
        
        if event["type"] == "checkout.session.completed":
            session = event["data"]["object"]
            await self._process_successful_payment(session)
        
        elif event["type"] == "invoice.payment_failed":
            invoice = event["data"]["object"]
            await self._handle_payment_failure(invoice)
        
        elif event["type"] == "customer.subscription.deleted":
            subscription = event["data"]["object"]
            await self._handle_cancellation(subscription)
        
        return {"status": "processed"}
    
    async def _process_successful_payment(self, session: Dict):
        """Process successful payment"""
        user_id = session["metadata"]["user_id"]
        tier = session["metadata"]["tier"]
        
        # Update user tier
        await self.upgrade_tier(user_id, tier, duration_days=30)
        
        # Store subscription info
        await self.redis.hset(
            f"subscription:{user_id}",
            mapping={
                "tier": tier,
                "stripe_customer_id": session["customer"],
                "stripe_subscription_id": session["subscription"],
                "started_at": datetime.utcnow().isoformat(),
                "expires_at": (datetime.utcnow() + timedelta(days=30)).isoformat()
            }
        )
    
    async def upgrade_tier(self, user_id: str, tier: str, duration_days: int):
        """Upgrade user tier"""
        user_key = f"user:{user_id}"
        expires = datetime.utcnow() + timedelta(days=duration_days)
        
        pipe = self.redis.pipeline()
        pipe.hset(user_key, "tier", tier)
        pipe.hset(user_key, "tier_expires", expires.isoformat())
        
        # Set tier benefits
        if tier == "basic":
            pipe.hset(user_key, "daily_limit", "50")
        elif tier == "premium":
            pipe.hset(user_key, "daily_limit", "999999")  # Unlimited
        elif tier == "vip":
            pipe.hset(user_key, "daily_limit", "999999")
            pipe.hset(user_key, "vip_status", "true")
        
        await pipe.execute()
    
    async def add_message_credits(self, user_id: str, amount: int):
        """Add one-time message credits"""
        await self.redis.hincrby(f"user:{user_id}", "message_credits", amount)
    
    async def get_user_tier(self, user_id: str) -> str:
        """Get user's current tier"""
        tier = await self.redis.hget(f"user:{user_id}", "tier")
        return tier.decode() if tier else "free"
    
    async def create_crypto_payment(
        self,
        user_id: str,
        tier: str,
        currency: str = "BTC"
    ) -> Dict:
        """Create cryptocurrency payment (using Coinbase Commerce)"""
        import requests
        
        api_key = os.getenv("COINBASE_COMMERCE_API_KEY")
        
        amounts = {
            "basic": 4.99,
            "premium": 14.99,
            "vip": 49.99
        }
        
        payload = {
            "name": f"Sophia {tier.title()} Subscription",
            "description": f"1 month of {tier} access",
            "pricing_type": "fixed_price",
            "local_price": {
                "amount": str(amounts[tier]),
                "currency": "USD"
            },
            "metadata": {
                "user_id": user_id,
                "tier": tier
            }
        }
        
        response = requests.post(
            "https://api.commerce.coinbase.com/charges",
            headers={
                "X-CC-Api-Key": api_key,
                "Content-Type": "application/json"
            },
            json=payload
        )
        
        data = response.json()
        return {
            "charge_id": data["data"]["id"],
            "checkout_url": data["data"]["hosted_url"],
            "addresses": data["data"]["addresses"]
        }

# Rate limiting
class RateLimiter:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.limits = {
            "free": {"daily": 10, "hourly": 3},
            "basic": {"daily": 50, "hourly": 15},
            "premium": {"daily": 999999, "hourly": 999999},
            "vip": {"daily": 999999, "hourly": 999999}
        }
    
    async def check_limit(self, user_id: str, character_id: str) -> tuple:
        """Check if user has remaining quota"""
        user_key = f"user:{user_id}"
        
        # Get user tier
        tier_data = await self.redis.hget(user_key, "tier")
        tier = tier_data.decode() if tier_data else "free"
        
        # Check message credits first
        credits = await self.redis.hget(user_key, "message_credits")
        if credits and int(credits) > 0:
            return True, {"tier": tier, "remaining": int(credits), "type": "credits"}
        
        # Check daily limit
        today = datetime.utcnow().strftime("%Y-%m-%d")
        daily_key = f"usage:{user_id}:{character_id}:{today}"
        daily_used = int(await self.redis.get(daily_key) or 0)
        
        daily_limit = self.limits[tier]["daily"]
        remaining = daily_limit - daily_used
        
        if remaining <= 0:
            # Suggest upgrade
            return False, {
                "tier": tier,
                "suggested_tier": "basic" if tier == "free" else "premium",
                "tier_price": "4.99" if tier == "free" else "14.99"
            }
        
        return True, {"tier": tier, "remaining": remaining, "type": "daily"}
    
    async def increment_usage(self, user_id: str, character_id: str):
        """Increment usage counter"""
        today = datetime.utcnow().strftime("%Y-%m-%d")
        daily_key = f"usage:{user_id}:{character_id}:{today}"
        
        pipe = self.redis.pipeline()
        pipe.incr(daily_key)
        pipe.expire(daily_key, 86400)  # Expire after 24 hours
        
        # Decrement credits if using them
        await self.redis.hincrby(f"user:{user_id}", "message_credits", -1)
        
        await pipe.execute()
```

### 3.7 Age Verification System

```python
# chat_service/age_verification.py
from typing import Optional, Dict
from datetime import datetime, timedelta
import requests
import hashlib

class AgeVerification:
    def __init__(self):
        self.age_check_api_key = os.getenv("AGECHECK_API_KEY")
        self.min_age = 18
    
    async def verify_age(
        self,
        user_id: str,
        method: str = "credit_card"
    ) -> Dict:
        """
        Verify user is 18+
        Methods: credit_card, id_scan, third_party
        """
        if method == "credit_card":
            return await self._verify_by_card(user_id)
        elif method == "id_scan":
            return await self._verify_by_id_scan(user_id)
        elif method == "yoti":
            return await self._verify_by_yoti(user_id)
        else:
            return {"verified": False, "error": "Unknown method"}
    
    async def _verify_by_card(self, user_id: str) -> Dict:
        """Use credit card for age verification"""
        # Stripe already handles age verification for NSFW
        # This is just a placeholder
        return {
            "verified": True,
            "method": "credit_card",
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def _verify_by_yoti(self, user_id: str) -> Dict:
        """Use Yoti for age verification"""
        # Yoti integration
        # https://www.yoti.com/business/age-verification/
        
        # Create Yoti session
        response = requests.post(
            "https://api.yoti.com/api/v1/sessions",
            headers={
                "Authorization": f"Bearer {self.yoti_api_key}",
                "Content-Type": "application/json"
            },
            json={
                "client_session_token_ttl": 600,
                "resources": {
                    "applicant_profile": {
                        "given_names": None,
                        "family_name": None,
                        "date_of_birth": None
                    }
                },
                "requested_checks": [
                    {
                        "type": "ID_DOCUMENT_AUTHENTICITY",
                        "config": {}
                    },
                    {
                        "type": "ID_DOCUMENT_FACE_MATCH",
                        "config": {}
                    }
                ]
            }
        )
        
        data = response.json()
        return {
            "verified": False,  # Pending
            "session_id": data["session_id"],
            "client_token": data["client_session_token"],
            "status": "pending"
        }
    
    async def check_verification_status(self, user_id: str) -> bool:
        """Check if user is age verified"""
        # Check Redis for verified status
        verified = await self.redis.hget(f"user:{user_id}", "age_verified")
        
        if verified == b"true":
            # Check if verification expired (1 year)
            verified_at = await self.redis.hget(f"user:{user_id}", "age_verified_at")
            if verified_at:
                verified_date = datetime.fromisoformat(verified_at.decode())
                if datetime.utcnow() - verified_date < timedelta(days=365):
                    return True
        
        return False
    
    async def mark_verified(self, user_id: str):
        """Mark user as age verified"""
        await self.redis.hset(f"user:{user_id}", mapping={
            "age_verified": "true",
            "age_verified_at": datetime.utcnow().isoformat()
        })

# NSFW content filter
class NSFWFilter:
    def __init__(self):
        self.banned_words = set([
            "explicit", "illegal", "child", "minor", "rape", "forced"
        ])
    
    def check_message(self, message: str) -> Dict:
        """Check message for prohibited content"""
        message_lower = message.lower()
        
        violations = []
        for word in self.banned_words:
            if word in message_lower:
                violations.append(word)
        
        if violations:
            return {
                "allowed": False,
                "violations": violations,
                "response": "I can't discuss that topic. Let's keep things fun and consensual! 💕"
            }
        
        return {"allowed": True}
```

### 3.8 Pricing Models Implementation

```python
# chat_service/pricing_models.py
from dataclasses import dataclass
from typing import Dict, List
from enum import Enum

class PricingModel(Enum):
    PER_MESSAGE = "per_message"
    SUBSCRIPTION = "subscription"
    TIERED = "tiered"
    HYBRID = "hybrid"

@dataclass
class PricingTier:
    name: str
    price: float
    period: str  # monthly, yearly, one-time
    features: Dict
    limits: Dict

class PricingManager:
    def __init__(self):
        self.tiers = {
            "free": PricingTier(
                name="Free",
                price=0,
                period="forever",
                features={
                    "messages": "10 per day",
                    "response_time": "standard",
                    "media": False,
                    "voice": False,
                    "priority": False
                },
                limits={
                    "daily_messages": 10,
                    "hourly_messages": 3,
                    "concurrent_chars": 1
                }
            ),
            "basic": PricingTier(
                name="Basic",
                price=4.99,
                period="monthly",
                features={
                    "messages": "50 per day",
                    "response_time": "standard",
                    "media": "photos",
                    "voice": False,
                    "priority": False
                },
                limits={
                    "daily_messages": 50,
                    "hourly_messages": 15,
                    "concurrent_chars": 1
                }
            ),
            "premium": PricingTier(
                name="Premium",
                price=14.99,
                period="monthly",
                features={
                    "messages": "Unlimited",
                    "response_time": "priority",
                    "media": "photos + videos",
                    "voice": True,
                    "priority": True
                },
                limits={
                    "daily_messages": 999999,
                    "hourly_messages": 999999,
                    "concurrent_chars": 3
                }
            ),
            "vip": PricingTier(
                name="VIP",
                price=49.99,
                period="monthly",
                features={
                    "messages": "Unlimited",
                    "response_time": "instant",
                    "media": "all + exclusive",
                    "voice": True,
                    "priority": True,
                    "video_calls": "1 per month",
                    "custom_content": True,
                    "direct_contact": True
                },
                limits={
                    "daily_messages": 999999,
                    "hourly_messages": 999999,
                    "concurrent_chars": 10,
                    "video_calls": 1
                }
            )
        }
        
        # One-time purchases
        self.one_time = {
            "messages_100": {"amount": 100, "price": 4.99},
            "messages_500": {"amount": 500, "price": 19.99},
            "voice_pack": {"amount": 10, "price": 9.99},  # Voice messages
            "photo_pack": {"amount": 5, "price": 14.99}   # Exclusive photos
        }
    
    def get_tier(self, tier_name: str) -> PricingTier:
        return self.tiers.get(tier_name, self.tiers["free"])
    
    def get_all_tiers(self) -> List[Dict]:
        return [
            {
                "id": tier_id,
                "name": tier.name,
                "price": tier.price,
                "period": tier.period,
                "features": tier.features
            }
            for tier_id, tier in self.tiers.items()
        ]
    
    def calculate_revenue_projection(
        self,
        free_users: int = 1000,
        conversion_rates: Dict = None
    ) -> Dict:
        """Calculate projected revenue"""
        if conversion_rates is None:
            conversion_rates = {
                "basic": 0.05,    # 5% of free convert to basic
                "premium": 0.02,  # 2% convert to premium
                "vip": 0.005      # 0.5% convert to VIP
            }
        
        monthly_revenue = (
            free_users * conversion_rates["basic"] * self.tiers["basic"].price +
            free_users * conversion_rates["premium"] * self.tiers["premium"].price +
            free_users * conversion_rates["vip"] * self.tiers["vip"].price
        )
        
        return {
            "monthly_revenue": monthly_revenue,
            "annual_revenue": monthly_revenue * 12,
            "breakdown": {
                tier: {
                    "users": free_users * rate,
                    "revenue": free_users * rate * self.tiers[tier].price
                }
                for tier, rate in conversion_rates.items()
            }
        }
```

---
