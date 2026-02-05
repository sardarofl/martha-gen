# Manual Image Upload Guide

## Problem
The automatic upload/conversion is having issues. Here are reliable alternatives:

## Option 1: Upload Directly to Replicate (Easiest)

1. Go to: https://replicate.com/upload
2. Upload your image
3. Copy the URL (looks like: `https://replicate.delivery/xezq/...`)
4. Paste in Admin Panel → "Paste URL manually"

## Option 2: Use Imgur

1. Go to: https://imgur.com/upload
2. Upload image (no account needed)
3. Right-click image → "Copy image address"
4. URL looks like: `https://i.imgur.com/XXXXX.jpg`
5. Paste in Admin Panel

## Option 3: Use PostImages (No expiration)

1. Go to: https://postimages.org
2. Upload image
3. Select "Direct link" 
4. Copy URL
5. Paste in Admin Panel

## Option 4: Catbox (Simple & Fast)

1. Go to: https://catbox.moe
2. Upload image
3. Copy the direct URL
4. Paste in Admin Panel

## For Character Consistency

Once you have a public URL:
1. Go to http://localhost:5000/admin.html
2. Scroll to "📸 Reference Image"
3. Paste URL in "Option 4: Paste URL manually"
4. Save Settings
5. Select "Nano Banana" model
6. Generate!

## Note

The uploaded image should be:
- A clear face shot of Nour
- Good lighting
- Similar to the style you want to generate
- Publicly accessible (starts with https://)
