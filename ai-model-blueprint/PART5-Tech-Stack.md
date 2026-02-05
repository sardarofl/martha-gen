## PART 5: ZERO-TO-LAUNCH TECH STACK

### 5.1 Required APIs and Costs

#### Complete API Pricing Table

| Service | API | Cost | Free Tier | Notes |
|---------|-----|------|-----------|-------|
| **Image Generation** | | | | |
| Replicate | FLUX Schnell | $0.003/image | N/A | Best value |
| Replicate | FLUX Dev | $0.03/image | N/A | High quality |
| Stability AI | SD3 Fast | $0.02/image | 25 credits/day | Good alternative |
| Stability AI | SD3 Ultra | $0.08/image | 25 credits/day | Best quality |
| Leonardo AI | Standard | $8/mo (850 imgs) | 150 tokens/day | Subscription model |
| Midjourney | N/A | $10-60/mo | N/A | Discord only, no API |
| **LLM / Text** | | | | |
| OpenAI | GPT-4o Mini | $0.15/M input, $0.60/M output | N/A | Best for captions |
| OpenAI | GPT-4o | $2.50/M input, $10/M output | N/A | Higher quality |
| Anthropic | Claude 3.5 Haiku | $0.25/M input, $1.25/M output | N/A | Fast, cheap |
| Anthropic | Claude 3.5 Sonnet | $3/M input, $15/M output | $5 credit | Best personality |
| **Social Media** | | | | |
| Instagram Graph API | Basic | Free | N/A | Official API |
| Instagram Graph API | Content Publishing | Free | N/A | Business accounts only |
| RapidAPI Instagram | Scraper | $19-99/mo | 100 req/mo | Unofficial data |
| Twitter/X API | Basic | $100/mo | N/A | Essential for auto-posting |
| TikTok API | Research | Free (apply) | N/A | Very restricted |
| **Infrastructure** | | | | |
| Redis Cloud | 250MB | Free | 250MB | Session storage |
| PostgreSQL | Neon | Free | 500MB | Database |
| AWS S3 | Storage | $0.023/GB | 5GB | Image storage |
| Cloudflare R2 | Storage | $0.015/GB | 10GB | S3 alternative |
| **Payments** | | | | |
| Stripe | Processing | 2.9% + $0.30 | N/A | Standard |
| PayPal | Processing | 2.9% + $0.30 | N/A | Alternative |
| Coinbase Commerce | Crypto | 1% | N/A | Crypto payments |

#### Monthly Cost Estimates

```yaml
# Minimal Viable Setup (1 character)
monthly_costs:
  image_generation:
    description: "30 posts/month with 3 variations each = 90 images"
    provider: "Replicate FLUX Schnell"
    cost: "$0.27"
  
  caption_generation:
    description: "30 posts + 100 chat messages"
    provider: "OpenAI GPT-4o Mini"
    cost: "$0.50"
  
  database:
    provider: "Neon PostgreSQL"
    tier: "Free"
    cost: "$0"
  
  storage:
    provider: "Cloudflare R2"
    description: "~5GB for images"
    cost: "$0.08"
  
  redis:
    provider: "Redis Cloud"
    tier: "Free 250MB"
    cost: "$0"
  
  hosting:
    provider: "Railway / Render"
    tier: "Starter"
    cost: "$5"
  
  total_monthly: "$5.85"

# Professional Setup (3 characters)
monthly_costs:
  image_generation:
    description: "90 posts, 3 variations, 50% premium quality"
    cost: "$15"
  
  caption_generation:
    description: "90 posts + 1000 chat messages"
    provider: "Claude 3.5 Sonnet"
    cost: "$25"
  
  video_generation:
    description: "20 reels/month"
    cost: "$30"
  
  database:
    provider: "Neon"
    tier: "Pro"
    cost: "$19"
  
  storage:
    provider: "Cloudflare R2"
    description: "50GB"
    cost: "$0.75"
  
  redis:
    provider: "Redis Cloud"
    tier: "250MB paid"
    cost: "$7"
  
  hosting:
    provider: "Railway"
    tier: "Pro"
    cost: "$25"
  
  n8n:
    provider: "Self-hosted / n8n cloud"
    cost: "$20"
  
  total_monthly: "$141.75"

# Scale Setup (10+ characters)
monthly_costs:
  image_generation:
    description: "300 posts, mixed quality"
    cost: "$60"
  
  caption_generation:
    description: "300 posts + 5000 chat messages"
    cost: "$100"
  
  video_generation:
    description: "100 reels"
    cost: "$150"
  
  database:
    provider: "AWS RDS"
    tier: "db.t3.medium"
    cost: "$50"
  
  storage:
    provider: "S3"
    description: "200GB"
    cost: "$4.60"
  
  cdn:
    provider: "Cloudflare Pro"
    cost: "$20"
  
  hosting:
    provider: "AWS ECS"
    cost: "$100"
  
  monitoring:
    provider: "Datadog"
    cost: "$15"
  
  total_monthly: "$499.60"
```

### 5.2 Free vs Paid Alternatives

```python
# free_vs_paid.py - Cost optimization strategies

FREE_ALTERNATIVES = {
    "image_generation": {
        "paid": {
            "service": "Replicate FLUX Dev",
            "cost": "$0.03/image",
            "quality": "Excellent"
        },
        "free_alternatives": [
            {
                "service": "Pollinations AI",
                "cost": "Free (no API limits)",
                "quality": "Good",
                "url": "https://pollinations.ai",
                "tradeoffs": "Slower, occasional queue"
            },
            {
                "service": "HuggingFace Inference API",
                "cost": "Free tier: 30k input tokens/day",
                "quality": "Good",
                "models": ["stabilityai/stable-diffusion-xl-base-1.0"]
            },
            {
                "service": "Leonardo AI",
                "cost": "150 tokens/day free",
                "quality": "Good",
                "limitation": "~15 images/day"
            }
        ]
    },
    
    "llm_text": {
        "paid": {
            "service": "Claude 3.5 Sonnet",
            "cost": "$3/M tokens input",
            "quality": "Best"
        },
        "free_alternatives": [
            {
                "service": "Groq API",
                "cost": "Free tier: generous limits",
                "quality": "Very Good",
                "speed": "Fastest",
                "models": ["llama-3.1-70b", "mixtral-8x7b"]
            },
            {
                "service": "Together AI",
                "cost": "$25 free credit",
                "quality": "Good",
                "models": ["llama-3", "mixtral"]
            },
            {
                "service": "Google AI Studio",
                "cost": "Free tier available",
                "quality": "Good",
                "models": ["gemini-pro", "gemini-flash"]
            }
        ]
    },
    
    "hosting": {
        "paid": {
            "service": "Railway / Render",
            "cost": "$5-25/month",
            "features": "Easy deploy, managed"
        },
        "free_alternatives": [
            {
                "service": "Oracle Cloud Free Tier",
                "cost": "Always free",
                "specs": "2 AMD VMs, 4 ARM cores, 24GB RAM",
                "tradeoffs": "Complex setup, requires credit card"
            },
            {
                "service": "Google Cloud Run",
                "cost": "2 million requests/month free",
                "features": "Serverless, pay per use",
                "best_for": "Low traffic start"
            },
            {
                "service": "Vercel",
                "cost": "Hobby tier free",
                "limits": "Function execution time",
                "best_for": "Frontend + light backend"
            }
        ]
    },
    
    "database": {
        "paid": {
            "service": "AWS RDS",
            "cost": "$15+/month",
            "features": "Managed, backups"
        },
        "free_alternatives": [
            {
                "service": "Neon",
                "tier": "Free",
                "limits": "500MB, 190 compute hours",
                "features": "Serverless Postgres"
            },
            {
                "service": "Supabase",
                "tier": "Free",
                "limits": "500MB, 2GB egress",
                "features": "Postgres + realtime + auth"
            },
            {
                "service": "PlanetScale",
                "tier": "Free",
                "limits": "5GB, 1 billion reads",
                "features": "MySQL-compatible, branching"
            }
        ]
    }
}

# Self-hosted alternatives for scale
SELF_HOSTED_COSTS = {
    "monthly_server": {
        "hetzner_cpx21": {
            "cost": "€7.51/month (~$8)",
            "specs": "4 vCPUs, 8GB RAM, 80GB SSD",
            "can_host": ["n8n", "PostgreSQL", "Redis", "API"]
        },
        "hetzner_cpx31": {
            "cost": "€14.76/month (~$16)",
            "specs": "8 vCPUs, 16GB RAM, 160GB SSD",
            "can_host": ["Everything + AI inference"]
        },
        "ovh_vps": {
            "cost": "$6.99/month",
            "specs": "2 vCPUs, 4GB RAM, 40GB SSD",
            "can_host": ["Basic stack"]
        }
    },
    
    "gpu_for_inference": {
        "runpod_serverless": {
            "cost": "$0.0002/second",
            "gpu": "RTX 4090",
            "use_case": "On-demand SDXL inference"
        },
        "vast_ai": {
            "cost": "$0.20-0.50/hour",
            "gpu": "RTX 3090/4090",
            "use_case": "Self-hosted image generation"
        }
    }
}
```

### 5.3 Docker Compose Setup

```yaml
# docker-compose.yml - Complete Production Stack
version: '3.8'

services:
  # n8n - Workflow Automation
  n8n:
    image: n8nio/n8n:latest
    restart: always
    ports:
      - "5678:5678"
    environment:
      - N8N_BASIC_AUTH_ACTIVE=true
      - N8N_BASIC_AUTH_USER=${N8N_USER}
      - N8N_BASIC_AUTH_PASSWORD=${N8N_PASSWORD}
      - N8N_HOST=${N8N_HOST}
      - N8N_PORT=5678
      - N8N_PROTOCOL=https
      - NODE_ENV=production
      - WEBHOOK_URL=https://${N8N_HOST}/
      - GENERIC_TIMEZONE=${TIMEZONE}
    volumes:
      - n8n_data:/home/node/.n8n
      - /var/run/docker.sock:/var/run/docker.sock
    depends_on:
      - postgres
      - redis
    networks:
      - ai-model-network

  # Content Generation API
  content-api:
    build:
      context: ./services/content
      dockerfile: Dockerfile
    restart: always
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:${DB_PASSWORD}@postgres:5432/aimodel
      - REDIS_URL=redis://redis:6379
      - REPLICATE_API_TOKEN=${REPLICATE_API_TOKEN}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - STRIPE_SECRET_KEY=${STRIPE_SECRET_KEY}
      - AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
      - AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}
      - S3_BUCKET=${S3_BUCKET}
    volumes:
      - ./services/content:/app
      - content_cache:/app/cache
    depends_on:
      - postgres
      - redis
    networks:
      - ai-model-network

  # Chat Service API
  chat-api:
    build:
      context: ./services/chat
      dockerfile: Dockerfile
    restart: always
    ports:
      - "8001:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:${DB_PASSWORD}@postgres:5432/aimodel
      - REDIS_URL=redis://redis:6379
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - TELEGRAM_BOT_TOKEN=${TELEGRAM_BOT_TOKEN}
      - DISCORD_BOT_TOKEN=${DISCORD_BOT_TOKEN}
      - STRIPE_SECRET_KEY=${STRIPE_SECRET_KEY}
      - STRIPE_WEBHOOK_SECRET=${STRIPE_WEBHOOK_SECRET}
    depends_on:
      - postgres
      - redis
    networks:
      - ai-model-network

  # Telegram Bot
  telegram-bot:
    build:
      context: ./services/chat/platforms
      dockerfile: Dockerfile.telegram
    restart: always
    environment:
      - BOT_TOKEN=${TELEGRAM_BOT_TOKEN}
      - CHAT_API_URL=http://chat-api:8000
      - CHARACTER_ID=${CHARACTER_ID}
      - REDIS_URL=redis://redis:6379
    depends_on:
      - chat-api
      - redis
    networks:
      - ai-model-network

  # Discord Bot
  discord-bot:
    build:
      context: ./services/chat/platforms
      dockerfile: Dockerfile.discord
    restart: always
    environment:
      - DISCORD_TOKEN=${DISCORD_BOT_TOKEN}
      - CHAT_API_URL=http://chat-api:8000
      - CHARACTER_ID=${CHARACTER_ID}
      - REDIS_URL=redis://redis:6379
    depends_on:
      - chat-api
      - redis
    networks:
      - ai-model-network

  # Instagram Publisher Service
  instagram-publisher:
    build:
      context: ./services/publishing
      dockerfile: Dockerfile
    restart: always
    environment:
      - DATABASE_URL=postgresql://postgres:${DB_PASSWORD}@postgres:5432/aimodel
      - REDIS_URL=redis://redis:6379
      - INSTAGRAM_APP_ID=${INSTAGRAM_APP_ID}
      - INSTAGRAM_APP_SECRET=${INSTAGRAM_APP_SECRET}
      - INSTAGRAM_ACCESS_TOKEN=${INSTAGRAM_ACCESS_TOKEN}
      - INSTAGRAM_ACCOUNT_ID=${INSTAGRAM_ACCOUNT_ID}
    depends_on:
      - postgres
      - redis
    networks:
      - ai-model-network

  # Analytics Collector
  analytics:
    build:
      context: ./services/analytics
      dockerfile: Dockerfile
    restart: always
    environment:
      - DATABASE_URL=postgresql://postgres:${DB_PASSWORD}@postgres:5432/aimodel
      - REDIS_URL=redis://redis:6379
      - RAPIDAPI_KEY=${RAPIDAPI_KEY}
    depends_on:
      - postgres
      - redis
    networks:
      - ai-model-network

  # PostgreSQL Database
  postgres:
    image: postgres:16-alpine
    restart: always
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=${DB_PASSWORD}
      - POSTGRES_DB=aimodel
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "5432:5432"
    networks:
      - ai-model-network

  # Redis Cache & Queue
  redis:
    image: redis:7-alpine
    restart: always
    command: redis-server --appendonly yes --maxmemory 256mb --maxmemory-policy allkeys-lru
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"
    networks:
      - ai-model-network

  # Nginx Reverse Proxy
  nginx:
    image: nginx:alpine
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
      - certbot_data:/etc/letsencrypt
    depends_on:
      - n8n
      - content-api
      - chat-api
    networks:
      - ai-model-network

  # Certbot for SSL
  certbot:
    image: certbot/certbot
    volumes:
      - certbot_data:/etc/letsencrypt
      - ./nginx/html:/var/www/html
    entrypoint: "/bin/sh -c 'trap exit TERM; while :; do certbot renew; sleep 12h & wait $${!}; done;'"
    networks:
      - ai-model-network

  # Monitoring - Prometheus
  prometheus:
    image: prom/prometheus:latest
    restart: always
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    networks:
      - ai-model-network

  # Monitoring - Grafana
  grafana:
    image: grafana/grafana:latest
    restart: always
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=${GRAFANA_PASSWORD}
    volumes:
      - grafana_data:/var/lib/grafana
      - ./monitoring/grafana/dashboards:/etc/grafana/provisioning/dashboards
      - ./monitoring/grafana/datasources:/etc/grafana/provisioning/datasources
    depends_on:
      - prometheus
    networks:
      - ai-model-network

  # Optional: Self-hosted AI (for cost savings at scale)
  # ollama:
  #   image: ollama/ollama:latest
  #   restart: always
  #   ports:
  #     - "11434:11434"
  #   volumes:
  #     - ollama_data:/root/.ollama
  #   deploy:
  #     resources:
  #       reservations:
  #         devices:
  #           - driver: nvidia
  #             count: 1
  #             capabilities: [gpu]
  #   networks:
  #     - ai-model-network

volumes:
  n8n_data:
  postgres_data:
  redis_data:
  content_cache:
  certbot_data:
  prometheus_data:
  grafana_data:
  # ollama_data:

networks:
  ai-model-network:
    driver: bridge
```

### 5.4 Environment Variables Template

```bash
# .env - Environment Variables (NEVER COMMIT THIS FILE)

# ============================================
# CORE CONFIGURATION
# ============================================
TIMEZONE=America/Los_Angeles
ENVIRONMENT=production
DEBUG=false

# ============================================
# SECURITY
# ============================================
SECRET_KEY=your-super-secret-key-min-32-chars
JWT_SECRET=your-jwt-secret-key
ENCRYPTION_KEY=your-encryption-key-32chars!!

# ============================================
# DATABASE
# ============================================
DB_PASSWORD=your-secure-db-password
DATABASE_URL=postgresql://postgres:${DB_PASSWORD}@postgres:5432/aimodel

# ============================================
# REDIS
# ============================================
REDIS_URL=redis://redis:6379
REDIS_PASSWORD=your-redis-password

# ============================================
# AI SERVICES
# ============================================
# Image Generation
REPLICATE_API_TOKEN=r8_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
STABILITY_API_KEY=sk-xxxxxxxxxxxxxxxx
LEONARDO_API_KEY=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx

# LLM
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxx
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxx

# Alternative LLM (Free/Cheaper)
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxx
TOGETHER_API_KEY=xxxxxxxxxxxxxxxx

# ============================================
# SOCIAL MEDIA APIS
# ============================================
# Instagram Graph API
INSTAGRAM_APP_ID=xxxxxxxxxxxxxxx
INSTAGRAM_APP_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
INSTAGRAM_ACCESS_TOKEN=IGQWRxxxxxxxxxxxxxxxx
INSTAGRAM_ACCOUNT_ID=1784xxxxxxxxxxxxx

# Instagram Unofficial (use with caution)
INSTAGRAM_USERNAME=your_insta_username
INSTAGRAM_PASSWORD=your_insta_password
INSTAGRAM_2FA_SEED=your_2fa_seed

# Twitter/X API
TWITTER_API_KEY=xxxxxxxxxxxxxxxx
TWITTER_API_SECRET=xxxxxxxxxxxxxxxx
TWITTER_ACCESS_TOKEN=xxxxxxxxxxxxxxxx
TWITTER_ACCESS_TOKEN_SECRET=xxxxxxxxxxxxxxxx
TWITTER_BEARER_TOKEN=AAAAAAAAAAAAAAAAAAAAAA

# TikTok
TIKTOK_ACCESS_TOKEN=xxxxxxxxxxxxxxxx

# ============================================
# MESSAGING PLATFORMS
# ============================================
# Telegram
TELEGRAM_BOT_TOKEN=xxxxxxxx:xxxxxxxxxxxxxxxx

# Discord
DISCORD_BOT_TOKEN=xxxxxxxxxxxxxxxx.xxxxxx.xxxxxxxxxxxxxxxx
DISCORD_APPLICATION_ID=xxxxxxxxxxxxxxxxxxx

# ============================================
# PAYMENT PROCESSING
# ============================================
# Stripe
STRIPE_SECRET_KEY=sk_live_xxxxxxxxxxxxxxxx
STRIPE_PUBLISHABLE_KEY=pk_live_xxxxxxxxxxxxxxxx
STRIPE_WEBHOOK_SECRET=whsec_xxxxxxxxxxxxxxxx

# PayPal
PAYPAL_CLIENT_ID=xxxxxxxxxxxxxxxx
PAYPAL_CLIENT_SECRET=xxxxxxxxxxxxxxxx

# Coinbase Commerce
COINBASE_COMMERCE_API_KEY=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx

# ============================================
# CLOUD STORAGE
# ============================================
# AWS S3
AWS_ACCESS_KEY_ID=AKIAXXXXXXXXXXXXXXXX
AWS_SECRET_ACCESS_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
S3_BUCKET=ai-model-content
AWS_REGION=us-east-1

# Cloudflare R2 (Alternative)
R2_ACCOUNT_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
R2_ACCESS_KEY_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
R2_SECRET_ACCESS_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
R2_BUCKET=ai-model-content

# ============================================
# MONITORING & LOGGING
# ============================================
SENTRY_DSN=https://xxxxxxxxxxxxxxxx.ingest.sentry.io/xxxxxxx
LOG_LEVEL=INFO

# ============================================
# N8N CONFIGURATION
# ============================================
N8N_HOST=n8n.yourdomain.com
N8N_USER=admin
N8N_PASSWORD=your-n8n-password

# ============================================
# MONITORING
# ============================================
GRAFANA_PASSWORD=your-grafana-password
PROMETHEUS_RETENTION=30d

# ============================================
# EXTERNAL SERVICES
# ============================================
# Email
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=SG.xxxxxxxxxxxxxxxx

# Domain
DOMAIN=yourdomain.com

# Webhook URLs (for notifications)
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/xxxxxxxx/xxxxxxxx
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/xxxxxxxx/xxxxxxxx/xxxxxxxx

# ============================================
# CHARACTER CONFIGURATION
# ============================================
CHARACTER_ID=sophia_chen
CHARACTER_NAME=Sophia Chen
CHARACTER_AGE=24
CHARACTER_NSFW_LEVEL=mild

# ============================================
# OPTIONAL: SELF-HOSTED AI
# ============================================
OLLAMA_HOST=http://ollama:11434
LOCAL_LLM_ENABLED=false
```

### 5.5 Initialization Scripts

```sql
-- init.sql - Database Schema
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Characters table
CREATE TABLE characters (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    username VARCHAR(50) UNIQUE,
    age INTEGER CHECK (age >= 18),
    bio TEXT,
    niches TEXT[],
    personality_config JSONB,
    profile_image_url TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT true
);

-- Social media accounts
CREATE TABLE social_accounts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    character_id UUID REFERENCES characters(id),
    platform VARCHAR(50) NOT NULL,
    account_id VARCHAR(100) NOT NULL,
    username VARCHAR(100),
    access_token_encrypted TEXT,
    refresh_token_encrypted TEXT,
    token_expires_at TIMESTAMP,
    follower_count INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(character_id, platform)
);

-- Generated content
CREATE TABLE generated_content (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    character_id UUID REFERENCES characters(id),
    content_type VARCHAR(20) CHECK (content_type IN ('post', 'story', 'reel')),
    image_urls TEXT[],
    video_url TEXT,
    caption TEXT,
    hashtags TEXT[],
    full_content TEXT,
    generation_metadata JSONB,
    status VARCHAR(20) DEFAULT 'pending_review',
    created_at TIMESTAMP DEFAULT NOW(),
    reviewed_at TIMESTAMP,
    reviewed_by UUID
);

-- Posting queue
CREATE TABLE posting_queue (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    content_id UUID REFERENCES generated_content(id),
    character_id UUID REFERENCES characters(id),
    platform VARCHAR(50) NOT NULL,
    content_type VARCHAR(20),
    scheduled_for TIMESTAMP NOT NULL,
    status VARCHAR(20) DEFAULT 'scheduled',
    platform_post_id VARCHAR(100),
    published_at TIMESTAMP,
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Users (chat service)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    telegram_id BIGINT UNIQUE,
    discord_id BIGINT UNIQUE,
    email VARCHAR(255) UNIQUE,
    username VARCHAR(100),
    name VARCHAR(100),
    tier VARCHAR(20) DEFAULT 'free',
    tier_expires_at TIMESTAMP,
    age_verified BOOLEAN DEFAULT false,
    age_verified_at TIMESTAMP,
    daily_message_count INTEGER DEFAULT 0,
    total_messages INTEGER DEFAULT 0,
    message_credits INTEGER DEFAULT 0,
    preferences JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    last_seen TIMESTAMP
);

-- Conversations
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    character_id UUID REFERENCES characters(id),
    platform VARCHAR(50),
    started_at TIMESTAMP DEFAULT NOW(),
    last_message_at TIMESTAMP,
    message_count INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'active'
);

-- Messages
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    conversation_id UUID REFERENCES conversations(id),
    user_id UUID REFERENCES users(id),
    character_id UUID REFERENCES characters(id),
    role VARCHAR(20) CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    tokens_used INTEGER,
    cost DECIMAL(10,6),
    model VARCHAR(50),
    metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Subscriptions
CREATE TABLE subscriptions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    tier VARCHAR(20) NOT NULL,
    stripe_customer_id VARCHAR(100),
    stripe_subscription_id VARCHAR(100),
    status VARCHAR(20) DEFAULT 'active',
    started_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP,
    canceled_at TIMESTAMP,
    metadata JSONB
);

-- Analytics - Posts
CREATE TABLE analytics_posts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    content_id UUID REFERENCES generated_content(id),
    platform VARCHAR(50),
    platform_post_id VARCHAR(100),
    likes INTEGER DEFAULT 0,
    comments INTEGER DEFAULT 0,
    shares INTEGER DEFAULT 0,
    saves INTEGER DEFAULT 0,
    reach INTEGER DEFAULT 0,
    impressions INTEGER DEFAULT 0,
    engagement_rate DECIMAL(5,4),
    collected_at TIMESTAMP DEFAULT NOW()
);

-- Analytics - Daily
CREATE TABLE analytics_daily (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    character_id UUID REFERENCES characters(id),
    date DATE NOT NULL,
    platform VARCHAR(50),
    new_followers INTEGER DEFAULT 0,
    lost_followers INTEGER DEFAULT 0,
    total_followers INTEGER,
    posts_count INTEGER DEFAULT 0,
    total_engagement INTEGER DEFAULT 0,
    UNIQUE(character_id, date, platform)
);

-- Failed executions for retry
CREATE TABLE failed_executions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    execution_id VARCHAR(100),
    workflow VARCHAR(100),
    error TEXT,
    payload JSONB,
    status VARCHAR(20) DEFAULT 'pending_retry',
    retry_at TIMESTAMP,
    retry_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    resolved_at TIMESTAMP
);

-- Indexes
CREATE INDEX idx_content_character ON generated_content(character_id);
CREATE INDEX idx_queue_scheduled ON posting_queue(scheduled_for, status);
CREATE INDEX idx_messages_conversation ON messages(conversation_id, created_at);
CREATE INDEX idx_analytics_date ON analytics_daily(character_id, date);
CREATE INDEX idx_users_telegram ON users(telegram_id);
CREATE INDEX idx_users_discord ON users(discord_id);
```

```bash
#!/bin/bash
# setup.sh - One-command setup script

set -e

echo "🚀 AI Instagram Model Automation Setup"
echo "======================================="

# Check prerequisites
check_command() {
    if ! command -v $1 &> /dev/null; then
        echo "❌ $1 is required but not installed."
        exit 1
    fi
    echo "✅ $1 found"
}

check_command docker
check_command docker-compose
check_command git

# Clone repository
echo ""
echo "📦 Cloning repository..."
if [ ! -d "ai-model-automation" ]; then
    git clone https://github.com/yourusername/ai-model-automation.git
    cd ai-model-automation
else
    cd ai-model-automation
    git pull
fi

# Create environment file
echo ""
echo "⚙️  Setting up environment..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "📝 Created .env file. Please edit it with your API keys."
fi

# Create necessary directories
echo ""
echo "📁 Creating directories..."
mkdir -p services/content services/chat services/publishing services/analytics
mkdir -p nginx/ssl nginx/html
mkdir -p monitoring/prometheus monitoring/grafana/dashboards monitoring/grafana/datasources

# Generate secrets if not present
echo ""
echo "🔐 Generating secrets..."
if ! grep -q "SECRET_KEY=" .env || grep -q "SECRET_KEY=your" .env; then
    SECRET_KEY=$(openssl rand -hex 32)
    sed -i "s/SECRET_KEY=.*/SECRET_KEY=$SECRET_KEY/" .env
    echo "Generated SECRET_KEY"
fi

if ! grep -q "DB_PASSWORD=" .env || grep -q "DB_PASSWORD=your" .env; then
    DB_PASSWORD=$(openssl rand -base64 32)
    sed -i "s/DB_PASSWORD=.*/DB_PASSWORD=$DB_PASSWORD/" .env
    echo "Generated DB_PASSWORD"
fi

if ! grep -q "JWT_SECRET=" .env || grep -q "JWT_SECRET=your" .env; then
    JWT_SECRET=$(openssl rand -hex 32)
    sed -i "s/JWT_SECRET=.*/JWT_SECRET=$JWT_SECRET/" .env
    echo "Generated JWT_SECRET"
fi

# Pull images
echo ""
echo "🐳 Pulling Docker images..."
docker-compose pull

# Start infrastructure
echo ""
echo "🏗️  Starting infrastructure..."
docker-compose up -d postgres redis nginx

# Wait for database
echo ""
echo "⏳ Waiting for database..."
sleep 5
until docker-compose exec -T postgres pg_isready -U postgres; do
    sleep 1
done
echo "✅ Database ready"

# Run migrations
echo ""
echo "📊 Running database migrations..."
docker-compose exec -T postgres psql -U postgres -d aimodel < init.sql

# Build services
echo ""
echo "🔨 Building services..."
docker-compose build

# Start all services
echo ""
echo "🚀 Starting all services..."
docker-compose up -d

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env file with your API keys"
echo "2. Configure n8n at http://localhost:5678"
echo "3. Import workflow JSON files"
echo "4. Set up SSL certificates: ./scripts/setup-ssl.sh"
echo ""
echo "🔗 Access points:"
echo "  - n8n: http://localhost:5678"
echo "  - Content API: http://localhost:8000"
echo "  - Chat API: http://localhost:8001"
echo "  - Grafana: http://localhost:3000"
echo ""
echo "💡 Need help? Check the documentation in docs/"
```

---
