# 🚀 QUICK REFERENCE GUIDE

**Most commonly used commands and API calls for daily operations**

---

## 📋 TABLE OF CONTENTS

- [Daily Operations](#daily-operations)
- [Content Generation](#content-generation)
- [Publishing](#publishing)
- [Chat Service](#chat-service)
- [Analytics](#analytics)
- [Troubleshooting](#troubleshooting)

---

## 🔄 DAILY OPERATIONS

### Start All Services

```bash
cd ai-model-automation
docker-compose up -d
docker-compose ps  # Verify all running
```

### Stop All Services

```bash
docker-compose down
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f content-api
docker-compose logs -f telegram-bot
docker-compose logs -f instagram-publisher
```

### Health Checks

```bash
# Quick health check all services
curl http://localhost:8000/health  # Content API
curl http://localhost:8001/health  # Chat API
curl http://localhost:5678/healthz  # n8n

# Database
docker-compose exec postgres pg_isready

# Redis
docker-compose exec redis redis-cli ping
```

---

## 🎨 CONTENT GENERATION

### Generate Single Post

```bash
curl -X POST http://localhost:8000/api/v1/generate/post \
  -H "Content-Type: application/json" \
  -d '{
    "character_id": "your_character_id",
    "content_type": "lifestyle",
    "quality": "standard"
  }'
```

### Generate Daily Batch

```bash
curl -X POST http://localhost:8000/api/v1/generate/batch \
  -H "Content-Type: application/json" \
  -d '{
    "character_id": "your_character_id",
    "count": 3,
    "schedule_automatically": true
  }'
```

### Generate Image Only

```bash
curl -X POST http://localhost:8000/api/v1/generate/image \
  -H "Content-Type: application/json" \
  -d '{
    "character_id": "your_character_id",
    "prompt": "fitness model in gym, athletic wear, professional lighting",
    "count": 3,
    "model": "flux-schnell"
  }'
```

### Generate Caption Only

```bash
curl -X POST http://localhost:8000/api/v1/generate/caption \
  -H "Content-Type: application/json" \
  -d '{
    "character_id": "your_character_id",
    "image_context": "gym mirror selfie in black sports bra",
    "tone": "playful",
    "include_cta": true
  }'
```

### Generate Story

```bash
curl -X POST http://localhost:8000/api/v1/generate/story \
  -H "Content-Type: application/json" \
  -d '{
    "character_id": "your_character_id",
    "story_type": "poll",
    "text": "Which workout? 💪",
    "options": ["Arms", "Legs"]
  }'
```

### Generate Reel

```bash
curl -X POST http://localhost:8000/api/v1/generate/reel \
  -H "Content-Type: application/json" \
  -d '{
    "character_id": "your_character_id",
    "images": ["url1", "url2", "url3"],
    "duration": 15,
    "music_style": "upbeat_pop"
  }'
```

---

## 📱 PUBLISHING

### Schedule Post

```bash
curl -X POST http://localhost:8000/api/v1/schedule \
  -H "Content-Type: application/json" \
  -d '{
    "content_id": "content_uuid",
    "platform": "instagram",
    "scheduled_time": "2024-01-15T12:00:00Z"
  }'
```

### Publish Immediately

```bash
curl -X POST http://localhost:8000/api/v1/publish/now \
  -H "Content-Type: application/json" \
  -d '{
    "content_id": "content_uuid",
    "platform": "instagram"
  }'
```

### View Queue

```bash
# Upcoming posts
curl http://localhost:8000/api/v1/queue/upcoming?hours=24

# All pending
curl http://localhost:8000/api/v1/queue?status=scheduled

# Failed posts
curl http://localhost:8000/api/v1/queue?status=failed
```

### Retry Failed Post

```bash
curl -X POST http://localhost:8000/api/v1/queue/{queue_id}/retry
```

### Cancel Scheduled Post

```bash
curl -X DELETE http://localhost:8000/api/v1/queue/{queue_id}
```

---

## 💬 CHAT SERVICE

### Send Message (Test)

```bash
curl -X POST http://localhost:8001/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "character_id": "sophia_chen",
    "message": "Hey! How are you doing?",
    "platform": "web"
  }'
```

### Get Conversation History

```bash
curl http://localhost:8001/api/v1/conversations/{user_id}/{character_id}?limit=50
```

### Get User Stats

```bash
curl http://localhost:8001/api/v1/users/{user_id}/stats
```

### Check User Tier

```bash
curl http://localhost:8001/api/v1/users/{user_id}/tier
```

### Upgrade User Manually

```bash
curl -X POST http://localhost:8001/api/v1/users/{user_id}/upgrade \
  -H "Content-Type: application/json" \
  -d '{
    "tier": "premium",
    "duration_days": 30
  }'
```

### Add Message Credits

```bash
curl -X POST http://localhost:8001/api/v1/users/{user_id}/credits \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 100
  }'
```

---

## 📊 ANALYTICS

### Get Character Performance

```bash
curl http://localhost:8000/api/v1/analytics/character/{character_id}?days=30
```

### Get Post Analytics

```bash
curl http://localhost:8000/api/v1/analytics/post/{content_id}
```

### Get Revenue Stats

```bash
curl http://localhost:8001/api/v1/analytics/revenue?days=30
```

### Get User Engagement

```bash
curl http://localhost:8001/api/v1/analytics/engagement/{character_id}?days=7
```

### Export Analytics

```bash
curl http://localhost:8000/api/v1/analytics/export/{character_id} \
  --output analytics.csv
```

---

## 🛠️ TROUBLESHOOTING

### Check API Costs

```bash
curl http://localhost:8000/api/v1/costs/daily
```

### Database Queries

```bash
# Recent posts
docker-compose exec postgres psql -U postgres -d aimodel -c \
  "SELECT id, caption, status, created_at FROM generated_content ORDER BY created_at DESC LIMIT 10;"

# Queue status
docker-compose exec postgres psql -U postgres -d aimodel -c \
  "SELECT platform, status, COUNT(*) FROM posting_queue GROUP BY platform, status;"

# User stats
docker-compose exec postgres psql -U postgres -d aimodel -c \
  "SELECT tier, COUNT(*) FROM users GROUP BY tier;"
```

### Redis Operations

```bash
# Check keys
docker-compose exec redis redis-cli KEYS "*"

# Check queue size
docker-compose exec redis redis-cli LLEN "content:queue"

# Check cache
docker-compose exec redis redis-cli GET "user:123:tier"

# Flush cache (CAUTION)
docker-compose exec redis redis-cli FLUSHALL
```

### Restart Service

```bash
# Single service
docker-compose restart content-api
docker-compose restart telegram-bot

# Rebuild service
docker-compose up -d --build content-api
```

### Clear Failed Jobs

```bash
# SQL
docker-compose exec postgres psql -U postgres -d aimodel -c \
  "DELETE FROM posting_queue WHERE status='failed' AND created_at < NOW() - INTERVAL '7 days';"
```

### Reset Character

```bash
# CAUTION: This deletes all content and analytics
curl -X POST http://localhost:8000/api/v1/character/{character_id}/reset \
  -H "Content-Type: application/json" \
  -d '{"confirm": true}'
```

---

## 🔑 ENVIRONMENT VARIABLES

### Most Important Variables

```bash
# In .env file
REPLICATE_API_TOKEN=r8_xxxxx
OPENAI_API_KEY=sk-proj-xxxxx
ANTHROPIC_API_KEY=sk-ant-xxxxx

INSTAGRAM_ACCESS_TOKEN=IGQWRxxxxx
INSTAGRAM_ACCOUNT_ID=178xxxxx

TELEGRAM_BOT_TOKEN=123456:ABCxxx
DISCORD_BOT_TOKEN=MTxxxxx

STRIPE_SECRET_KEY=sk_live_xxxxx
STRIPE_WEBHOOK_SECRET=whsec_xxxxx

DATABASE_URL=postgresql://postgres:password@postgres:5432/aimodel
REDIS_URL=redis://redis:6379
```

### Reload Environment

```bash
# After changing .env
docker-compose down
docker-compose up -d
```

---

## 🎯 COMMON WORKFLOWS

### Morning Routine (Check System)

```bash
#!/bin/bash
# morning-check.sh

echo "=== System Health ==="
docker-compose ps

echo -e "\n=== Today's Queue ==="
curl -s http://localhost:8000/api/v1/queue/upcoming?hours=24 | jq '.count'

echo -e "\n=== Yesterday's Performance ==="
curl -s http://localhost:8000/api/v1/analytics/daily | jq '.'

echo -e "\n=== Current Costs ==="
curl -s http://localhost:8000/api/v1/costs/daily | jq '.'

echo -e "\n=== Chat Activity ==="
curl -s http://localhost:8001/api/v1/analytics/messages?hours=24 | jq '.'
```

### Generate Week's Content

```bash
#!/bin/bash
# generate-week.sh

CHARACTER_ID="your_character_id"

for day in {0..6}; do
  DATE=$(date -u -d "+$day days" '+%Y-%m-%dT12:00:00Z')
  
  echo "Generating content for $DATE"
  
  curl -X POST http://localhost:8000/api/v1/generate/batch \
    -H "Content-Type: application/json" \
    -d "{
      \"character_id\": \"$CHARACTER_ID\",
      \"count\": 3,
      \"scheduled_date\": \"$DATE\"
    }"
  
  sleep 5
done

echo "Week's content generated!"
```

### Backup Database

```bash
#!/bin/bash
# backup-db.sh

BACKUP_DIR="./backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

docker-compose exec -T postgres pg_dump -U postgres aimodel > \
  "$BACKUP_DIR/aimodel_$DATE.sql"

echo "Backup saved to $BACKUP_DIR/aimodel_$DATE.sql"
```

### Monitor Costs

```bash
#!/bin/bash
# monitor-costs.sh

THRESHOLD=50  # Daily cost threshold in dollars

COST=$(curl -s http://localhost:8000/api/v1/costs/daily | jq -r '.total')

if (( $(echo "$COST > $THRESHOLD" | bc -l) )); then
  echo "WARNING: Daily costs ($COST) exceed threshold ($THRESHOLD)"
  # Send alert via Discord/Slack/Email
  curl -X POST $DISCORD_WEBHOOK_URL \
    -H "Content-Type: application/json" \
    -d "{\"content\": \"⚠️ Daily costs: \$$COST (threshold: \$$THRESHOLD)\"}"
fi
```

---

## 📱 MOBILE SHORTCUTS

### iOS Shortcuts

```javascript
// Add to iOS Shortcuts app

// "Generate Post"
{
  "action": "URL",
  "method": "POST",
  "url": "http://YOUR_DOMAIN/api/v1/generate/post",
  "body": {
    "character_id": "sophia_chen",
    "quality": "standard"
  }
}

// "Check Queue"
{
  "action": "URL",
  "method": "GET",
  "url": "http://YOUR_DOMAIN/api/v1/queue/upcoming?hours=24"
}

// "Daily Stats"
{
  "action": "URL",
  "method": "GET",
  "url": "http://YOUR_DOMAIN/api/v1/analytics/daily"
}
```

---

## 🔐 SECURITY COMMANDS

### Rotate API Keys

```bash
# 1. Generate new key from provider
# 2. Update .env
nano .env

# 3. Test new key
curl https://api.replicate.com/v1/models \
  -H "Authorization: Bearer NEW_TOKEN"

# 4. Restart services
docker-compose restart
```

### Check for Exposed Secrets

```bash
# Scan for exposed secrets
git secrets --scan

# Check .env is in .gitignore
cat .gitignore | grep .env
```

### Update Dependencies

```bash
# Pull latest images
docker-compose pull

# Rebuild services
docker-compose up -d --build
```

---

## 📞 SUPPORT COMMANDS

### Generate Debug Report

```bash
#!/bin/bash
# debug-report.sh

echo "=== System Info ===" > debug-report.txt
docker version >> debug-report.txt
docker-compose version >> debug-report.txt

echo -e "\n=== Service Status ===" >> debug-report.txt
docker-compose ps >> debug-report.txt

echo -e "\n=== Recent Logs ===" >> debug-report.txt
docker-compose logs --tail=100 >> debug-report.txt

echo -e "\n=== Database Status ===" >> debug-report.txt
docker-compose exec -T postgres psql -U postgres -d aimodel -c "\dt" >> debug-report.txt

echo "Debug report saved to debug-report.txt"
```

### Test All APIs

```bash
#!/bin/bash
# test-all-apis.sh

APIs=(
  "http://localhost:8000/health:Content API"
  "http://localhost:8001/health:Chat API"
  "http://localhost:5678/healthz:n8n"
  "http://localhost:3000/api/health:Grafana"
)

for api in "${APIs[@]}"; do
  IFS=':' read -r url name <<< "$api"
  
  if curl -s -f $url > /dev/null; then
    echo "✅ $name - OK"
  else
    echo "❌ $name - FAILED"
  fi
done
```

---

## 💡 PRO TIPS

### Use Aliases

```bash
# Add to ~/.bashrc or ~/.zshrc

alias ai-start='docker-compose up -d'
alias ai-stop='docker-compose down'
alias ai-logs='docker-compose logs -f'
alias ai-health='curl http://localhost:8000/health && curl http://localhost:8001/health'
alias ai-costs='curl -s http://localhost:8000/api/v1/costs/daily | jq'
alias ai-queue='curl -s http://localhost:8000/api/v1/queue/upcoming | jq'
```

### Watch Commands

```bash
# Monitor queue in real-time
watch -n 10 'curl -s http://localhost:8000/api/v1/queue?status=scheduled | jq ".count"'

# Monitor costs
watch -n 60 'curl -s http://localhost:8000/api/v1/costs/daily | jq'

# Monitor service health
watch -n 30 'docker-compose ps'
```

### Quick Database Queries

```bash
# Save to aliases
alias db-exec='docker-compose exec postgres psql -U postgres -d aimodel -c'

# Usage:
db-exec "SELECT COUNT(*) FROM generated_content WHERE status='ready';"
db-exec "SELECT * FROM posting_queue WHERE status='scheduled' ORDER BY scheduled_for LIMIT 5;"
```

---

**Last Updated**: 2025-01-XX  
**Version**: 1.0.0

For detailed documentation, see [README.md](./README.md)
