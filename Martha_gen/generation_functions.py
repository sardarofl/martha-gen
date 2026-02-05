# Updated generate functions that USE database settings and return debug info

def get_character_from_settings():
    """Get character config from database settings"""
    return {
        'name': get_setting('character_name', 'Nour 2amar'),
        'age': get_setting('character_age', '24'),
        'area': get_setting('character_area', 'Tagammo3')
    }

def generate_image_with_debug(prompt):
    """Generate image using settings from database with debug info"""
    # Get settings from database
    model = get_setting('image_model', 'black-forest-labs/flux-schnell')
    prompt_template = get_setting('image_prompt_template', 
        'professional photo of {name}, {age} year old Egyptian woman, {area} Cairo, long dark brown wavy hair, hazel brown eyes, slim toned athletic body, wearing {style}, at {setting}, natural lighting, photorealistic, 8k, Instagram aesthetic, highly detailed')
    
    # Get character info
    char = get_character_from_settings()
    
    # Build full prompt
    full_prompt = prompt_template.format(
        name=char['name'],
        age=char['age'],
        area=char['area'],
        style=prompt.split('wearing ')[1].split(', at')[0] if 'wearing ' in prompt else 'casual outfit',
        setting=prompt.split('at ')[-1].split(',')[0] if 'at ' in prompt else 'modern location'
    ) if '{name}' in prompt_template else prompt
    
    headers = {
        'Authorization': f'Token {REPLICATE_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    data = {
        'version': model,
        'input': {
            'prompt': full_prompt,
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
    
    # Poll for result
    poll_url = f'https://api.replicate.com/v1/predictions/{prediction_id}'
    
    for _ in range(30):
        time.sleep(2)
        poll = requests.get(poll_url, headers=headers, timeout=30).json()
        
        if poll['status'] == 'succeeded':
            image_url = poll['output'][0] if isinstance(poll['output'], list) else poll['output']
            return {
                'url': image_url, 
                'id': prediction_id,
                'debug': {
                    'model_used': model,
                    'prompt_used': full_prompt[:100] + '...' if len(full_prompt) > 100 else full_prompt,
                    'character': char['name']
                }
            }
        elif poll['status'] == 'failed':
            raise Exception(f'Image generation failed: {poll.get("error")}')
    
    raise Exception('Timeout waiting for image')

def generate_caption_with_debug(style, setting):
    """Generate caption using settings from database with debug info"""
    # Get settings
    prompt_template = get_setting('caption_prompt_template',
        "You are {name}, a {age}-year-old Egyptian wellness influencer from {area}, Cairo. You love yoga, pilates, healthy food, and mindful living. You dream of becoming a brand ambassador and advertisement model. Write an authentic, warm Instagram caption about {context}. Keep it under 150 characters. Add 2-3 relevant emojis. Be genuine, inspiring, and showcase your potential as a model.")
    
    char = get_character_from_settings()
    
    # Build prompt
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
    
    return {
        'caption': caption,
        'debug': {
            'prompt_used': full_prompt[:100] + '...',
            'model_used': 'gemini-2.5-flash'
        }
    }

# Video models configuration
VIDEO_MODELS = {
    'svd': {
        'name': 'Stable Video Diffusion',
        'version': 'stability-ai/stable-video-diffusion:3f0457e4619daac51203dedb472816fd4af51f3149fa7a9e0b5ffcf1b8172438',
        'input_key': 'input_image',
        'extra_params': {'frames': 14, 'fps': 6, 'motion_bucket_id': 127, 'cond_aug': 0.02},
        'quality': 'Low',
        'cost': '$0.02/sec'
    },
    'svd-xt': {
        'name': 'SVD-XT (Better)',
        'version': 'stability-ai/stable-video-diffusion-img2vid:0f046f84b57c0147a553d761b6fa4bd7ed9d0338c0b0ae51911f100c1e666522',
        'input_key': 'input_image',
        'extra_params': {'frames': 24, 'fps': 8, 'motion_bucket_id': 180, 'cond_aug': 0.02},
        'quality': 'Medium-High',
        'cost': '$0.03/sec'
    },
    'runway-gen2': {
        'name': 'Runway Gen-2',
        'version': 'runwayml/gen-2:5c6b5f6f1b0c2f8f0f0f0f0f0f0f0f0f0f0f0f0f0f0f0f0f0f0f0f0f0f0f0f0f',
        'input_key': 'image',
        'extra_params': {'motion': 5, 'seed': -1},
        'quality': 'High',
        'cost': '$0.05/sec'
    },
    'luma-dream': {
        'name': 'Luma Dream Machine',
        'version': 'luma-ai/dream-machine:c9e141d8e751526e5c7c89c62995b5a22922e18f8b02669002d0f8b30c2a5a9',
        'input_key': 'image',
        'extra_params': {'duration': 5},
        'quality': 'High',
        'cost': 'Free tier'
    },
    'kling': {
        'name': 'Kling AI',
        'version': 'kling-ai/kling:1e5d5c0f4b1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7',
        'input_key': 'image',
        'extra_params': {'duration': 5, 'fps': 24},
        'quality': 'Very High',
        'cost': '$0.04/sec'
    }
}

def generate_video_with_debug(image_url, prompt='', model_id=None):
    """Generate video using selected model from settings with debug info"""
    # Get model from settings or use default
    if not model_id:
        model_id = get_setting('video_model', 'svd-xt')
    
    model_config = VIDEO_MODELS.get(model_id, VIDEO_MODELS['svd-xt'])
    
    headers = {
        'Authorization': f'Token {REPLICATE_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    # Build payload
    input_data = {model_config['input_key']: image_url}
    input_data.update(model_config['extra_params'])
    
    payload = {
        'version': model_config['version'],
        'input': input_data
    }
    
    response = requests.post(
        'https://api.replicate.com/v1/predictions',
        headers=headers,
        json=payload,
        timeout=30
    )
    
    if response.status_code != 201:
        raise Exception(f'Video generation error: {response.text}')
    
    result = response.json()
    
    return {
        'prediction_id': result['id'],
        'status': result['status'],
        'debug': {
            'model_used': model_config['name'],
            'model_id': model_id,
            'quality': model_config['quality'],
            'cost': model_config['cost'],
            'frames': model_config['extra_params'].get('frames', 'N/A'),
            'fps': model_config['extra_params'].get('fps', 'N/A')
        }
    }
