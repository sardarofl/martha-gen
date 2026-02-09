# app.py - Martha Gen Alpha
from flask import Flask, render_template, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from config import Config
from models import db
from api import api_bp
import os

def create_app():
    app = Flask(__name__, 
                template_folder='templates',
                static_folder='static')
    
    app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    jwt = JWTManager(app)
    CORS(app)
    
    # Register blueprints
    app.register_blueprint(api_bp)
    
    # Create uploads directory
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        
        # Create default admin user if not exists
        from models import User
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@martha.local',
                is_admin=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("✅ Default admin created: admin/admin123")
    
    # Routes
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/login')
    def login():
        return render_template('login.html')
    
    @app.route('/dashboard')
    def dashboard():
        return render_template('dashboard.html')
    
    @app.route('/characters')
    def characters():
        return render_template('characters.html')
    
    @app.route('/content')
    def content():
        return render_template('content.html')
    
    @app.route('/scheduler')
    def scheduler():
        return render_template('scheduler.html')
    
    @app.route('/analytics')
    def analytics():
        return render_template('analytics.html')
    
    @app.route('/settings')
    def settings():
        return render_template('settings.html')

    @app.route('/gallery')
    def gallery():
        return render_template('gallery.html')
    
    # Serve uploads
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        resp = send_from_directory(app.config['UPLOAD_FOLDER'], filename)
        if filename.lower().endswith('.mp4'):
            resp.headers['Content-Type'] = 'video/mp4'
            resp.headers['Content-Disposition'] = f'inline; filename="{filename}"'
            resp.headers['Accept-Ranges'] = 'bytes'
        return resp

    @app.route('/downloads/<path:filename>')
    def download_file(filename):
        resp = send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)
        if filename.lower().endswith('.mp4'):
            resp.headers['Content-Type'] = 'video/mp4'
            resp.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
        return resp
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5001, debug=True)
