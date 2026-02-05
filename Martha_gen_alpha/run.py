# run.py - Production runner
from app import create_app
import os

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 7000))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    print(f"""
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║   🚀 Martha Gen Alpha                                      ║
║   AI-Powered Content Generation Platform                   ║
║                                                            ║
║   URL: http://localhost:{port}                           ║
║                                                            ║
║   Default Login:                                           ║
║     Username: admin                                        ║
║     Password: admin123                                     ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    app.run(host='0.0.0.0', port=port, debug=debug)
