# ============================================
# MARTHA GEN ALPHA - CONFIGURATION
# ============================================

import os
from datetime import timedelta

class Config:
    # App
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///martha_alpha.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # File Uploads
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # API Keys (Load from environment in production)
    REPLICATE_API_TOKEN = os.environ.get('REPLICATE_API_TOKEN', 'YOUR_REPLICATE_TOKEN')
    GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY', 'YOUR_GEMINI_API_KEY')
    IMAGE_MODEL = os.environ.get('IMAGE_MODEL', 'google/nano-banana')
    
    # Content Settings
    DEFAULT_CHARACTER = {
        'name': 'Nour 2amar',
        'age': 24,
        'location': 'Tagammo3, Cairo',
        'style': 'Wellness influencer, yoga enthusiast',
        'traits': 'Warm, authentic, inspiring'
    }
    
    # Social Media
    INSTAGRAM_USERNAME = os.environ.get('INSTAGRAM_USERNAME', '')
    INSTAGRAM_PASSWORD = os.environ.get('INSTAGRAM_PASSWORD', '')
    TIKTOK_USERNAME = os.environ.get('TIKTOK_USERNAME', '')
    TIKTOK_PASSWORD = os.environ.get('TIKTOK_PASSWORD', '')
    
    # Automation
    AUTO_POST_ENABLED = True
    POST_TIMES = ['09:00', '15:00', '21:00']  # UTC
