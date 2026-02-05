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

app = Flask(__name__)
CORS(app)

DB_PATH = os.path.join(os.path.dirname(__file__), 'posts.db')

# DEFAULT SETTINGS - Used if DB is empty
DEFAULTS = {
    'image_model': 'black-forest-labs/flux-schnell',
    'video_model': 'svd-xt',
    'character_name': 'Nour 2amar',
    'character_age': '24',
    'character_area': 'Tagammo3',
    'replicate_token': 'YOUR_REPLICATE_TOKEN',
    'gemini_token': 'YOUR_GEMINI_API_KEY'
}

def init_db():
    """Init database with all tables"""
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
    ''')
    
    # Insert defaults if empty
    for key, value in DEFAULTS.items():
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
        'name': 'SVD (Basic)',
        'version': 'stability-ai/stable-video-diffusion:3f0457e4619daac51203dedb472816fd4af51f3149fa7a9e0b5ffcf1b8172438',
        'input_key': 'input_image',
        'params': {'frames': 14, 'fps': 6, 'motion_bucket_id': 127, 'cond_aug': 0.02},
        'quality': 'Low',
        'cost': '$0.02/sec'
    },
    'svd-xt': {
        'name': 'SVD-XT (Better)',
        'version': 'stability-ai/stable-video-diffusion-img2vid:0f046f84b57c0147a553d761b6fa4bd7ed9d0338c0b0ae51911f100c1e666522',
        'input_key': 'input_image',
        'params': {'frames': 24, 'fps': 8, 'motion_bucket_id': 180, 'cond_aug': 0.02},
        'quality': 'Medium-High',
        'cost': '$0.03/sec'
    }
}

# ROUTES
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/admin.html')
def admin():
    return send_from_directory('.', 'admin.html')

@app.route('/hashtags.html')
def hashtags():
    return send_from_directory('.', 'hashtags.html')

@app.route('/gallery.html')
def gallery():
    return send_from_directory('.', 'gallery.html')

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
            'stability-ai/sdxl': {'name': 'SDXL', 'cost': '$0.01/img', 'quality': 'Standard'}
        },
        'video_models': {
            'svd': {'name': 'SVD (Basic)', 'cost': '$0.02/sec', 'quality': 'Low'},
            'svd-xt': {'name': 'SVD-XT (Better)', 'cost': '$0.03/sec', 'quality': 'Medium-High'}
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

# API: Generate post (USES SETTINGS FROM DB)
@app.route('/api/generate', methods=['POST'])
def generate():
    try:
        char = get_character()
        image_model = get_setting('image_model')
        
        # Random content
        styles = ['yoga leggings', 'linen pants', 'blazer', 'maxi dress', 'pilates suit']
        settings = ['yoga studio', 'Tagammo3 rooftop', 'New Cairo cafe', 'Nile corniche', 'healthy restaurant']
        style = random.choice(styles)
        setting = random.choice(settings)
        
        # Build prompt
        prompt = f"professional photo of {char['name']}, {char['age']} year old Egyptian woman from {char['area']}, wearing {style}, at {setting}, natural lighting, photorealistic, 8k"
        
        # Generate image with DB settings
        token = get_setting('replicate_token')
        headers = {'Authorization': f'Token {token}', 'Content-Type': 'application/json'}
        
        img_res = requests.post('https://api.replicate.com/v1/predictions',
            headers=headers,
            json={'version': image_model, 'input': {'prompt': prompt, 'num_outputs': 1, 'aspect_ratio': '4:5'}},
            timeout=30
        )
        
        if img_res.status_code != 201:
            return jsonify({'success': False, 'error': img_res.text}), 500
        
        pred_id = img_res.json()['id']
        
        # Poll for image
        for _ in range(30):
            time.sleep(2)
            poll = requests.get(f'https://api.replicate.com/v1/predictions/{pred_id}', headers=headers, timeout=30).json()
            if poll['status'] == 'succeeded':
                image_url = poll['output'][0] if isinstance(poll['output'], list) else poll['output']
                break
            elif poll['status'] == 'failed':
                return jsonify({'success': False, 'error': 'Image failed'}), 500
        else:
            return jsonify({'success': False, 'error': 'Timeout'}), 500
        
        # Generate caption
        gemini_key = get_setting('gemini_token')
        caption_prompt = f"You are {char['name']}, {char['age']}, Egyptian wellness influencer. Write Instagram caption about {style} at {setting}. Under 150 chars, 2-3 emojis."
        
        cap_res = requests.post(
            f'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}',
            json={'contents': [{'role': 'user', 'parts': [{'text': caption_prompt}]}], 'generationConfig': {'maxOutputTokens': 200}},
            timeout=30
        )
        
        cap_data = cap_res.json()
        caption = cap_data['candidates'][0]['content']['parts'][0]['text'].strip() if 'candidates' in cap_data else 'Living my best life 🧘‍♀️✨'
        
        # Hashtags
        hashtags = '#cairo #egypt #wellness #lifestyle #explorepage'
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
                'image_model': image_model,
                'image_prompt': prompt[:60] + '...',
                'caption_model': 'gemini-2.5-flash',
                'character': char['name']
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API: Generate video (USES SETTINGS FROM DB)
@app.route('/api/generate/video', methods=['POST'])
def generate_video():
    try:
        data = request.get_json()
        image_url = data.get('image_url')
        if not image_url:
            return jsonify({'success': False, 'error': 'image_url required'}), 400
        
        video_model_id = get_setting('video_model')
        model = VIDEO_MODELS.get(video_model_id, VIDEO_MODELS['svd-xt'])
        
        token = get_setting('replicate_token')
        headers = {'Authorization': f'Token {token}', 'Content-Type': 'application/json'}
        
        input_data = {model['input_key']: image_url}
        input_data.update(model['params'])
        
        res = requests.post('https://api.replicate.com/v1/predictions',
            headers=headers,
            json={'version': model['version'], 'input': input_data},
            timeout=30
        )
        
        if res.status_code != 201:
            return jsonify({'success': False, 'error': res.text}), 500
        
        result = res.json()
        
        return jsonify({
            'success': True,
            'prediction_id': result['id'],
            'debug': {
                'model_used': model['name'],
                'model_id': video_model_id,
                'quality': model['quality'],
                'frames': model['params']['frames'],
                'fps': model['params']['fps']
            }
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
