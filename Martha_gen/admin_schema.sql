-- Admin settings storage
CREATE TABLE IF NOT EXISTS admin_settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    setting_key TEXT UNIQUE,
    setting_value TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert default settings
INSERT OR IGNORE INTO admin_settings (setting_key, setting_value) VALUES
('image_model', 'black-forest-labs/flux-schnell'),
('image_prompt_template', 'professional photo of {name}, {age} year old Egyptian woman, {area} Cairo, long dark brown wavy hair, hazel brown eyes, slim toned athletic body, wearing {style}, at {setting}, natural lighting, photorealistic, 8k, Instagram aesthetic, highly detailed'),
('video_model', 'stability-ai/stable-video-diffusion'),
('caption_prompt_template', 'You are {name}, a {age}-year-old Egyptian wellness influencer from {area}, Cairo. You love yoga, pilates, healthy food, and mindful living. You dream of becoming a brand ambassador and advertisement model. Write an authentic, warm Instagram caption about {context}. Keep it under 150 characters. Add 2-3 relevant emojis. Be genuine, inspiring, and showcase your potential as a model.'),
('character_name', 'Nour 2amar'),
('character_age', '24'),
('character_area', 'Tagammo3'),
('replicate_token', 'YOUR_REPLICATE_TOKEN'),
('gemini_token', 'YOUR_GEMINI_API_KEY');
