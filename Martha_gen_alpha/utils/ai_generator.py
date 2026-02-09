# utils/ai_generator.py
import requests
import json
import os
from datetime import datetime

class AIGenerator:
    def __init__(self, replicate_token, gemini_key, image_model=None):
        self.replicate_token = replicate_token
        self.gemini_key = gemini_key
        self.image_model = image_model or 'google/nano-banana'

    def build_image_prompt(self, character, style, setting, template=None):
        prompt_template = template or (
            "professional photo of {name}, {age} year old Egyptian woman from {area}, "
            "long dark brown wavy hair, hazel brown eyes, slim toned athletic body, "
            "wearing {style}, at {setting}, natural lighting, photorealistic, 8k, "
            "Instagram aesthetic, highly detailed"
        )
        return prompt_template.format(
            name=character.get('name'),
            age=character.get('age'),
            area=character.get('location'),
            style=style,
            setting=setting
        )

    def generate_image(self, character, style, setting, output_path, prompt_template=None, extra_images=None, aspect_ratio='4:5'):
        """Generate AI image using Replicate"""
        
        prompt = self.build_image_prompt(character, style, setting, prompt_template)
        
        headers = {
            'Authorization': f'Token {self.replicate_token}',
            'Content-Type': 'application/json'
        }
        
        input_payload = {
            'prompt': prompt,
            'num_outputs': 1,
            'aspect_ratio': aspect_ratio
        }
        images = []
        ref_img = character.get('reference_image_url')
        if ref_img:
            images.append(ref_img)
        if extra_images:
            images.extend([u for u in extra_images if u])
        if images:
            input_payload['input_image'] = images
            input_payload['image_input'] = images
            input_payload['aspect_ratio'] = aspect_ratio

        data = {
            'version': self.image_model,
            'input': input_payload
        }
        
        try:
            # Start prediction
            response = requests.post(
                'https://api.replicate.com/v1/predictions',
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code != 201:
                return {'success': False, 'error': response.text}
            
            result = response.json()
            prediction_id = result['id']
            
            # Poll for result
            poll_url = f'https://api.replicate.com/v1/predictions/{prediction_id}'
            
            for _ in range(30):
                time.sleep(2)
                poll = requests.get(poll_url, headers=headers, timeout=30).json()
                
                if poll['status'] == 'succeeded':
                    image_url = poll['output'][0] if isinstance(poll['output'], list) else poll['output']
                    
                    # Download image
                    img_response = requests.get(image_url, timeout=30)
                    if img_response.status_code == 200:
                        # Save as JPEG for better iPhone compatibility
                        try:
                            from io import BytesIO
                            from PIL import Image
                            img = Image.open(BytesIO(img_response.content)).convert('RGB')
                            img.save(output_path, format='JPEG', quality=95)
                        except Exception:
                            with open(output_path, 'wb') as f:
                                f.write(img_response.content)
                        
                        return {
                            'success': True,
                            'image_url': image_url,
                            'local_path': output_path,
                            'prompt': prompt,
                            'model': self.image_model,
                            'request_payload': data
                        }
                
                elif poll['status'] == 'failed':
                    return {'success': False, 'error': poll.get('error', 'Generation failed')}
            
            return {'success': False, 'error': 'Timeout waiting for image'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def generate_image_with_prompt(self, prompt, output_path, extra_images=None, aspect_ratio='4:5'):
        """Generate AI image using a raw prompt"""
        headers = {
            'Authorization': f'Token {self.replicate_token}',
            'Content-Type': 'application/json'
        }
        input_payload = {
            'prompt': prompt,
            'num_outputs': 1,
            'aspect_ratio': '4:5'
        }
        if extra_images:
            images = [u for u in extra_images if u]
            if images:
                input_payload['input_image'] = images
                input_payload['image_input'] = images
                input_payload['aspect_ratio'] = aspect_ratio

        data = {
            'version': self.image_model,
            'input': input_payload
        }
        try:
            response = requests.post(
                'https://api.replicate.com/v1/predictions',
                headers=headers,
                json=data,
                timeout=30
            )
            if response.status_code != 201:
                return {'success': False, 'error': response.text}
            result = response.json()
            prediction_id = result['id']
            poll_url = f'https://api.replicate.com/v1/predictions/{prediction_id}'
            for _ in range(30):
                time.sleep(2)
                poll = requests.get(poll_url, headers=headers, timeout=30).json()
                if poll['status'] == 'succeeded':
                    image_url = poll['output'][0] if isinstance(poll['output'], list) else poll['output']
                    img_response = requests.get(image_url, timeout=30)
                    if img_response.status_code == 200:
                        try:
                            from io import BytesIO
                            from PIL import Image
                            img = Image.open(BytesIO(img_response.content)).convert('RGB')
                            img.save(output_path, format='JPEG', quality=95)
                        except Exception:
                            with open(output_path, 'wb') as f:
                                f.write(img_response.content)
                        return {
                            'success': True,
                            'image_url': image_url,
                            'local_path': output_path,
                            'prompt': prompt,
                            'model': self.image_model,
                            'request_payload': data
                        }
                elif poll['status'] == 'failed':
                    return {'success': False, 'error': poll.get('error', 'Generation failed')}
            return {'success': False, 'error': 'Timeout waiting for image'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def generate_caption(self, character, style, setting):
        """Generate caption using Gemini"""
        
        prompt = f"""You are {character['name']}, a {character['age']}-year-old Egyptian wellness influencer from {character['location']}. 
You love yoga, pilates, healthy food, and mindful living. 
You dream of becoming a brand ambassador and advertisement model.

Write an authentic, warm Instagram caption about wearing {style} at {setting}.
Keep it under 150 words. Add 2-3 relevant emojis. 
Be genuine, inspiring, and showcase your potential as a model.

Also include 10-15 relevant hashtags at the end."""
        
        try:
            url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={self.gemini_key}'
            
            data = {
                'contents': [{
                    'role': 'user',
                    'parts': [{'text': prompt}]
                }],
                'generationConfig': {
                    'maxOutputTokens': 300,
                    'temperature': 0.7
                }
            }
            
            response = requests.post(url, json=data, timeout=30)
            result = response.json()
            
            if 'candidates' in result and result['candidates']:
                text = result['candidates'][0]['content']['parts'][0]['text']
                
                # Split caption and hashtags
                lines = text.split('\n')
                caption_lines = []
                hashtag_lines = []
                
                for line in lines:
                    if line.strip().startswith('#'):
                        hashtag_lines.append(line.strip())
                    else:
                        caption_lines.append(line)
                
                caption = '\n'.join(caption_lines).strip()
                hashtags = ' '.join(hashtag_lines)
                
                return {
                    'success': True,
                    'caption': caption,
                    'hashtags': hashtags,
                    'full_text': text
                }
            
            return {'success': False, 'error': 'No response from Gemini'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def generate_content_batch(self, character, count=5):
        """Generate multiple content pieces"""
        
        styles = [
            "casual summer dress",
            "yoga outfit",
            "sportswear",
            "elegant evening wear",
            "beachwear",
            "gym clothes",
            "street style"
        ]
        
        settings = [
            "Cairo cafe",
            "Tagammo3 park",
            "Nile view at sunset",
            "modern gym",
            "yoga studio",
            "beach in Alexandria",
            "Zamalek streets"
        ]
        
        results = []
        for i in range(count):
            style = __import__('random').choice(styles)
            setting = __import__('random').choice(settings)
            
            caption_result = self.generate_caption(character, style, setting)
            
            if caption_result['success']:
                results.append({
                    'style': style,
                    'setting': setting,
                    'caption': caption_result['caption'],
                    'hashtags': caption_result['hashtags']
                })
        
        return results

import time
import random
