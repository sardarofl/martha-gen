# Testing Your AI Content Factory

## Quick Test (2 minutes)

Run the automated test:
```bash
python3 test_replicate_gemini.py
```

Expected output:
- ✅ Replicate: Image generation works
- ✅ Gemini: Caption generation works

---

## Manual Test with curl

### Test 1: Replicate Image Generation

```bash
# Set your token
export REPLICATE_TOKEN=YOUR_REPLICATE_TOKEN_HERE

# Create prediction
curl -X POST https://api.replicate.com/v1/predictions \
  -H "Authorization: Bearer $REPLICATE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "version": "black-forest-labs/flux-schnell",
    "input": {
      "prompt": "professional photo of Sophia Chen, 24 year old Asian fitness model, gym setting, natural lighting, photorealistic",
      "num_outputs": 1,
      "aspect_ratio": "4:5"
    }
  }'
```

**Expected:** JSON response with `"status": "starting"` and an `id`

Check your image at: https://replicate.com/p/{id}

---

### Test 2: Gemini Caption Generation

```bash
# Set your key
export GEMINI_KEY=YOUR_GEMINI_API_KEY

# Generate caption
curl "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=$GEMINI_KEY" \
  -H 'Content-Type: application/json' \
  -X POST \
  -d '{
    "contents": [{
      "role": "user",
      "parts": [{"text": "Write a flirty Instagram caption about gym workout. Under 150 chars, 2-3 emojis."}]
    }]
  }'
```

**Expected:** JSON with caption in `candidates[0].content.parts[0].text`

---

## Start n8n & Import Workflow

```bash
# 1. Start Docker containers
docker-compose up -d

# 2. Check status (all should be "Up")
docker-compose ps

# 3. Open n8n in browser
# http://localhost:5678
# Login: admin / changeme123

# 4. Import workflow:
# - Click "Workflows" (left sidebar)
# - Click "Import from File"
# - Select: workflow-gemini-replicate.json
# - Click "Import"

# 5. Add Replicate credential:
# - Click "Generate Image (Replicate)" node
# - Click "Create credential"
# - Select "Header Auth"
# - Header Name: Authorization
# - Header Value: Bearer YOUR_REPLICATE_TOKEN_HERE
# - Save

# 6. Execute workflow:
# - Click "Execute Workflow" (top right)
# - Wait 15-30 seconds
# - Check output in "Log Output" node
```

---

## Troubleshooting

### Replicate says "Insufficient credit"
```
Go to: https://replicate.com/account/billing#billing
Add $5-10 credit
Wait 2-3 minutes
Try again
```

### Gemini says "API key invalid"
```
Check the key in .env file
Make sure no extra spaces
Regenerate at: https://aistudio.google.com/app/apikey
```

### Docker won't start
```
# Check if ports are free
lsof -i :5678
lsof -i :5432

# Stop any existing containers
docker-compose down

# Start fresh
docker-compose up -d
```

### n8n shows "Connection refused"
```
# Wait 30 seconds for services to start
docker-compose logs n8n

# Check for errors
docker-compose logs -f
```

---

## Next Steps After Testing

✅ APIs working → Import workflow → Add credentials → Execute

Then:
- Activate schedule (runs every 6 hours automatically)
- Add Instagram posting (PART1 in blueprint)
- Add chat monetization (PART3 in blueprint)

---

## Your Workflow

- **Trigger:** Every 6 hours
- **Action 1:** Generate image (Replicate ~$0.003)
- **Action 2:** Generate caption (Gemini ~$0.00005)
- **Action 3:** Log output
- **Output:** Image URL + caption + hashtags

**Daily cost:** ~4 posts × $0.003 = **~$0.012/day = $0.36/month**
