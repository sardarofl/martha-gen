# COMPREHENSIVE FIX PLAN

## 1. KLING VIDEO BUG
**Problem:** Fake/wrong version hash
**Solution:** Remove Kling from video options entirely until we get correct version
- It's causing errors and blocking video generation
- Keep only SVD which works

## 2. NANO BANANA (CHARACTER CONSISTENCY)
**What it is:** Google's image editing model - SUPPORTS REFERENCE IMAGES
**Use case:** Upload 1 image of Nour → all future generations look like her
**Add to:** Image models in admin panel
**API:** https://replicate.com/google/nano-banana

## 3. FULL PROMPT DISPLAY
**Current:** Server returns full prompt BUT dashboard might truncate
**Fix:** Check dashboard JavaScript and CSS for text truncation

## 4. NAVIGATION
**Need on ALL pages:**
- index.html ✅ (just added)
- admin.html ✅ (already has)
- hashtags.html ❌ (missing)
- gallery.html ❌ (missing)

## ACTUAL FILES TO FIX:
1. server.py - Remove Kling, add Nano Banana to IMAGE models
2. admin.html - Add Nano Banana option + reference image upload
3. hashtags.html - Add navigation
4. gallery.html - Add navigation
5. index.html - Check prompt display (word-wrap)
