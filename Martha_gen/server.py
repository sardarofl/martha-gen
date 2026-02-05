#!/usr/bin/env python3
"""
AI Content Dashboard - RESTRUCTURED
Settings from DB are actually USED
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import requests
import random
import time
import os
import sqlite3
from datetime import datetime
from caption_system import CAPTION_TEMPLATES, get_random_caption_style, format_caption_english, get_caption_by_topic

app = Flask(__name__)
CORS(app)

DB_PATH = os.path.join(os.path.dirname(__file__), 'posts.db')
UPLOADS_DIR = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(UPLOADS_DIR, exist_ok=True)

# Local file storage helper
def download_to_local(url, filename_prefix):
    """Download a file from URL to local storage and return local path"""
    try:
        if not url or url.startswith('/uploads/'):
            return url  # Already local or empty
        
        # Download the file
        response = requests.get(url, timeout=30)
        if response.status_code != 200:
            print(f"Failed to download {url}: {response.status_code}")
            return url  # Return original URL on failure
        
        # Generate filename
        ext = '.jpg'
        if 'video' in response.headers.get('content-type', ''):
            ext = '.mp4'
        elif url.endswith('.webp'):
            ext = '.webp'
        elif url.endswith('.png'):
            ext = '.png'
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{filename_prefix}_{timestamp}_{random.randint(1000, 9999)}{ext}"
        filepath = os.path.join(UPLOADS_DIR, filename)
        
        # Save file
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        local_url = f"/uploads/{filename}"
        print(f"Downloaded to local: {local_url}")
        return local_url
        
    except Exception as e:
        print(f"Error downloading file: {e}")
        return url  # Return original URL on error

# DEFAULT SETTINGS - Used if DB is empty
DEFAULTS = {
    'image_model': 'black-forest-labs/flux-schnell',
    'video_model': 'svd',
    'character_name': 'Nour 2amar',
    'character_age': '24',
    'character_area': 'Tagammo3',
    'replicate_token': 'YOUR_REPLICATE_TOKEN',
    'gemini_token': 'YOUR_GEMINI_API_KEY'
}

def init_db():
    """Init database with all tables including consistency"""
    conn = sqlite3.connect(DB_PATH)
    
    # Posts table
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prediction_id TEXT UNIQUE,
            character_id TEXT,
            character_name TEXT,
            image_url TEXT,
            caption TEXT,
            hashtags TEXT,
            full_post TEXT,
            style TEXT,
            setting TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'active'
        );
        
        CREATE TABLE IF NOT EXISTS hashtag_sets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT,
            hashtags TEXT,
            source TEXT DEFAULT 'manual',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE IF NOT EXISTS admin_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_key TEXT UNIQUE,
            setting_value TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE IF NOT EXISTS character_references (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            character_id TEXT,
            reference_type TEXT,
            reference_image_url TEXT,
            description TEXT,
            seed INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE IF NOT EXISTS videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prediction_id TEXT UNIQUE,
            post_id INTEGER,
            image_url TEXT,
            video_url TEXT,
            model_used TEXT,
            status TEXT DEFAULT 'processing',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (post_id) REFERENCES posts(id)
        );
        
        CREATE TABLE IF NOT EXISTS scheduled_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER,
            image_url TEXT NOT NULL,
            video_url TEXT,
            caption TEXT,
            hashtags TEXT,
            content_type TEXT DEFAULT 'post',
            scheduled_date DATE NOT NULL,
            scheduled_time TIME NOT NULL,
            status TEXT DEFAULT 'active',
            instagram_post_id TEXT,
            posted_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (post_id) REFERENCES posts(id)
        );
        
        CREATE TABLE IF NOT EXISTS instagram_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            access_token TEXT,
            page_id TEXT,
            instagram_account_id TEXT,
            username TEXT,
            is_connected INTEGER DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        INSERT OR IGNORE INTO instagram_settings (id) VALUES (1);
    ''')
    
    # Insert defaults if empty
    for key, value in DEFAULTS.items():
        conn.execute('''
            INSERT OR IGNORE INTO admin_settings (setting_key, setting_value)
            VALUES (?, ?)
        ''', (key, value))
    
    # Insert consistency defaults
    consistency_defaults = [
        ('consistency_mode', 'off'),
        ('consistency_strength', '0.7'),
        ('character_seed', '123456'),
        ('use_reference_image', 'false'),
        ('reference_image_url', '')
    ]
    for key, value in consistency_defaults:
        conn.execute('''
            INSERT OR IGNORE INTO admin_settings (setting_key, setting_value)
            VALUES (?, ?)
        ''', (key, value))
    
    conn.commit()
    conn.close()
    print("✅ Database initialized with defaults")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_setting(key):
    """Get setting from DB or return default"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT setting_value FROM admin_settings WHERE setting_key = ?', (key,))
        row = cursor.fetchone()
        conn.close()
        return row['setting_value'] if row else DEFAULTS.get(key)
    except:
        return DEFAULTS.get(key)

def set_setting(key, value):
    """Save setting to DB"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO admin_settings (setting_key, setting_value, updated_at)
        VALUES (?, ?, ?)
        ON CONFLICT(setting_key) DO UPDATE SET
            setting_value = excluded.setting_value,
            updated_at = excluded.updated_at
    ''', (key, value, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_character():
    """Get character from settings"""
    return {
        'name': get_setting('character_name'),
        'age': get_setting('character_age'),
        'area': get_setting('character_area')
    }

# VIDEO MODELS CONFIG
VIDEO_MODELS = {
    'svd': {
        'name': 'Stable Video Diffusion',
        'version': 'stability-ai/stable-video-diffusion:3f0457e4619daac51203dedb472816fd4af51f3149fa7a9e0b5ffcf1b8172438',
        'input_key': 'input_image',
        'params': {'frames': 14, 'fps': 6, 'motion_bucket_id': 127, 'cond_aug': 0.02},
        'quality': 'Standard',
        'cost': '$0.02/sec'
    },
    'kling-v2.5': {
        'name': 'Kling v2.5 Turbo Pro',
        'version': 'kwaivgi/kling-v2.5-turbo-pro:18f41bfca7f1997ce37b04b407152c385c9159095681a6f5a4ff47718bc25a57',
        'input_key': 'start_image',  # Kling uses 'start_image' not 'input_image'
        'params': {'duration': 5, 'aspect_ratio': '9:16'},  # 9:16 for vertical video
        'quality': 'Very High',
        'cost': '$0.04/sec'
    }
}

# IMAGE MODELS - Nano Banana supports reference images for character consistency
IMAGE_MODELS = {
    'nano-banana': {
        'name': 'Nano Banana (Character Consistency)',
        'version': 'google/nano-banana:5e31cf47731ae47ad893b06bcab9ded481c687c8981563708a248b3245439db1',
        'supports_reference': True,
        'cost': '$0.02/img',
        'input_key': 'image_input'  # Nano Banana uses image_input array
    }
}

# ROUTES
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/admin.html')
def admin():
    return send_from_directory('.', 'admin.html')

@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    """Serve uploaded files"""
    upload_dir = os.path.join(os.path.dirname(__file__), 'uploads')
    return send_from_directory(upload_dir, filename)

@app.route('/hashtags.html')
def hashtags():
    return send_from_directory('.', 'hashtags.html')

@app.route('/gallery.html')
def gallery():
    return send_from_directory('.', 'gallery.html')

@app.route('/schedule.html')
def schedule():
    return send_from_directory('.', 'schedule.html')

@app.route('/generator.html')
def generator():
    return send_from_directory('.', 'generator.html')

# API: Get settings (for admin panel)
@app.route('/api/admin/settings', methods=['GET'])
def get_settings():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT setting_key, setting_value FROM admin_settings')
    rows = cursor.fetchall()
    conn.close()
    
    settings = {row['setting_key']: row['setting_value'] for row in rows}
    
    # Add available models info
    settings['_available'] = {
        'image_models': {
            'black-forest-labs/flux-schnell': {'name': 'FLUX Schnell', 'cost': '$0.003/img', 'quality': 'Good'},
            'black-forest-labs/flux-dev': {'name': 'FLUX Dev', 'cost': '$0.03/img', 'quality': 'Better'},
            'stability-ai/sdxl': {'name': 'SDXL', 'cost': '$0.01/img', 'quality': 'Standard'},
            'google/imagen-4': {'name': 'Imagen 4 (Google)', 'cost': '$0.04/img', 'quality': 'Excellent'},
            'google/nano-banana': {'name': 'Nano Banana (Character Consistency)', 'cost': '$0.02/img', 'quality': 'High', 'supports_reference': True}
        },
        'video_models': {
            'svd': {'name': 'Stable Video Diffusion', 'cost': '$0.02/sec', 'quality': 'Standard'},
            'kling-v2.5': {'name': 'Kling v2.5 Turbo Pro', 'cost': '$0.04/sec', 'quality': 'Very High'}
        }
    }
    
    return jsonify({'success': True, 'settings': settings})

# API: Save settings (from admin panel)
@app.route('/api/admin/settings', methods=['POST'])
def save_settings():
    data = request.get_json()
    
    for key, value in data.items():
        if not key.startswith('_'):
            set_setting(key, value)
    
    return jsonify({'success': True, 'message': 'Settings saved to database'})

# API: Preview prompt before generation
@app.route('/api/generate/preview', methods=['POST'])
def preview_prompt():
    """Generate a preview prompt for the user to edit"""
    try:
        char = get_character()
        reference_image_url = get_setting('reference_image_url')
        
        # Random content
        styles = ['yoga leggings', 'linen pants', 'blazer', 'maxi dress', 'pilates suit']
        settings_list = ['yoga studio', 'Tagammo3 rooftop', 'New Cairo cafe', 'Nile corniche', 'healthy restaurant']
        style = random.choice(styles)
        setting = random.choice(settings_list)
        
        # Get custom prompt template from settings
        custom_template = get_setting('image_prompt_template')
        
        if custom_template and custom_template.strip():
            prompt = custom_template.format(
                name=char['name'],
                age=char['age'],
                area=char['area'],
                style=style,
                setting=setting
            )
            if reference_image_url:
                prompt += " EXACT SAME PERSON as reference image, same face, consistent features."
        else:
            if reference_image_url:
                prompt = f"professional photo of {char['name']}, {char['age']} year old Egyptian woman from {char['area']}, EXACT SAME PERSON as reference image, same face, consistent features, wearing {style}, at {setting}, natural lighting, photorealistic, 8k"
            else:
                prompt = f"professional photo of {char['name']}, {char['age']} year old Egyptian woman from {char['area']}, wearing {style}, at {setting}, natural lighting, photorealistic, 8k"
        
        return jsonify({
            'success': True,
            'prompt': prompt,
            'style': style,
            'setting': setting
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Generate post (USES SETTINGS FROM DB)
@app.route('/api/generate', methods=['POST'])
def generate():
    try:
        char = get_character()
        image_model_setting = get_setting('image_model')
        reference_image_url = get_setting('reference_image_url')
        
        # Map model names to full version strings
        MODEL_VERSIONS = {
            'black-forest-labs/flux-schnell': 'black-forest-labs/flux-schnell',
            'black-forest-labs/flux-dev': 'black-forest-labs/flux-dev',
            'stability-ai/sdxl': 'stability-ai/sdxl',
            'google/imagen-4': 'google/imagen-4',
            'google/nano-banana': 'google/nano-banana:5e31cf47731ae47ad893b06bcab9ded481c687c8981563708a248b3245439db1'
        }
        
        image_model = MODEL_VERSIONS.get(image_model_setting, image_model_setting)
        
        # Random content (always generate these for DB storage)
        styles = ['yoga leggings', 'linen pants', 'blazer', 'maxi dress', 'pilates suit']
        settings_list = ['yoga studio', 'Tagammo3 rooftop', 'New Cairo cafe', 'Nile corniche', 'healthy restaurant']
        style = random.choice(styles)
        setting = random.choice(settings_list)
        
        # Get custom prompt template from settings (always needed for debug)
        custom_template = get_setting('image_prompt_template')
        
        # Get custom prompt from request if provided
        data = request.get_json() or {}
        custom_prompt = data.get('custom_prompt')
        
        if custom_prompt:
            # Use the user's custom prompt
            prompt = custom_prompt
        else:
            if custom_template and custom_template.strip():
                prompt = custom_template.format(
                    name=char['name'],
                    age=char['age'],
                    area=char['area'],
                    style=style,
                    setting=setting
                )
                if reference_image_url:
                    prompt += " EXACT SAME PERSON as reference image, same face, consistent features."
            else:
                if reference_image_url:
                    prompt = f"professional photo of {char['name']}, {char['age']} year old Egyptian woman from {char['area']}, EXACT SAME PERSON as reference image, same face, consistent features, wearing {style}, at {setting}, natural lighting, photorealistic, 8k"
                else:
                    prompt = f"professional photo of {char['name']}, {char['age']} year old Egyptian woman from {char['area']}, wearing {style}, at {setting}, natural lighting, photorealistic, 8k"
        
        # Determine aspect ratio based on model
        if 'imagen' in image_model.lower():
            aspect_ratio = '3:4'
        else:
            aspect_ratio = '4:5'
        
        # Build API input
        token = get_setting('replicate_token')
        headers = {'Authorization': f'Token {token}', 'Content-Type': 'application/json'}
        
        # Prepare input based on model and reference image
        api_input = {'prompt': prompt, 'num_outputs': 1, 'aspect_ratio': aspect_ratio}
        
        # Add reference image if available and model supports it
        if reference_image_url and 'nano-banana' in image_model.lower():
            # Nano Banana uses 'image_input' as an array of URLs
            api_input['image_input'] = [reference_image_url]
        elif reference_image_url and 'flux' in image_model.lower():
            # FLUX supports reference via prompt enhancement (already done in prompt)
            pass
        
        print(f"DEBUG: Using model version: {image_model}")
        print(f"DEBUG: API input: {api_input}")
        
        img_res = requests.post('https://api.replicate.com/v1/predictions',
            headers=headers,
            json={'version': image_model, 'input': api_input},
            timeout=30
        )
        
        print(f"DEBUG: Replicate response status: {img_res.status_code}")
        print(f"DEBUG: Replicate response: {img_res.text[:500]}")
        
        if img_res.status_code != 201:
            error_detail = img_res.text
            print(f"Replicate API Error: {error_detail}")
            return jsonify({'success': False, 'error': f'Replicate API Error: {error_detail}'}), 500
        
        pred_id = img_res.json()['id']
        
        # Poll for image
        for _ in range(30):
            time.sleep(2)
            poll = requests.get(f'https://api.replicate.com/v1/predictions/{pred_id}', headers=headers, timeout=30).json()
            if poll['status'] == 'succeeded':
                replicate_url = poll['output'][0] if isinstance(poll['output'], list) else poll['output']
                break
            elif poll['status'] == 'failed':
                return jsonify({'success': False, 'error': 'Image failed'}), 500
        else:
            return jsonify({'success': False, 'error': 'Timeout'}), 500
        
        # Download image to local storage
        image_url = download_to_local(replicate_url, f'nour_{post_id if "post_id" in locals() else "img"}')
        
        # Generate bilingual caption with variety
        gemini_key = get_setting('gemini_token')
        
        # Get topic from request or use random
        request_data = request.get_json() or {}
        topic = request_data.get('topic', 'general')
        
        # Get caption based on topic
        caption_template, caption_source = get_caption_by_topic(topic)
        
        # Format English caption with variables
        english_caption = caption_template.format(
            wellness='wellness',
            activity='yoga' if 'yoga' in style else 'wellness',
            location=char['area'],
            city='Cairo',
            setting=setting
        )
        
        # Translate to Arabic using Gemini
        translate_prompt = f"Translate this Instagram caption to Arabic (Egyptian dialect if possible). Keep it natural and short. Only return the Arabic translation:\n\n{english_caption}"
        
        trans_res = requests.post(
            f'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}',
            json={'contents': [{'role': 'user', 'parts': [{'text': translate_prompt}]}], 'generationConfig': {'maxOutputTokens': 200}},
            timeout=30
        )
        
        trans_data = trans_res.json()
        if 'candidates' in trans_data and trans_data['candidates']:
            arabic_caption = trans_data['candidates'][0]['content']['parts'][0]['text'].strip()
            # Clean up Arabic text
            arabic_caption = arabic_caption.replace('**', '').replace('"', '').strip()
        else:
            # Fallback translations
            fallback_translations = {
                'wellness': 'العافية',
                'yoga': 'اليوغا',
                'Cairo': 'القاهرة',
                'Tagammo3': 'التجمع',
            }
            arabic_caption = english_caption
            for en, ar in fallback_translations.items():
                arabic_caption = arabic_caption.replace(en, ar)
        
        # Combine bilingual caption
        caption = f"{english_caption}\n\n{arabic_caption}"
        
        # Hashtags (mix of English and Arabic)
        hashtags = '#cairo #egypt #wellness #lifestyle #explorepage #القاهرة #مصر #صحة #عافية'
        full_post = caption + '\n\n' + hashtags
        
        # Save to DB
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO posts (prediction_id, character_name, image_url, caption, hashtags, full_post, style, setting)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)''', (pred_id, char['name'], image_url, caption, hashtags, full_post, style, setting))
        post_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'post_id': post_id,
            'image_url': image_url,
            'caption': caption,
            'hashtags': hashtags,
            'full_post': full_post,
            'debug': {
                'image_model': image_model_setting,
                'image_model_version': image_model,
                'image_prompt': prompt,
                'caption_model': 'gemini-2.5-flash',
                'caption_topic': topic,
                'caption_source': caption_source,
                'english_caption': english_caption,
                'arabic_caption': arabic_caption,
                'character': char['name'],
                'reference_image_url': reference_image_url if reference_image_url else None,
                'reference_used': bool(reference_image_url),
                'custom_template_used': bool(custom_template and custom_template.strip()),
                'template_preview': custom_template[:100] + '...' if custom_template and len(custom_template) > 100 else custom_template
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Helper to upload local file to Replicate for video generation
def upload_file_to_replicate(filepath, token):
    """Upload a local file to Replicate's file hosting"""
    try:
        headers = {'Authorization': f'Token {token}'}
        with open(filepath, 'rb') as f:
            upload_res = requests.post(
                'https://api.replicate.com/v1/files',
                headers=headers,
                files={'content': (os.path.basename(filepath), f, 'image/jpeg')}
            )
        if upload_res.status_code == 201:
            upload_data = upload_res.json()
            return upload_data.get('urls', {}).get('get')
        return None
    except Exception as e:
        print(f"Error uploading file: {e}")
        return None

# API: Generate video (USES SETTINGS FROM DB)
@app.route('/api/generate/video', methods=['POST'])
def generate_video():
    try:
        data = request.get_json()
        image_url = data.get('image_url')
        if not image_url:
            return jsonify({'success': False, 'error': 'image_url required'}), 400
        
        video_model_id = get_setting('video_model')
        model = VIDEO_MODELS.get(video_model_id, VIDEO_MODELS['svd'])
        
        token = get_setting('replicate_token')
        headers = {'Authorization': f'Token {token}', 'Content-Type': 'application/json'}
        
        # If using local file, upload to Replicate first for video models
        video_image_url = image_url
        print(f"DEBUG: Received image_url: {image_url}")
        if image_url.startswith('/uploads/'):
            # Local file - upload to Replicate
            local_path = os.path.join(UPLOADS_DIR, os.path.basename(image_url))
            print(f"DEBUG: Local path: {local_path}, exists: {os.path.exists(local_path)}")
            if os.path.exists(local_path):
                replicate_url = upload_file_to_replicate(local_path, token)
                print(f"DEBUG: Replicate URL: {replicate_url}")
                if replicate_url:
                    video_image_url = replicate_url
                    print(f"DEBUG: Using Replicate URL: {replicate_url}")
                else:
                    return jsonify({'success': False, 'error': 'Failed to upload image for video generation'}), 500
            else:
                return jsonify({'success': False, 'error': 'Local image file not found'}), 404
        
        input_data = {model['input_key']: video_image_url}
        input_data.update(model['params'])
        
        # Get custom video prompt from request or use default
        custom_video_prompt = data.get('prompt', 'woman moving naturally, realistic motion, high quality video')
        
        # Kling requires a prompt field
        if 'kling' in video_model_id.lower():
            input_data['prompt'] = custom_video_prompt
        
        print(f"DEBUG Video: Using model {video_model_id}")
        print(f"DEBUG Video: Prompt: {custom_video_prompt}")
        print(f"DEBUG Video: Input data {input_data}")
        
        res = requests.post('https://api.replicate.com/v1/predictions',
            headers=headers,
            json={'version': model['version'], 'input': input_data},
            timeout=30
        )
        
        if res.status_code != 201:
            return jsonify({'success': False, 'error': res.text}), 500
        
        result = res.json()
        
        # Build debug info safely (not all models have same params)
        debug_info = {
            'model_used': model['name'],
            'model_id': video_model_id,
            'quality': model['quality']
        }
        if 'frames' in model['params']:
            debug_info['frames'] = model['params']['frames']
        if 'fps' in model['params']:
            debug_info['fps'] = model['params']['fps']
        if 'duration' in model['params']:
            debug_info['duration'] = model['params']['duration']
        
        return jsonify({
            'success': True,
            'prediction_id': result['id'],
            'debug': debug_info
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Check video status
@app.route('/api/video/status/<prediction_id>', methods=['GET'])
def video_status(prediction_id):
    try:
        token = get_setting('replicate_token')
        headers = {'Authorization': f'Token {token}'}
        
        res = requests.get(f'https://api.replicate.com/v1/predictions/{prediction_id}', headers=headers, timeout=30)
        data = res.json()
        
        output = None
        if data['status'] == 'succeeded':
            output = data.get('output')
            if isinstance(output, list):
                output = output[0]
        
        return jsonify({
            'success': True,
            'status': data['status'],
            'video_url': output,
            'error': data.get('error')
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Save video to gallery
@app.route('/api/videos', methods=['POST'])
def save_video():
    """Save a generated video to the gallery with local storage"""
    try:
        data = request.get_json()
        video_url = data['video_url']
        
        # Download video to local storage
        local_video_url = download_to_local(video_url, f'video_{data.get("post_id", "vid")}')
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO videos (prediction_id, post_id, image_url, video_url, model_used, status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (data['prediction_id'], data.get('post_id'), data.get('image_url'), 
              local_video_url, data.get('model_used', 'svd'), data.get('status', 'completed')))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'video_url': local_video_url})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Get all videos
@app.route('/api/videos', methods=['GET'])
def get_videos():
    """Get all generated videos"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM videos ORDER BY created_at DESC')
        videos = cursor.fetchall()
        conn.close()
        return jsonify({'success': True, 'videos': [dict(v) for v in videos]})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Delete video
@app.route('/api/videos/<int:video_id>', methods=['DELETE'])
def delete_video(video_id):
    """Delete a video from gallery"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM videos WHERE id = ?', (video_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Get posts
@app.route('/api/posts', methods=['GET'])
def get_posts():
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM posts WHERE status = "active" ORDER BY created_at DESC LIMIT 50')
        posts = cursor.fetchall()
        conn.close()
        
        return jsonify({
            'success': True,
            'posts': [dict(p) for p in posts],
            'total': len(posts)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Delete post
@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    """Soft delete a post by setting status to deleted"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('UPDATE posts SET status = "deleted" WHERE id = ?', (post_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Stats
@app.route('/api/stats', methods=['GET'])
def stats():
    char = get_character()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) as count FROM posts WHERE status = "active"')
    total = cursor.fetchone()['count']
    conn.close()
    
    return jsonify({
        'character': char['name'],
        'total_posts': total,
        'cost': round(total * 0.003, 3)
    })

# API: Character Consistency
@app.route('/api/consistency/references', methods=['GET'])
def get_references():
    """Get character reference images"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM character_references ORDER BY created_at DESC')
        refs = cursor.fetchall()
        conn.close()
        
        return jsonify({
            'success': True,
            'references': [dict(r) for r in refs]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/consistency/references', methods=['POST'])
def add_reference():
    """Add character reference image"""
    try:
        data = request.get_json()
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO character_references (character_id, reference_type, reference_image_url, description, seed)
            VALUES (?, ?, ?, ?, ?)
        ''', (data.get('character_id', 'nour_2amar'), data.get('type', 'face'), 
              data.get('url'), data.get('description'), data.get('seed')))
        conn.commit()
        ref_id = cursor.lastrowid
        conn.close()
        
        # Enable reference image mode
        set_setting('use_reference_image', 'true')
        set_setting('reference_image_url', data.get('url'))
        
        return jsonify({'success': True, 'id': ref_id})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/consistency/tips', methods=['GET'])
def get_consistency_tips():
    """Get character consistency tips"""
    return jsonify({
        'success': True,
        'tips': [
            'Use detailed physical descriptions in prompts',
            'Save reference images for consistent face/body',
            'Use consistent seed numbers',
            'Include "same woman", "consistent features" in prompts',
            'Generate multiple images, pick best as reference'
        ],
        'prompt_template': 'Portrait of {name}, {age}-year-old Egyptian woman, EXACT SAME FACE as reference, long dark brown wavy hair, hazel brown eyes, slim athletic build, defined cheekbones, warm smile, wearing {outfit}, at {location}, consistent features, same person, photorealistic, 8k'
    })

# API: Get public image URLs from gallery for use as references
@app.route('/api/gallery/images', methods=['GET'])
def get_gallery_images():
    """Get list of public image URLs from posts for use as references"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT image_url FROM posts WHERE status = "active" ORDER BY created_at DESC LIMIT 20')
        images = [row['image_url'] for row in cursor.fetchall() if row['image_url']]
        conn.close()
        
        return jsonify({
            'success': True,
            'images': images,
            'count': len(images)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# TikTok Trend Research Integration
from tiktok_trends import TikTokTrendScraper

# API: Get daily TikTok trends for Egypt
@app.route('/api/tiktok/trends/daily', methods=['GET'])
def get_tiktok_daily():
    """Get daily TikTok trends for Egypt"""
    try:
        scraper = TikTokTrendScraper()
        trends = scraper.get_daily_report()
        return jsonify({'success': True, 'data': trends})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Get weekly TikTok trends for Egypt
@app.route('/api/tiktok/trends/weekly', methods=['GET'])
def get_tiktok_weekly():
    """Get weekly TikTok trends for Egypt with analysis"""
    try:
        scraper = TikTokTrendScraper()
        trends = scraper.get_weekly_report()
        return jsonify({'success': True, 'data': trends})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Get content ideas based on trends
@app.route('/api/tiktok/content-ideas', methods=['GET'])
def get_content_ideas():
    """Get AI-generated content ideas based on current trends"""
    try:
        scraper = TikTokTrendScraper()
        trends = scraper.get_trends()
        
        # Filter ideas by viral potential
        high_potential = [i for i in trends['content_ideas'] if i['viral_potential'] == 'HIGH']
        
        return jsonify({
            'success': True,
            'ideas': trends['content_ideas'],
            'high_potential': high_potential,
            'best_posting_times': trends['best_posting_times'],
            'viral_opportunities': trends['viral_opportunities']
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Upload file to Imgur and get public URL
@app.route('/api/upload/file', methods=['POST'])
def upload_file():
    """Upload a file from PC to Imgur and get public URL"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'Empty filename'}), 400
        
        # Read file content
        file_content = file.read()
        
        # Upload to Imgur (anonymous upload - no API key needed for basic uploads)
        imgur_headers = {'Authorization': 'Client-ID 546c25a59c58ad7'}  # Public client ID for demo
        imgur_res = requests.post(
            'https://api.imgur.com/3/image',
            headers=imgur_headers,
            files={'image': file_content}
        )
        
        if imgur_res.status_code != 200:
            # Fallback: Save locally and provide local URL
            import uuid
            filename = f"upload_{uuid.uuid4().hex[:8]}_{file.filename}"
            upload_dir = os.path.join(os.path.dirname(__file__), 'uploads')
            os.makedirs(upload_dir, exist_ok=True)
            filepath = os.path.join(upload_dir, filename)
            
            with open(filepath, 'wb') as f:
                f.write(file_content)
            
            local_url = f"/uploads/{filename}"
            return jsonify({
                'success': True,
                'url': local_url,
                'warning': 'Imgur upload failed. Saved locally. Use external service like imgur.com, postimages.org, or catbox.moe for permanent hosting.',
                'alternatives': [
                    {'name': 'Imgur', 'url': 'https://imgur.com/upload'},
                    {'name': 'PostImages', 'url': 'https://postimages.org'},
                    {'name': 'Catbox', 'url': 'https://catbox.moe'},
                    {'name': 'File.io', 'url': 'https://file.io'}
                ]
            })
        
        imgur_data = imgur_res.json()
        if imgur_data.get('success'):
            public_url = imgur_data['data']['link']
            return jsonify({
                'success': True,
                'url': public_url,
                'delete_hash': imgur_data['data'].get('deletehash'),
                'message': 'Image uploaded to Imgur successfully'
            })
        else:
            return jsonify({'success': False, 'error': 'Imgur upload failed'}), 500
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== SCHEDULING SYSTEM APIs ====================

# API: Add post to schedule
@app.route('/api/schedule', methods=['POST'])
def add_to_schedule():
    """Add a post to the scheduling queue"""
    try:
        data = request.get_json()
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO scheduled_posts (post_id, image_url, video_url, caption, hashtags, content_type, scheduled_date, scheduled_time, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('post_id'),
            data['image_url'],
            data.get('video_url'),
            data.get('caption', ''),
            data.get('hashtags', ''),
            data.get('content_type', 'post'),
            data['scheduled_date'],
            data['scheduled_time'],
            'active'
        ))
        schedule_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'schedule_id': schedule_id})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Get all scheduled posts
@app.route('/api/schedule', methods=['GET'])
def get_schedule():
    """Get all scheduled posts"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM scheduled_posts 
            WHERE status IN ('active', 'paused')
            ORDER BY scheduled_date, scheduled_time
        ''')
        posts = cursor.fetchall()
        conn.close()
        
        return jsonify({
            'success': True,
            'posts': [dict(p) for p in posts]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Update scheduled post
@app.route('/api/schedule/<int:schedule_id>', methods=['PUT'])
def update_schedule(schedule_id):
    """Update a scheduled post (caption, hashtags, date, time, status)"""
    try:
        data = request.get_json()
        
        conn = get_db()
        cursor = conn.cursor()
        
        # Build update query dynamically
        update_fields = []
        values = []
        
        if 'caption' in data:
            update_fields.append('caption = ?')
            values.append(data['caption'])
        if 'hashtags' in data:
            update_fields.append('hashtags = ?')
            values.append(data['hashtags'])
        if 'scheduled_date' in data:
            update_fields.append('scheduled_date = ?')
            values.append(data['scheduled_date'])
        if 'scheduled_time' in data:
            update_fields.append('scheduled_time = ?')
            values.append(data['scheduled_time'])
        if 'status' in data:
            update_fields.append('status = ?')
            values.append(data['status'])
        if 'content_type' in data:
            update_fields.append('content_type = ?')
            values.append(data['content_type'])
        
        if update_fields:
            query = f"UPDATE scheduled_posts SET {', '.join(update_fields)} WHERE id = ?"
            values.append(schedule_id)
            cursor.execute(query, values)
            conn.commit()
        
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Delete scheduled post
@app.route('/api/schedule/<int:schedule_id>', methods=['DELETE'])
def delete_schedule(schedule_id):
    """Delete a scheduled post"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM scheduled_posts WHERE id = ?', (schedule_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Generate week of content
@app.route('/api/schedule/generate-week', methods=['POST'])
def generate_week():
    """Generate a week of content (7 posts)"""
    try:
        data = request.get_json() or {}
        topics = data.get('topics', ['wellness', 'cairo', 'yoga', 'food', 'model', 'wellness', 'cairo'])
        
        generated = []
        
        # Calculate dates for next week
        from datetime import datetime, timedelta
        today = datetime.now()
        
        for i, topic in enumerate(topics[:7]):
            # Generate image
            preview_res = generate_preview()
            preview_data = preview_res.get_json()
            
            if preview_data.get('success'):
                generated.append({
                    'day': i + 1,
                    'topic': topic,
                    'prompt': preview_data.get('prompt', ''),
                    'style': preview_data.get('style', ''),
                    'setting': preview_data.get('setting', ''),
                    'scheduled_date': (today + timedelta(days=i+1)).strftime('%Y-%m-%d'),
                    'scheduled_time': '09:00' if i % 2 == 0 else '18:00'  # Morning/Evening posts
                })
        
        return jsonify({
            'success': True,
            'generated': generated,
            'count': len(generated)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Instagram Settings
@app.route('/api/instagram/settings', methods=['GET'])
def get_instagram_settings():
    """Get Instagram connection settings"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM instagram_settings WHERE id = 1')
        settings = cursor.fetchone()
        conn.close()
        
        if settings:
            return jsonify({
                'success': True,
                'settings': {
                    'is_connected': bool(settings['is_connected']),
                    'username': settings['username'],
                    'instagram_account_id': settings['instagram_account_id']
                }
            })
        return jsonify({'success': True, 'settings': {'is_connected': False}})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/instagram/settings', methods=['POST'])
def save_instagram_settings():
    """Save Instagram connection settings"""
    try:
        data = request.get_json()
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE instagram_settings 
            SET access_token = ?, page_id = ?, instagram_account_id = ?, username = ?, is_connected = ?
            WHERE id = 1
        ''', (
            data.get('access_token', ''),
            data.get('page_id', ''),
            data.get('instagram_account_id', ''),
            data.get('username', ''),
            1 if data.get('is_connected') else 0
        ))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Publish to Instagram (Manual for now)
@app.route('/api/instagram/publish/<int:schedule_id>', methods=['POST'])
def publish_to_instagram(schedule_id):
    """Mark a scheduled post as published"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE scheduled_posts 
            SET status = 'posted', posted_at = ?
            WHERE id = ?
        ''', (datetime.now().isoformat(), schedule_id))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: GPT-5.2 Prompt & Caption Generator
@app.route('/api/generate', methods=['POST'])
def generate_content():
    """Generate image prompts and captions using AI"""
    try:
        data = request.json
        gen_type = data.get('type', 'prompt')
        character = data.get('character', {})
        
        # Import OpenAI for GPT generation
        try:
            import openai
            
            # Get API key from environment
            api_key = os.environ.get('OPENAI_API_KEY', '')
            if not api_key:
                # Fall back to local generation
                return jsonify({
                    'success': False, 
                    'error': 'OpenAI API key not configured. Using local fallback.'
                }), 503
            
            openai.api_key = api_key
            
            if gen_type == 'prompt':
                # Generate image prompt
                content_type = data.get('contentType', 'lifestyle')
                vibe = data.get('vibe', 'peaceful')
                details = data.get('details', '')
                
                system_prompt = f"""You are an expert AI image prompt engineer specializing in creating photorealistic prompts for Instagram influencers.

Character Profile:
- Name: {character.get('name', 'Nour 2amar')}
- Age: {character.get('age', 21)}
- Ethnicity: {character.get('ethnicity', 'Egyptian')}
- Appearance: {character.get('hair', 'long dark brown wavy hair')}, {character.get('eyes', 'hazel brown eyes')}, {character.get('body', 'slim toned athletic body')}
- Style: {character.get('style', 'effortless chic, athleisure')}
- Location: {character.get('location', 'Tagammo3, New Cairo, Egypt')}
- Vibe: {character.get('nsfwLevel', 'suggestive')} (alluring but classy)

Create detailed, professional image generation prompts that would work with FLUX, Stable Diffusion, or Midjourney. Include:
- Subject description with character details
- Outfit/clothing details
- Setting/location details
- Lighting and atmosphere
- Camera angle and composition
- Quality modifiers

Respond with ONLY the prompt text, no explanations."""

                user_prompt = f"Create an image prompt for: {content_type} content with {vibe} vibe. Additional details: {details}"
                
                response = openai.ChatCompletion.create(
                    model="gpt-5-turbo",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.8,
                    max_tokens=500
                )
                
                result_prompt = response.choices[0].message.content.strip()
                
                return jsonify({
                    'success': True,
                    'result': {
                        'prompt': result_prompt,
                        'tips': 'Pro tip: Add "8k, photorealistic, professional photography" for best results'
                    }
                })
                
            elif gen_type == 'caption':
                # Generate caption
                topic = data.get('topic', 'lifestyle')
                tone = data.get('tone', 'casual')
                image_desc = data.get('imageDesc', '')
                cta = data.get('cta', 'none')
                
                system_prompt = f"""You are an expert Instagram caption writer specializing in wellness and lifestyle content.

Character Voice:
- Name: {character.get('name', 'Nour 2amar')}
- Age: {character.get('age', 21)}
- Location: {character.get('location', 'Tagammo3, Cairo')}
- Personality: {character.get('personality', 'warm, grounded, mindful, authentic')}
- Niche: Wellness, yoga, pilates, healthy living, Cairo lifestyle

Writing Style:
- Authentic and relatable
- Uses emojis naturally (2-4 per caption)
- Asks engaging questions
- Shares personal insights
- Mix of Arabic and English flavor
- Encouraging and positive

Create captions that feel genuine, not overly polished. Include line breaks for readability."""

                cta_text = {
                    'comment': 'End with an engaging question to encourage comments.',
                    'save': 'Include a reason to save this post.',
                    'share': 'Encourage sharing with a friend.',
                    'follow': 'Subtly encourage following.',
                    'dm': 'Invite DMs for more info.',
                    'none': 'No specific CTA needed.'
                }

                user_prompt = f"""Write an Instagram caption for:
Topic: {topic}
Tone: {tone}
Image description: {image_desc}
{cta_text.get(cta, '')}

Make it feel authentic to a 21-year-old Egyptian wellness influencer. Include relevant emojis."""

                response = openai.ChatCompletion.create(
                    model="gpt-5-turbo",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.8,
                    max_tokens=400
                )
                
                caption = response.choices[0].message.content.strip()
                
                # Generate hashtags
                hashtags = "#cairo #egypt #wellness #lifestyle #cairoblogger #egyptian #tagammo3 #newcairo #healthylifestyle #mindfulness #selfcare #fitness #wellnessjourney #health #motivation"
                
                return jsonify({
                    'success': True,
                    'result': {
                        'caption': caption,
                        'hashtags': hashtags
                    }
                })
                
            elif gen_type == 'both':
                # Generate both prompt and caption
                concept = data.get('concept', 'lifestyle')
                vibe = data.get('vibe', 'peaceful')
                details = data.get('details', '')
                
                # Generate prompt
                system_prompt = f"""You are an expert AI content creator for Instagram influencers.

Character: {character.get('name', 'Nour 2amar')}, {character.get('age', 21)}yo Egyptian, {character.get('hair', 'long dark brown wavy hair')}, {character.get('eyes', 'hazel brown eyes')}, {character.get('body', 'slim toned athletic body')}, {character.get('style', 'effortless chic')}, based in {character.get('location', 'Tagammo3, Cairo')}."""

                user_prompt = f"""Create BOTH an image generation prompt AND an Instagram caption for:
Concept: {concept}
Vibe: {vibe}
Details: {details}

Format your response exactly like this:
---PROMPT---
[image prompt here]
---CAPTION---
[caption here]"""

                response = openai.ChatCompletion.create(
                    model="gpt-5-turbo",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.8,
                    max_tokens=800
                )
                
                content = response.choices[0].message.content.strip()
                
                # Parse response
                prompt_match = content.split('---PROMPT---')
                caption_match = content.split('---CAPTION---')
                
                image_prompt = ""
                caption = ""
                
                if len(prompt_match) > 1:
                    prompt_part = prompt_match[1]
                    if '---CAPTION---' in prompt_part:
                        image_prompt = prompt_part.split('---CAPTION---')[0].strip()
                    else:
                        image_prompt = prompt_part.strip()
                
                if len(caption_match) > 1:
                    caption = caption_match[1].strip()
                
                hashtags = "#cairo #egypt #wellness #lifestyle #cairoblogger #egyptian #tagammo3 #newcairo #healthylifestyle #mindfulness #selfcare #fitness"
                
                return jsonify({
                    'success': True,
                    'result': {
                        'imagePrompt': image_prompt or content,
                        'caption': caption or 'Caption generation in progress...',
                        'hashtags': hashtags
                    }
                })
                
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'AI generation failed: {str(e)}. Using local fallback.'
            }), 503
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Generate caption (template-based, no API key needed)
@app.route('/api/generate-caption', methods=['POST'])
def generate_caption_api():
    """Generate Instagram caption using template system"""
    try:
        data = request.json
        topic = data.get('topic', 'wellness')
        style = data.get('style', 'inspirational')
        cta = data.get('cta', 'none')
        
        from caption_system import get_caption_by_topic, CAPTION_TEMPLATES, format_caption_english
        import random
        
        # Get base caption from topic
        caption, used_topic = get_caption_by_topic(topic)
        
        # If style is specified and different from topic, try to get style-specific
        if style in CAPTION_TEMPLATES and style != used_topic:
            template = random.choice(CAPTION_TEMPLATES[style])
            caption = format_caption_english(template, style, 'Cairo', 'Cairo')
        
        # Add CTA if requested
        ctas = {
            'comment': "\n\nWhat's your experience? Let me know in the comments! 👇",
            'save': "\n\nSave this for later when you need the reminder 💾",
            'follow': "\n\nFollow @nour.wellness.cairo for more wellness vibes ✨",
            'share': "\n\nTag someone who needs to see this! 💕"
        }
        
        if cta in ctas:
            caption += ctas[cta]
        
        # Generate hashtags
        hashtag_sets = [
            "#cairo #egypt #wellness #lifestyle #cairoblogger #egyptian #tagammo3 #newcairo #healthylifestyle #mindfulness #selfcare #fitness",
            "#cairo #egypt #wellness #yoga #lifestyle #cairospots #egyptiangirl #tagammo3 #mindful #selflove #motivation #health",
            "#cairo #egypt #lifestyle #ootd #fashion #cairoblogger #egyptian #newcairo #wellnessjourney #fitnessmotivation #healthy"
        ]
        hashtags = random.choice(hashtag_sets)
        
        return jsonify({
            'success': True,
            'caption': caption,
            'hashtags': hashtags,
            'topic': used_topic,
            'style': style
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    init_db()
    print("=" * 60)
    print("🚀 RESTRUCTURED SERVER - Settings from DB are USED")
    print("=" * 60)
    print("\nURLs:")
    print("  http://localhost:5000/       - Dashboard")
    print("  http://localhost:5000/admin.html - Admin Panel")
    print("\n" + "=" * 60)
    app.run(host='0.0.0.0', port=5000, debug=False)
