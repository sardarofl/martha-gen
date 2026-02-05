# BUG FIXES REQUIRED

## 1. Kling Video Model Error
**Error:** `{"title":"Invalid version or not permitted","detail":"The specified version does not exist"}`

**Problem:** The version hash I used was a placeholder/fake.

**Solution:** 
- Remove Kling until user gets correct version from Replicate
- OR use 'latest' tag (may not work for all models)
- User needs to visit https://replicate.com/kwaivgi/kling-v2.5-turbo-pro/api and get actual version hash

## 2. Add Nano Banana Model
**URL:** https://replicate.com/google/nano-banana

**Features:**
- Character consistency with reference images
- Upload a reference image, get consistent generations
- Good quality results

**Need to:**
- Add to VIDEO_MODELS dict
- Add to admin panel options
- Add reference image upload support
- Update generation code to use reference image

## 3. Show Full Prompt (Not Truncated)
**Current:** `prompt[:60] + '...'` in server.py line ~298
**Fix:** Return full prompt string
**Also update:** Dashboard JavaScript to display full text with word-wrap

## 4. Navigation Links Missing
**Pages affected:** index.html, admin.html, hashtags.html, gallery.html
**Fix:** Add consistent navigation bar to ALL pages:
- 🏠 Dashboard (/)
- 🖼️ Gallery (/gallery.html)  
- #️⃣ Hashtags (/hashtags.html)
- ⚙️ Admin (/admin.html)

## FILES TO MODIFY:
1. server.py - Fix video models, show full prompts
2. index.html - Add nav, show full prompts
3. admin.html - Add nav, add Nano Banana option
4. hashtags.html - Add nav
5. gallery.html - Add nav
