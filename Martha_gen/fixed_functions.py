# Add these helper functions and replace the generate functions

# Helper to get character from settings
def get_character_from_settings():
    return {
        'name': get_setting('character_name', 'Nour 2amar'),
        'age': get_setting('character_age', '24'),
        'area': get_setting('character_area', 'Tagammo3')
    }

# Updated generate_image that uses settings
def generate_image_fixed(prompt):
    model = get_setting('image_model', 'black-forest-labs/flux-schnell')
    
    headers = {
        'Authorization': f'Token {REPLICATE_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    data = {
        'version': model,
        'input': {
            'prompt': prompt,
            'num_outputs': 1,
            'aspect_ratio': '4:5'
        }
    }
    
    response = requests.post(
        'https://api.replicate.com/v1/predictions',
        headers=headers,
        json=data,
        timeout=30
    )
    
    if response.status_code != 201:
        raise Exception(f'Replicate error: {response.text}')
    
    result = response.json()
    prediction_id = result['id']
    
    poll_url = f'https://api.replicate.com/v1/predictions/{prediction_id}'
    
    for _ in range(30):
        time.sleep(2)
        poll = requests.get(poll_url, headers=headers, timeout=30).json()
        
        if poll['status'] == 'succeeded':
            image_url = poll['output'][0] if isinstance(poll['output'], list) else poll['output']
            return {
                'url': image_url, 
                'id': prediction_id,
                'model_used': model
            }
        elif poll['status'] == 'failed':
            raise Exception(f'Image generation failed: {poll.get("error")}')
    
    raise Exception('Timeout waiting for image')

# Updated generate_caption that uses settings
def generate_caption_fixed(style, setting):
    prompt_template = get_setting('caption_prompt_template',
        "You are {name}, a {age}-year-old Egyptian wellness influencer from {area}, Cairo. You love yoga, pilates, healthy food, and mindful living. You dream of becoming a brand ambassador and advertisement model. Write an authentic, warm Instagram caption about {context}. Keep it under 150 characters. Add 2-3 relevant emojis. Be genuine, inspiring, and showcase your potential as a model.")
    
    char = get_character_from_settings()
    context = f"wearing {style} at {setting}"
    
    full_prompt = prompt_template.format(
        name=char['name'],
        age=char['age'],
        area=char['area'],
        context=context
    )
    
    url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}'
    
    data = {
        'contents': [{
            'role': 'user',
            'parts': [{'text': full_prompt}]
        }],
        'generationConfig': {
            'maxOutputTokens': 200,
            'temperature': 0.7
        }
    }
    
    response = requests.post(url, json=data, timeout=30)
    result = response.json()
    
    caption = 'Finding my balance, one breath at a time 🧘‍♀️✨'
    if 'candidates' in result and result['candidates']:
        caption = result['candidates'][0]['content']['parts'][0]['text'].strip()
    
    return {'caption': caption, 'prompt_used': full_prompt[:80] + '...'}

# Video models config
VIDEO_MODELS_CONFIG = {
    'svd': {
        'version': 'stability-ai/stable-video-diffusion:3f0457e4619daac51203dedb472816fd4af51f3149fa7a9e0b5ffcf1b8172438',
        'input_key': 'input_image',
        'extra_params': {'frames': 14, 'fps': 6, 'motion_bucket_id': 127, 'cond_aug': 0.02}
    },
    'svd-xt': {
        'version': 'stability-ai/stable-video-diffusion-img2vid:0f046f84b57c0147a553d761b6fa4bd7ed9d0338c0b0ae51911f100c1e666522',
        'input_key': 'input_image',
        'extra_params': {'frames': 24, 'fps': 8, 'motion_bucket_id': 180, 'cond_aug': 0.02}
    }
}

def generate_video_fixed(image_url, model_id=None):
    if not model_id:
        model_id = get_setting('video_model', 'svd-xt')
    
    config = VIDEO_MODELS_CONFIG.get(model_id, VIDEO_MODELS_CONFIG['svd-xt'])
    
    headers = {
        'Authorization': f'Token {REPLICATE_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    input_data = {config['input_key']: image_url}
    input_data.update(config['extra_params'])
    
    payload = {
        'version': config['version'],
        'input': input_data
    }
    
    response = requests.post(
        'https://api.replicate.com/v1/predictions',
        headers=headers,
        json=payload,
        timeout=30
    )
    
    if response.status_code != 201:
        raise Exception(f'Video error: {response.text}')
    
    result = response.json()
    
    return {
        'prediction_id': result['id'],
        'status': result['status'],
        'model_used': model_id,
        'model_config': config
    }
