# models/database.py
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import bcrypt

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    characters = db.relationship('Character', backref='owner', lazy=True)
    posts = db.relationship('Post', backref='creator', lazy=True)
    
    def set_password(self, password):
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'is_admin': self.is_admin,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None
        }

class Character(db.Model):
    __tablename__ = 'characters'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer)
    location = db.Column(db.String(100))
    bio = db.Column(db.Text)
    style_prompt = db.Column(db.Text)  # AI prompt for image generation
    reference_image_url = db.Column(db.Text)
    personality = db.Column(db.Text)
    instagram_handle = db.Column(db.String(100))
    tiktok_handle = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relationships
    posts = db.relationship('Post', backref='character', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'age': self.age,
            'location': self.location,
            'bio': self.bio,
            'personality': self.personality,
            'style_prompt': self.style_prompt,
            'reference_image_url': self.reference_image_url,
            'instagram_handle': self.instagram_handle,
            'tiktok_handle': self.tiktok_handle,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }

class Post(db.Model):
    __tablename__ = 'posts'
    
    id = db.Column(db.Integer, primary_key=True)
    caption = db.Column(db.Text)
    hashtags = db.Column(db.Text)
    image_url = db.Column(db.String(500))
    local_path = db.Column(db.String(500))
    style = db.Column(db.String(100))  # e.g., "casual summer dress"
    setting = db.Column(db.String(100))  # e.g., "Cairo cafe"
    setting_image_url = db.Column(db.Text)
    aspect_ratio = db.Column(db.String(10), default='4:5')
    image_model = db.Column(db.String(100))
    video_prompt = db.Column(db.Text)
    video_url = db.Column(db.String(500))
    video_path = db.Column(db.String(500))
    status = db.Column(db.String(20), default='draft')  # draft, scheduled, posted, failed
    
    # Platform status
    instagram_posted = db.Column(db.Boolean, default=False)
    instagram_url = db.Column(db.String(500))
    instagram_posted_at = db.Column(db.DateTime)
    
    tiktok_posted = db.Column(db.Boolean, default=False)
    tiktok_url = db.Column(db.String(500))
    tiktok_posted_at = db.Column(db.DateTime)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    scheduled_for = db.Column(db.DateTime)
    posted_at = db.Column(db.DateTime)
    
    # Analytics
    likes = db.Column(db.Integer, default=0)
    comments = db.Column(db.Integer, default=0)
    views = db.Column(db.Integer, default=0)
    
    # Foreign keys
    character_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'caption': self.caption,
            'hashtags': self.hashtags,
            'image_url': self.image_url,
            'local_path': self.local_path,
            'style': self.style,
            'setting': self.setting,
            'setting_image_url': self.setting_image_url,
            'aspect_ratio': self.aspect_ratio,
            'image_model': self.image_model,
            'video_prompt': self.video_prompt,
            'video_url': self.video_url,
            'video_path': self.video_path,
            'status': self.status,
            'instagram_posted': self.instagram_posted,
            'instagram_url': self.instagram_url,
            'tiktok_posted': self.tiktok_posted,
            'tiktok_url': self.tiktok_url,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'scheduled_for': self.scheduled_for.isoformat() if self.scheduled_for else None,
            'likes': self.likes,
            'comments': self.comments,
            'views': self.views
        }

class Batch(db.Model):
    __tablename__ = 'batches'

    id = db.Column(db.Integer, primary_key=True)
    prompt = db.Column(db.Text)
    language = db.Column(db.String(20))
    output_format = db.Column(db.String(30))  # image_only | image_text
    aspect_ratio = db.Column(db.String(10), default='4:5')
    count = db.Column(db.Integer, default=5)
    style_image_url = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    items = db.relationship('BatchItem', backref='batch', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'prompt': self.prompt,
            'language': self.language,
            'output_format': self.output_format,
            'aspect_ratio': self.aspect_ratio,
            'count': self.count,
            'style_image_url': self.style_image_url,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class BatchItem(db.Model):
    __tablename__ = 'batch_items'

    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey('batches.id'), nullable=False)
    caption = db.Column(db.Text)
    image_url = db.Column(db.String(500))
    local_path = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'batch_id': self.batch_id,
            'caption': self.caption,
            'image_url': self.image_url,
            'local_path': self.local_path,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class HiddenMedia(db.Model):
    __tablename__ = 'hidden_media'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    url = db.Column(db.Text, nullable=False)
    media_type = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Settings(db.Model):
    __tablename__ = 'settings'
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @staticmethod
    def get(key, default=None):
        setting = Settings.query.filter_by(key=key).first()
        return setting.value if setting else default
    
    @staticmethod
    def set(key, value):
        setting = Settings.query.filter_by(key=key).first()
        if setting:
            setting.value = value
        else:
            setting = Settings(key=key, value=value)
            db.session.add(setting)
        db.session.commit()

class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text)
    status = db.Column(db.String(20))  # success, error, warning
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    def to_dict(self):
        return {
            'id': self.id,
            'action': self.action,
            'details': self.details,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }
