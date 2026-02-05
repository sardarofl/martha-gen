# Martha_gen - AI Content Factory
✅ OpenAI disabled | ✅ Replicate + Gemini only

## Your API Keys (Configured)
- ✅ Replicate: r8_2t8D...O3ZnBqy (ADD CREDIT NEEDED)
- ✅ Gemini: YOUR_GEMINI_API_KEY (WORKING)

## Quick Start

### 1. Test Your APIs (Choose one)

**Option A: Automated test**
```bash
cd /home/ubuntu/clawd/Martha_gen
python3 test_replicate_gemini.py
```

**Option B: Manual test with curl**
```bash
# See HOW_TO_TEST.md for curl commands
cat HOW_TO_TEST.md
```

### 2. Start n8n
```bash
docker-compose up -d
docker-compose ps  # Check all services are "Up"
```

### 3. Open n8n Dashboard
```
http://localhost:5678
Login: admin / changeme123
```

### 4. Import Workflow
1. Click **"Workflows"** (left sidebar)
2. Click **"Import from File"**
3. Select: **workflow-gemini-replicate.json**
4. Click **Import**

### 5. Add Replicate Credential
1. Click **"Generate Image (Replicate)"** node
2. Click **"Create credential"**
3. Select **"Header Auth"**
4. Header Name: `Authorization`
5. Header Value: `Bearer YOUR_REPLICATE_TOKEN_HERE`
6. Click **Save**

### 6. Execute Test
1. Click **"Execute Workflow"** (top right)
2. Wait 15-30 seconds
3. Check output in **"Log Output"** node

---

## Files
- `.env` - API keys configured
- `workflow-gemini-replicate.json` - Main workflow (Gemini + Replicate)
- `test_replicate_gemini.py` - Test script
- `HOW_TO_TEST.md` - Detailed testing guide
- `characters/sophia_chen.json` - AI model profile

---

## Cost
- **Replicate images:** $0.003 each
- **Gemini captions:** ~$0.00005 each (basically free)
- **4 posts/day:** ~$0.36/month

---

## Troubleshooting
See `HOW_TO_TEST.md` section at bottom
