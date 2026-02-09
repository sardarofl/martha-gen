# api/routes.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Character, Post, Settings, ActivityLog, Batch, BatchItem, HiddenMedia
from utils.ai_generator import AIGenerator
from datetime import datetime, timedelta
import os

api_bp = Blueprint('api', __name__, url_prefix='/api')

# Auth routes
@api_bp.route('/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    user = User(username=data['username'], email=data['email'])
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    # Log activity
    log = ActivityLog(action='User registered', details=f"User {user.username} created", status='success')
    db.session.add(log)
    db.session.commit()
    
    return jsonify({'message': 'User created successfully', 'user': user.to_dict()}), 201

@api_bp.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()
    
    if user and user.check_password(data['password']):
        from flask_jwt_extended import create_access_token, create_refresh_token
        
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return jsonify({
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }), 200
    
    return jsonify({'error': 'Invalid credentials'}), 401

# Character routes
@api_bp.route('/characters', methods=['GET'])
@jwt_required()
def get_characters():
    user_id = get_jwt_identity()
    characters = Character.query.filter_by(user_id=user_id).all()
    return jsonify([c.to_dict() for c in characters]), 200

@api_bp.route('/characters', methods=['POST'])
@jwt_required()
def create_character():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    character = Character(
        name=data['name'],
        age=data.get('age'),
        location=data.get('location'),
        bio=data.get('bio'),
        personality=data.get('personality'),
        style_prompt=data.get('style_prompt'),
        reference_image_url=data.get('reference_image_url'),
        instagram_handle=data.get('instagram_handle'),
        tiktok_handle=data.get('tiktok_handle'),
        user_id=user_id
    )
    
    db.session.add(character)
    db.session.commit()
    
    return jsonify(character.to_dict()), 201

@api_bp.route('/characters/<int:id>', methods=['GET'])
@jwt_required()
def get_character(id):
    user_id = get_jwt_identity()
    character = Character.query.filter_by(id=id, user_id=user_id).first_or_404()
    return jsonify(character.to_dict()), 200

@api_bp.route('/characters/<int:id>', methods=['PUT'])
@jwt_required()
def update_character(id):
    user_id = get_jwt_identity()
    character = Character.query.filter_by(id=id, user_id=user_id).first_or_404()
    data = request.get_json() or {}

    for field in ['name', 'age', 'location', 'bio', 'personality', 'style_prompt', 'reference_image_url', 'instagram_handle', 'tiktok_handle', 'is_active']:
        if field in data:
            setattr(character, field, data[field])

    db.session.commit()
    return jsonify(character.to_dict()), 200

@api_bp.route('/characters/<int:id>/reference-image', methods=['POST'])
@jwt_required()
def upload_reference_image(id):
    user_id = get_jwt_identity()
    character = Character.query.filter_by(id=id, user_id=user_id).first_or_404()

    if 'file' not in request.files:
        return jsonify({'error': 'file required'}), 400
    file = request.files['file']
    if not file.filename:
        return jsonify({'error': 'file required'}), 400

    from flask import current_app
    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)
    ext = os.path.splitext(file.filename)[1].lower() or '.jpg'
    filename = f"char_{character.id}_{int(datetime.utcnow().timestamp())}{ext}"
    save_path = os.path.join(upload_folder, filename)
    file.save(save_path)

    local_url = request.host_url.rstrip('/') + f"/uploads/{filename}"

    # Upload to R2 if configured
    try:
        from utils.r2_uploader import upload_file
        reference_url = upload_file(
            save_path,
            key=f"references/char_{character.id}_{int(datetime.utcnow().timestamp())}{ext}",
            account_id=Settings.get('r2_account_id'),
            access_key_id=Settings.get('r2_access_key_id'),
            secret_access_key=Settings.get('r2_secret_access_key'),
            bucket=Settings.get('r2_bucket'),
            public_base_url=Settings.get('r2_public_base_url'),
        )
        if not reference_url:
            reference_url = local_url
    except Exception:
        reference_url = local_url

    character.reference_image_url = reference_url
    db.session.commit()

    return jsonify({'reference_image_url': reference_url, 'local_url': local_url}), 200

# Post routes
@api_bp.route('/posts', methods=['GET'])
@jwt_required()
def get_posts():
    user_id = get_jwt_identity()
    status = request.args.get('status')
    limit = request.args.get('limit', type=int)
    sort = request.args.get('sort', 'created_at')
    order = request.args.get('order', 'desc')
    
    query = Post.query.filter_by(user_id=user_id)
    if status:
        query = query.filter_by(status=status)
    
    sort_col = Post.created_at
    if sort == 'likes':
        sort_col = Post.likes
    elif sort == 'views':
        sort_col = Post.views
    
    if order == 'asc':
        query = query.order_by(sort_col.asc())
    else:
        query = query.order_by(sort_col.desc())
    
    if limit:
        query = query.limit(limit)
    
    posts = query.all()
    return jsonify([p.to_dict() for p in posts]), 200

@api_bp.route('/posts', methods=['POST'])
@jwt_required()
def create_post():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    post = Post(
        caption=data.get('caption'),
        hashtags=data.get('hashtags'),
        style=data.get('style'),
        setting=data.get('setting'),
        setting_image_url=data.get('setting_image_url'),
        aspect_ratio=data.get('aspect_ratio') or '4:5',
        image_model=data.get('image_model'),
        video_prompt=data.get('video_prompt'),
        character_id=data['character_id'],
        user_id=user_id,
        status='draft'
    )
    
    db.session.add(post)
    db.session.commit()
    
    return jsonify(post.to_dict()), 201

@api_bp.route('/posts/<int:id>', methods=['PUT'])
@jwt_required()
def update_post(id):
    user_id = get_jwt_identity()
    post = Post.query.filter_by(id=id, user_id=user_id).first_or_404()
    data = request.get_json()

    for field in ['caption', 'hashtags', 'style', 'setting', 'setting_image_url', 'aspect_ratio', 'image_model', 'video_prompt', 'status']:
        if field in data:
            setattr(post, field, data[field])

    db.session.commit()
    return jsonify(post.to_dict()), 200

@api_bp.route('/posts/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_post(id):
    user_id = get_jwt_identity()
    post = Post.query.filter_by(id=id, user_id=user_id).first_or_404()
    db.session.delete(post)
    db.session.commit()
    return jsonify({'message': 'Post deleted'}), 200

@api_bp.route('/posts/<int:id>/schedule', methods=['POST'])
@jwt_required()
def schedule_post(id):
    user_id = get_jwt_identity()
    post = Post.query.filter_by(id=id, user_id=user_id).first_or_404()
    data = request.get_json()
    schedule_time = data.get('scheduled_for')
    if not schedule_time:
        return jsonify({'error': 'scheduled_for required'}), 400

    schedule_time = schedule_time.replace('Z','')
    post.scheduled_for = datetime.fromisoformat(schedule_time)
    post.status = 'scheduled'
    db.session.commit()
    return jsonify(post.to_dict()), 200

@api_bp.route('/posts/<int:id>/post/instagram', methods=['POST'])
@jwt_required()
def post_to_ig(id):
    user_id = get_jwt_identity()
    post = Post.query.filter_by(id=id, user_id=user_id).first_or_404()
    caption = (post.caption or '') + '\n\n' + (post.hashtags or '')
    from utils.social_poster import InstagramPoster
    ig_user = Settings.get('instagram_username')
    ig_pass = Settings.get('instagram_password')
    poster = InstagramPoster(username=ig_user, password=ig_pass)
    ok, url = poster.post_photo(post.local_path, caption)
    if ok:
        post.instagram_posted = True
        post.instagram_url = url
        post.instagram_posted_at = datetime.utcnow()
        post.status = 'posted'
        post.posted_at = datetime.utcnow()
        db.session.commit()
        return jsonify({'message': 'Posted to Instagram', 'url': url}), 200
    return jsonify({'error': url}), 500

@api_bp.route('/posts/<int:id>/post/tiktok', methods=['POST'])
@jwt_required()
def post_to_tt(id):
    user_id = get_jwt_identity()
    post = Post.query.filter_by(id=id, user_id=user_id).first_or_404()
    caption = (post.caption or '') + '\n\n' + (post.hashtags or '')
    from utils.social_poster import TikTokPoster
    tt_user = Settings.get('tiktok_username')
    tt_pass = Settings.get('tiktok_password')
    poster = TikTokPoster(username=tt_user, password=tt_pass)
    ok, url = poster.post(post.local_path, caption)
    if ok:
        post.tiktok_posted = True
        post.tiktok_url = url
        post.tiktok_posted_at = datetime.utcnow()
        post.status = 'posted'
        post.posted_at = datetime.utcnow()
        db.session.commit()
        return jsonify({'message': 'Posted to TikTok', 'url': url}), 200
    return jsonify({'error': url}), 500

@api_bp.route('/uploads/place-image', methods=['POST'])
@jwt_required()
def upload_place_image():
    if 'file' not in request.files:
        return jsonify({'error': 'file required'}), 400
    file = request.files['file']
    if not file.filename:
        return jsonify({'error': 'file required'}), 400

    from flask import current_app
    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)
    ext = os.path.splitext(file.filename)[1].lower() or '.jpg'
    filename = f"place_{int(datetime.utcnow().timestamp())}{ext}"
    save_path = os.path.join(upload_folder, filename)
    file.save(save_path)

    try:
        from utils.r2_uploader import upload_file
        r2_url = upload_file(
            save_path,
            key=f"places/{filename}",
            account_id=Settings.get('r2_account_id'),
            access_key_id=Settings.get('r2_access_key_id'),
            secret_access_key=Settings.get('r2_secret_access_key'),
            bucket=Settings.get('r2_bucket'),
            public_base_url=Settings.get('r2_public_base_url'),
        )
        if not r2_url:
            return jsonify({'error': 'R2 upload failed'}), 400
        return jsonify({'url': r2_url}), 200
    except Exception as e:
        return jsonify({'error': f'R2 upload error: {str(e)}'}), 400

@api_bp.route('/uploads/style-image', methods=['POST'])
@jwt_required()
def upload_style_image():
    if 'file' not in request.files:
        return jsonify({'error': 'file required'}), 400
    file = request.files['file']
    if not file.filename:
        return jsonify({'error': 'file required'}), 400

    from flask import current_app
    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)
    ext = os.path.splitext(file.filename)[1].lower() or '.jpg'
    filename = f"style_{int(datetime.utcnow().timestamp())}{ext}"
    save_path = os.path.join(upload_folder, filename)
    file.save(save_path)

    try:
        from utils.r2_uploader import upload_file
        r2_url = upload_file(
            save_path,
            key=f"styles/{filename}",
            account_id=Settings.get('r2_account_id'),
            access_key_id=Settings.get('r2_access_key_id'),
            secret_access_key=Settings.get('r2_secret_access_key'),
            bucket=Settings.get('r2_bucket'),
            public_base_url=Settings.get('r2_public_base_url'),
        )
        if not r2_url:
            return jsonify({'error': 'R2 upload failed'}), 400
        return jsonify({'url': r2_url}), 200
    except Exception as e:
        return jsonify({'error': f'R2 upload error: {str(e)}'}), 400

@api_bp.route('/posts/<int:id>/caption', methods=['POST'])
@jwt_required()
def generate_caption_ai(id):
    user_id = get_jwt_identity()
    post = Post.query.filter_by(id=id, user_id=user_id).first_or_404()
    character = Character.query.get(post.character_id)
    data = request.get_json() or {}
    cta = data.get('cta')
    question = data.get('question')
    tone = data.get('tone')

    openai_key = Settings.get('openai_api_key')
    openai_model = Settings.get('openai_model', 'gpt-5.2')
    if not openai_key:
        return jsonify({'error': 'OpenAI API key not set in Settings'}), 400

    # Ensure a fresh public image URL for OpenAI (replicate.delivery links can expire)
    image_url = None
    if post.local_path:
        try:
            from utils.r2_uploader import upload_file
            image_url = upload_file(
                post.local_path,
                key=f"images/caption_{post.id}.jpg",
                account_id=Settings.get('r2_account_id'),
                access_key_id=Settings.get('r2_access_key_id'),
                secret_access_key=Settings.get('r2_secret_access_key'),
                bucket=Settings.get('r2_bucket'),
                public_base_url=Settings.get('r2_public_base_url'),
            )
        except Exception:
            image_url = None
    if not image_url:
        image_url = post.image_url or None

    # Only send image if it's a public URL
    if image_url and image_url.startswith('https://api.replicate.com/v1/files/'):
        image_url = None

    system = (
        "You are a social media copywriter for Instagram. "
        "Generate 5 short, trending caption options and one hashtags string. "
        "Return JSON with keys: captions (array of 5 strings), hashtags (string)."
    )

    user_parts = [
        {"type": "text", "text": f"Character: {character.name}. Personality: {character.personality or ''}. Bio: {character.bio or ''}."},
        {"type": "text", "text": f"Style: {post.style or ''}. Setting: {post.setting or ''}."},
    ]
    if tone:
        user_parts.append({"type": "text", "text": f"Tone: {tone}."})
    if cta:
        user_parts.append({"type": "text", "text": f"Call to action: {cta}."})
    if question:
        user_parts.append({"type": "text", "text": f"Include this question or mood cue: {question}."})
    if image_url:
        user_parts.append({"type": "image_url", "image_url": {"url": image_url}})
    else:
        user_parts.append({"type": "text", "text": "No public image URL available; generate based on text only."})

    payload = {
        "model": openai_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user_parts}
        ],
        "temperature": 0.7
    }

    try:
        import requests
        resp = requests.post(
            'https://api.openai.com/v1/chat/completions',
            headers={'Authorization': f'Bearer {openai_key}', 'Content-Type': 'application/json'},
            json=payload,
            timeout=60
        )
        if resp.status_code != 200:
            return jsonify({'error': f'OpenAI error: {resp.status_code} {resp.text}'}), 400
        result = resp.json()
        text = result['choices'][0]['message']['content']
        import json as _json
        captions = None
        hashtags = None
        try:
            parsed = _json.loads(text)
            captions = parsed.get('captions')
            hashtags = parsed.get('hashtags')
        except Exception:
            captions = [text]
        if captions:
            post.caption = '\n'.join(captions[:5])
        if hashtags:
            post.hashtags = hashtags
        db.session.commit()
        return jsonify({'captions': captions[:5] if captions else [], 'hashtags': post.hashtags}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/posts/<int:id>/animate', methods=['POST'])
@jwt_required()
def animate_post(id):
    user_id = get_jwt_identity()
    post = Post.query.filter_by(id=id, user_id=user_id).first_or_404()
    if not post.image_url and not post.local_path:
        return jsonify({'error': 'Generate an image first'}), 400

    from flask import current_app
    replicate_key = Settings.get('replicate_api_token') or current_app.config['REPLICATE_API_TOKEN']
    if not replicate_key or replicate_key == 'YOUR_REPLICATE_TOKEN':
        return jsonify({'error': 'Replicate API token not set'}), 400

    data = request.get_json() or {}
    video_prompt = data.get('video_prompt') or post.video_prompt or ""

    # Ensure a fresh public start image URL (upload local file to Replicate)
    start_image = None
    if not post.local_path:
        return jsonify({'error': 'No local image found to upload for video'}), 400
    try:
        from utils.r2_uploader import upload_file
        start_image = upload_file(
            post.local_path,
            key=f"images/video_start_{post.id}.jpg",
            account_id=Settings.get('r2_account_id'),
            access_key_id=Settings.get('r2_access_key_id'),
            secret_access_key=Settings.get('r2_secret_access_key'),
            bucket=Settings.get('r2_bucket'),
            public_base_url=Settings.get('r2_public_base_url'),
        )
        if not start_image:
            return jsonify({'error': 'R2 upload failed for start image'}), 400
    except Exception as e:
        return jsonify({'error': f'R2 upload error: {str(e)}'}), 400

    payload = {
        'version': 'kwaivgi/kling-v2.5-turbo-pro:18f41bfca7f1997ce37b04b407152c385c9159095681a6f5a4ff47718bc25a57',
        'input': {
            'start_image': start_image,
            'prompt': video_prompt,
            'duration': 5,
            'aspect_ratio': '9:16'
        }
    }

    try:
        import requests
        headers = {'Authorization': f'Token {replicate_key}', 'Content-Type': 'application/json'}
        resp = requests.post('https://api.replicate.com/v1/predictions', headers=headers, json=payload, timeout=30)
        if resp.status_code != 201:
            return jsonify({'error': f'Replicate error: {resp.status_code} {resp.text}'}), 400
        pred = resp.json()
        pred_id = pred['id']
        poll_url = f"https://api.replicate.com/v1/predictions/{pred_id}"
        for _ in range(60):
            import time
            time.sleep(2)
            poll = requests.get(poll_url, headers=headers, timeout=30).json()
            if poll.get('status') == 'succeeded':
                output = poll.get('output')
                video_url = output[0] if isinstance(output, list) else output
                post.video_url = video_url
                post.video_prompt = video_prompt

                # download video to disk
                video_path = None
                try:
                    import requests
                    from datetime import datetime
                    ts = int(datetime.utcnow().timestamp())
                    video_path = f"uploads/video_{post.id}_{ts}.mp4"
                    vresp = requests.get(video_url, timeout=60)
                    if vresp.status_code == 200:
                        with open(video_path, 'wb') as f:
                            f.write(vresp.content)
                        post.video_path = video_path

                        # Upload to R2 for stable playback
                        try:
                            from utils.r2_uploader import upload_file
                            r2_url = upload_file(
                                video_path,
                                key=f"videos/video_{post.id}_{ts}.mp4",
                                account_id=Settings.get('r2_account_id'),
                                access_key_id=Settings.get('r2_access_key_id'),
                                secret_access_key=Settings.get('r2_secret_access_key'),
                                bucket=Settings.get('r2_bucket'),
                                public_base_url=Settings.get('r2_public_base_url'),
                            )
                            if r2_url:
                                post.video_url = r2_url
                        except Exception:
                            pass
                except Exception:
                    video_path = None

                db.session.commit()
                return jsonify({'video_url': post.video_url, 'video_path': video_path, 'start_image': start_image}), 200
            if poll.get('status') == 'failed':
                return jsonify({'error': poll.get('error', 'Video generation failed')}), 400
        return jsonify({'error': 'Timeout waiting for video'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/prompt', methods=['POST'])
@jwt_required()
def preview_prompt():
    data = request.get_json() or {}
    character_id = data.get('character_id')
    style = data.get('style')
    setting = data.get('setting')
    if not character_id or not style or not setting:
        return jsonify({'error': 'character_id, style, and setting are required'}), 400

    user_id = get_jwt_identity()
    character = Character.query.filter_by(id=character_id, user_id=user_id).first_or_404()

    from flask import current_app
    replicate_key = Settings.get('replicate_api_token') or current_app.config['REPLICATE_API_TOKEN']
    gemini_key = Settings.get('google_api_key') or current_app.config['GOOGLE_API_KEY']
    image_model = Settings.get('image_model') or current_app.config.get('IMAGE_MODEL', 'google/nano-banana')
    ai = AIGenerator(replicate_key, gemini_key, image_model=image_model)

    char_dict = {
        'name': character.name,
        'age': character.age,
        'location': character.location,
        'reference_image_url': character.reference_image_url
    }
    prompt = ai.build_image_prompt(char_dict, style, setting, template=character.style_prompt)

    ref_url = character.reference_image_url
    ref_ok = None
    if ref_url:
        try:
            import requests
            resp = requests.get(ref_url, timeout=10)
            ref_ok = resp.status_code == 200
        except Exception:
            ref_ok = False

    return jsonify({
        'prompt': prompt,
        'model': image_model,
        'reference_image_url': ref_url,
        'reference_image_ok': ref_ok
    }), 200

@api_bp.route('/posts/<int:id>/generate', methods=['POST'])
@jwt_required()
def generate_post_content(id):
    """Generate AI image and caption for a post"""
    user_id = get_jwt_identity()
    post = Post.query.filter_by(id=id, user_id=user_id).first_or_404()
    character = Character.query.get(post.character_id)
    
    # Initialize AI generator
    from flask import current_app
    replicate_key = Settings.get('replicate_api_token') or current_app.config['REPLICATE_API_TOKEN']
    gemini_key = Settings.get('google_api_key') or current_app.config['GOOGLE_API_KEY']
    image_model = post.image_model or Settings.get('image_model') or current_app.config.get('IMAGE_MODEL', 'google/nano-banana')
    ai = AIGenerator(replicate_key, gemini_key, image_model=image_model)
    
    # Generate caption if not exists
    if not post.caption:
        char_dict = {
            'name': character.name,
            'age': character.age,
            'location': character.location
        }
        caption_result = ai.generate_caption(char_dict, post.style, post.setting)
        if caption_result['success']:
            post.caption = caption_result['caption']
            post.hashtags = caption_result['hashtags']
    
    # Generate image
    import time
    timestamp = int(time.time())
    output_path = f"uploads/post_{post.id}_{timestamp}.jpg"
    
    char_dict = {
        'name': character.name,
        'age': character.age,
        'location': character.location,
        'reference_image_url': character.reference_image_url
    }
    
    extra_images = [post.setting_image_url] if post.setting_image_url else []
    image_result = ai.generate_image(char_dict, post.style, post.setting, output_path, prompt_template=character.style_prompt, extra_images=extra_images, aspect_ratio=post.aspect_ratio or '4:5')
    
    if image_result['success']:
        post.image_url = image_result['image_url']
        post.local_path = output_path

        # Upload to R2 if configured
        try:
            from utils.r2_uploader import upload_file
            r2_url = upload_file(
                output_path,
                key=f"images/post_{post.id}_{timestamp}.jpg",
                account_id=Settings.get('r2_account_id'),
                access_key_id=Settings.get('r2_access_key_id'),
                secret_access_key=Settings.get('r2_secret_access_key'),
                bucket=Settings.get('r2_bucket'),
                public_base_url=Settings.get('r2_public_base_url'),
            )
            if r2_url:
                post.image_url = r2_url
        except Exception:
            pass

        db.session.commit()
        
        return jsonify({
            'message': 'Content generated successfully',
            'post': post.to_dict(),
            'prompt': image_result.get('prompt'),
            'model': image_result.get('model'),
            'reference_image_url': character.reference_image_url,
            'request_payload': image_result.get('request_payload')
        }), 200
    else:
        return jsonify({'error': image_result['error']}), 500

@api_bp.route('/batches', methods=['GET'])
@jwt_required()
def list_batches():
    user_id = get_jwt_identity()
    batches = Batch.query.filter_by(user_id=user_id).order_by(Batch.created_at.desc()).all()
    return jsonify([b.to_dict() for b in batches]), 200

@api_bp.route('/batches/<int:id>', methods=['GET'])
@jwt_required()
def get_batch(id):
    user_id = get_jwt_identity()
    batch = Batch.query.filter_by(id=id, user_id=user_id).first_or_404()
    items = BatchItem.query.filter_by(batch_id=batch.id).order_by(BatchItem.id.asc()).all()
    return jsonify({'batch': batch.to_dict(), 'items': [i.to_dict() for i in items]}), 200

@api_bp.route('/batches/<int:batch_id>/items/<int:item_id>/render', methods=['POST'])
@jwt_required()
def render_batch_item(batch_id, item_id):
    user_id = get_jwt_identity()
    batch = Batch.query.filter_by(id=batch_id, user_id=user_id).first_or_404()
    item = BatchItem.query.filter_by(id=item_id, batch_id=batch.id).first_or_404()

    if 'file' not in request.files:
        return jsonify({'error': 'file required'}), 400
    file = request.files['file']
    if not file.filename:
        return jsonify({'error': 'file required'}), 400

    from flask import current_app
    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)
    ext = os.path.splitext(file.filename)[1].lower() or '.jpg'
    filename = f"batch_{batch.id}_item_{item.id}_{int(datetime.utcnow().timestamp())}{ext}"
    save_path = os.path.join(upload_folder, filename)
    file.save(save_path)

    # Upload to R2
    try:
        from utils.r2_uploader import upload_file
        r2_url = upload_file(
            save_path,
            key=f"batches/{batch.id}/item_{item.id}_{int(datetime.utcnow().timestamp())}.jpg",
            account_id=Settings.get('r2_account_id'),
            access_key_id=Settings.get('r2_access_key_id'),
            secret_access_key=Settings.get('r2_secret_access_key'),
            bucket=Settings.get('r2_bucket'),
            public_base_url=Settings.get('r2_public_base_url'),
        )
        if r2_url:
            item.image_url = r2_url
    except Exception:
        pass

    item.local_path = save_path
    db.session.commit()

    return jsonify({'image_url': item.image_url, 'local_path': item.local_path}), 200

@api_bp.route('/presets', methods=['POST'])
@jwt_required()
def generate_presets():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    character_id = data.get('character_id')
    if not character_id:
        return jsonify({'error': 'character_id required'}), 400
    character = Character.query.filter_by(id=character_id, user_id=user_id).first_or_404()

    openai_key = Settings.get('openai_api_key')
    openai_model = Settings.get('openai_model', 'gpt-5.2')
    if not openai_key:
        return jsonify({'error': 'OpenAI API key not set in Settings'}), 400

    system = (
        "Generate 50 Instagram content presets with keys style and setting. "
        "Match the character bio/personality and Cairo wellness vibe. Return JSON array."
    )
    user_text = f"Character bio: {character.bio or ''}. Personality: {character.personality or ''}."

    payload = {
        "model": openai_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user_text}
        ],
        "temperature": 0.7
    }
    try:
        import requests
        resp = requests.post(
            'https://api.openai.com/v1/chat/completions',
            headers={'Authorization': f'Bearer {openai_key}', 'Content-Type': 'application/json'},
            json=payload,
            timeout=60
        )
        if resp.status_code != 200:
            return jsonify({'error': f'OpenAI error: {resp.status_code} {resp.text}'}), 400
        result = resp.json()
        text = result['choices'][0]['message']['content']
        import json as _json
        presets = _json.loads(text)
        return jsonify({'presets': presets[:50]}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/batches', methods=['POST'])
@jwt_required()
def create_batch():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    prompt = data.get('prompt')
    count = int(data.get('count', 5))
    language = data.get('language', 'en')
    output_format = data.get('output_format', 'image_only')
    aspect_ratio = data.get('aspect_ratio', '4:5')
    style_image_url = data.get('style_image_url')

    if not prompt:
        return jsonify({'error': 'prompt required'}), 400
    if count < 1 or count > 7:
        return jsonify({'error': 'count must be 1-7'}), 400

    openai_key = Settings.get('openai_api_key')
    openai_model = Settings.get('openai_model', 'gpt-5.2')
    if not openai_key:
        return jsonify({'error': 'OpenAI API key not set in Settings'}), 400

    # Create batch record
    batch = Batch(
        prompt=prompt,
        language=language,
        output_format=output_format,
        count=count,
        style_image_url=style_image_url,
        user_id=user_id
    )
    # store aspect ratio
    batch.aspect_ratio = aspect_ratio
    db.session.add(batch)
    db.session.commit()

    # Use GPT to generate list of captions/items
    system = (
        "You are a social media strategist. Generate a list of specific habits that EXACTLY match the user topic. "
        "Return JSON array of objects with keys: habit, caption."
    )
    lang_text = 'Arabic' if language.lower().startswith('ar') else 'English'
    user_text = (
        f"Create exactly {count} specific habits in {lang_text} for this topic: {prompt}. "
        "Do NOT introduce unrelated themes. Each habit must clearly match the topic."
    )

    payload = {
        "model": openai_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user_text}
        ],
        "temperature": 0.7
    }
    try:
        import requests
        resp = requests.post(
            'https://api.openai.com/v1/chat/completions',
            headers={'Authorization': f'Bearer {openai_key}', 'Content-Type': 'application/json'},
            json=payload,
            timeout=60
        )
        if resp.status_code != 200:
            return jsonify({'error': f'OpenAI error: {resp.status_code} {resp.text}'}), 400
        result = resp.json()
        text = result['choices'][0]['message']['content']
        import json as _json
        try:
            items = _json.loads(text)
        except Exception:
            # fallback: split lines
            items = [{"habit": t.strip(), "caption": t.strip()} for t in text.split('\n') if t.strip()][:count]
    except Exception as e:
        return jsonify({'error': str(e)}), 500

    # Generate images for each item
    from flask import current_app
    replicate_key = Settings.get('replicate_api_token') or current_app.config['REPLICATE_API_TOKEN']
    gemini_key = Settings.get('google_api_key') or current_app.config['GOOGLE_API_KEY']
    image_model = Settings.get('image_model') or current_app.config.get('IMAGE_MODEL', 'google/nano-banana')
    ai = AIGenerator(replicate_key, gemini_key, image_model=image_model)

    created_items = []
    import time
    for idx, item in enumerate(items[:count]):
        habit = item.get('habit') or item.get('title') or item.get('caption') or prompt
        caption = item.get('caption') or habit
        if output_format == 'image_text':
            img_prompt = (
                f"Pastel pink minimal Instagram infographic, soft feminine aesthetic, watercolor doodle icons. "
                f"Title text at top: '{prompt}'. "
                f"Subtitle text: '{habit}'. "
                f"Use clean handwritten-style lettering, high readability, no code or JSON. "
                f"Simple layout, generous whitespace, 4:5 portrait, trending IG carousel style." 
            )
        else:
            img_prompt = (
                f"Pastel pink minimal Instagram infographic about: {habit}. "
                f"Soft feminine aesthetic, watercolor doodle icons, clean layout, generous whitespace, 4:5 portrait. "
                f"No code or JSON text." 
            )

        output_path = f"uploads/batch_{batch.id}_{idx}_{int(time.time())}.jpg"
        image_result = ai.generate_image_with_prompt(img_prompt, output_path, extra_images=[style_image_url] if style_image_url else [], aspect_ratio=aspect_ratio)
        if image_result.get('success'):
            image_url = image_result.get('image_url')
            # Upload to R2 if configured
            try:
                from utils.r2_uploader import upload_file
                r2_url = upload_file(
                    output_path,
                    key=f"batches/{batch.id}/item_{idx}.jpg",
                    account_id=Settings.get('r2_account_id'),
                    access_key_id=Settings.get('r2_access_key_id'),
                    secret_access_key=Settings.get('r2_secret_access_key'),
                    bucket=Settings.get('r2_bucket'),
                    public_base_url=Settings.get('r2_public_base_url'),
                )
                if r2_url:
                    image_url = r2_url
            except Exception:
                pass

            bi = BatchItem(batch_id=batch.id, caption=caption, image_url=image_url, local_path=output_path)
            db.session.add(bi)
            created_items.append(bi)
        else:
            bi = BatchItem(batch_id=batch.id, caption=caption, image_url=None, local_path=None)
            db.session.add(bi)
            created_items.append(bi)
    db.session.commit()

    return jsonify({'batch': batch.to_dict(), 'items': [i.to_dict() for i in created_items]}), 200

# Dashboard stats
@api_bp.route('/media', methods=['GET'])
@jwt_required()
def list_media():
    user_id = get_jwt_identity()
    media_type = request.args.get('type')  # images | videos | all

    items = []

    hidden = {h.url: h for h in HiddenMedia.query.filter_by(user_id=user_id).all()}

    # Post images
    posts = Post.query.filter_by(user_id=user_id).all()
    for p in posts:
        if p.image_url:
            items.append({
                'type': 'image',
                'url': p.image_url,
                'hidden': p.image_url in hidden,
                'created_at': p.created_at.isoformat() if p.created_at else None,
                'label': f"Post {p.id}"
            })
        if p.video_url:
            items.append({
                'type': 'video',
                'url': p.video_url,
                'hidden': p.video_url in hidden,
                'created_at': p.created_at.isoformat() if p.created_at else None,
                'label': f"Video {p.id}"
            })

    # Batch images
    batch_items = BatchItem.query.join(Batch).filter(Batch.user_id == user_id).all()
    for b in batch_items:
        if b.image_url:
            items.append({
                'type': 'image',
                'url': b.image_url,
                'hidden': b.image_url in hidden,
                'created_at': b.created_at.isoformat() if b.created_at else None,
                'label': f"Batch {b.batch_id}" 
            })

    if media_type == 'images':
        items = [i for i in items if i['type'] == 'image' and not i.get('hidden')]
    elif media_type == 'videos':
        items = [i for i in items if i['type'] == 'video' and not i.get('hidden')]
    elif media_type == 'hidden':
        items = [i for i in items if i.get('hidden')]
    else:
        items = [i for i in items if not i.get('hidden')]

    return jsonify(items), 200

@api_bp.route('/media/hide', methods=['POST'])
@jwt_required()
def hide_media():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    url = data.get('url')
    media_type = data.get('type')
    if not url:
        return jsonify({'error': 'url required'}), 400
    if not HiddenMedia.query.filter_by(user_id=user_id, url=url).first():
        hm = HiddenMedia(user_id=user_id, url=url, media_type=media_type)
        db.session.add(hm)
        db.session.commit()
    return jsonify({'ok': True}), 200

@api_bp.route('/media/unhide', methods=['POST'])
@jwt_required()
def unhide_media():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    url = data.get('url')
    if not url:
        return jsonify({'error': 'url required'}), 400
    HiddenMedia.query.filter_by(user_id=user_id, url=url).delete()
    db.session.commit()
    return jsonify({'ok': True}), 200

@api_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    user_id = get_jwt_identity()
    
    total_posts = Post.query.filter_by(user_id=user_id).count()
    posted_posts = Post.query.filter_by(user_id=user_id, instagram_posted=True).count()
    draft_posts = Post.query.filter_by(user_id=user_id, status='draft').count()
    scheduled_posts = Post.query.filter_by(user_id=user_id, status='scheduled').count()
    
    total_likes = db.session.query(db.func.sum(Post.likes)).filter_by(user_id=user_id).scalar() or 0
    total_comments = db.session.query(db.func.sum(Post.comments)).filter_by(user_id=user_id).scalar() or 0
    
    return jsonify({
        'total_posts': total_posts,
        'posted': posted_posts,
        'drafts': draft_posts,
        'scheduled': scheduled_posts,
        'total_likes': total_likes,
        'total_comments': total_comments
    }), 200

# Activity log
@api_bp.route('/activity', methods=['GET'])
@jwt_required()
def get_activity():
    user_id = get_jwt_identity()
    limit = request.args.get('limit', 20, type=int)
    
    logs = ActivityLog.query.filter_by(user_id=user_id)\
        .order_by(ActivityLog.created_at.desc())\
        .limit(limit).all()
    
    return jsonify([log.to_dict() for log in logs]), 200

# Settings
@api_bp.route('/settings', methods=['GET'])
@jwt_required()
def get_settings():
    return jsonify({
        'auto_post_enabled': Settings.get('auto_post_enabled', 'true'),
        'default_character_id': Settings.get('default_character_id'),
        'site_name': Settings.get('site_name', 'Martha Gen Alpha'),
        'max_posts_per_day': Settings.get('max_posts_per_day', '5'),
        'post_times': Settings.get('post_times', '09:00,15:00,21:00'),
        'image_model': Settings.get('image_model', 'google/nano-banana'),
        'replicate_api_token': Settings.get('replicate_api_token', ''),
        'google_api_key': Settings.get('google_api_key', ''),
        'openai_api_key': Settings.get('openai_api_key', ''),
        'openai_model': Settings.get('openai_model', 'gpt-5.2'),
        'openai_api_key': Settings.get('openai_api_key', ''),
        'openai_model': Settings.get('openai_model', 'gpt-5.2'),
        'r2_account_id': Settings.get('r2_account_id', ''),
        'r2_access_key_id': Settings.get('r2_access_key_id', ''),
        'r2_secret_access_key': Settings.get('r2_secret_access_key', ''),
        'r2_bucket': Settings.get('r2_bucket', ''),
        'r2_public_base_url': Settings.get('r2_public_base_url', ''),
        'instagram_username': Settings.get('instagram_username', ''),
        'instagram_password': Settings.get('instagram_password', ''),
        'tiktok_username': Settings.get('tiktok_username', ''),
        'tiktok_password': Settings.get('tiktok_password', ''),
    }), 200

@api_bp.route('/settings', methods=['POST'])
@jwt_required()
def update_settings():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    for key, value in data.items():
        Settings.set(key, value)
    
    return jsonify({'message': 'Settings updated'}), 200

@api_bp.route('/settings/test-api', methods=['POST'])
@jwt_required()
def test_api_keys():
    data = request.get_json()
    test_type = data.get('type')
    
    if test_type == 'replicate':
        token = data.get('token')
        if not token:
            return jsonify({'error': 'Token required'}), 400
        try:
            import requests
            resp = requests.get('https://api.replicate.com/v1/account', headers={'Authorization': f'Token {token}'}, timeout=20)
            if resp.status_code == 200:
                return jsonify({'message': 'Replicate key valid'}), 200
            return jsonify({'error': resp.text}), 400
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    if test_type == 'gemini':
        key = data.get('key')
        if not key:
            return jsonify({'error': 'Key required'}), 400
        try:
            import requests
            url = f'https://generativelanguage.googleapis.com/v1beta/models?key={key}'
            resp = requests.get(url, timeout=20)
            if resp.status_code == 200:
                return jsonify({'message': 'Gemini key valid'}), 200
            return jsonify({'error': resp.text}), 400
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return jsonify({'error': 'Invalid test type'}), 400

@api_bp.route('/settings/test-social', methods=['POST'])
@jwt_required()
def test_social_login():
    data = request.get_json()
    platform = data.get('platform')
    if platform == 'instagram':
        from utils.social_poster import InstagramPoster
        poster = InstagramPoster(username=data.get('username'), password=data.get('password'))
        ok, msg = poster.login()
        if ok:
            return jsonify({'message': 'Instagram login successful'}), 200
        return jsonify({'error': msg}), 400
    if platform == 'tiktok':
        username = data.get('username')
        password = data.get('password')
        if username and password:
            return jsonify({'message': 'TikTok credentials saved'}), 200
        return jsonify({'error': 'TikTok credentials required'}), 400
    return jsonify({'error': 'Invalid platform'}), 400

# Analytics
@api_bp.route('/analytics/overview', methods=['GET'])
@jwt_required()
def analytics_overview():
    user_id = get_jwt_identity()
    total_posts = Post.query.filter_by(user_id=user_id).count()
    total_likes = db.session.query(db.func.sum(Post.likes)).filter_by(user_id=user_id).scalar() or 0
    total_comments = db.session.query(db.func.sum(Post.comments)).filter_by(user_id=user_id).scalar() or 0
    total_views = db.session.query(db.func.sum(Post.views)).filter_by(user_id=user_id).scalar() or 0
    posted = Post.query.filter_by(user_id=user_id, status='posted').count()
    scheduled = Post.query.filter_by(user_id=user_id, status='scheduled').count()
    drafts = Post.query.filter_by(user_id=user_id, status='draft').count()

    return jsonify({
        'total_posts': total_posts,
        'total_likes': total_likes,
        'total_comments': total_comments,
        'total_views': total_views,
        'posted': posted,
        'scheduled': scheduled,
        'drafts': drafts
    }), 200

@api_bp.route('/analytics/posts', methods=['GET'])
@jwt_required()
def analytics_posts():
    user_id = get_jwt_identity()
    days = request.args.get('days', 30, type=int)
    start = datetime.utcnow() - timedelta(days=days)
    posts = Post.query.filter(Post.user_id == user_id, Post.created_at >= start).all()
    data = {}
    for p in posts:
        day = p.created_at.strftime('%Y-%m-%d')
        data[day] = data.get(day, 0) + 1
    return jsonify(data), 200

@api_bp.route('/analytics/engagement', methods=['GET'])
@jwt_required()
def analytics_engagement():
    user_id = get_jwt_identity()
    days = request.args.get('days', 30, type=int)
    start = datetime.utcnow() - timedelta(days=days)
    posts = Post.query.filter(Post.user_id == user_id, Post.created_at >= start).all()
    data = {}
    for p in posts:
        day = p.created_at.strftime('%Y-%m-%d')
        if day not in data:
            data[day] = {'likes': 0, 'comments': 0, 'views': 0}
        data[day]['likes'] += p.likes
        data[day]['comments'] += p.comments
        data[day]['views'] += p.views
    return jsonify(data), 200

@api_bp.route('/analytics/status', methods=['GET'])
@jwt_required()
def analytics_status():
    user_id = get_jwt_identity()
    statuses = ['draft', 'scheduled', 'posted', 'failed']
    counts = {s: Post.query.filter_by(user_id=user_id, status=s).count() for s in statuses}
    return jsonify(counts), 200
