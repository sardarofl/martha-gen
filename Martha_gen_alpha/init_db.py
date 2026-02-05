# init_db.py - Initialize database with default data
from app import create_app
from models import db, User, Character, Settings
from config import Config

def init_database():
    app = create_app()
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database tables created")
        
        # Create default admin if not exists
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@martha.local',
                is_admin=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            print("✅ Default admin created (admin/admin123)")
        
        # Create default Nour character if not exists
        if not Character.query.filter_by(name='Nour 2amar').first():
            nour = Character(
                name='Nour 2amar',
                age=24,
                location='Tagammo3, Cairo',
                bio='Egyptian wellness influencer passionate about yoga, pilates, and mindful living. Dreaming of becoming a brand ambassador.',
                personality='Warm, authentic, inspiring, down-to-earth',
                instagram_handle='nour.wellness.cairo',
                tiktok_handle='nour.wellness.cairo',
                user_id=1  # admin user
            )
            db.session.add(nour)
            print("✅ Default character created: Nour 2amar")
        
        # Set default settings
        default_settings = {
            'auto_post_enabled': 'true',
            'default_character_id': '1',
            'site_name': 'Martha Gen Alpha',
            'max_posts_per_day': '5'
        }
        
        for key, value in default_settings.items():
            if not Settings.query.filter_by(key=key).first():
                Settings.set(key, value)
        
        print("✅ Default settings configured")
        
        db.session.commit()
        print("\n🎉 Database initialized successfully!")
        print("\nLogin credentials:")
        print("  Username: admin")
        print("  Password: admin123")
        print("\nDefault character: Nour 2amar (ready to generate content)")

if __name__ == '__main__':
    init_database()
