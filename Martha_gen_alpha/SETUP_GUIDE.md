# Martha Gen Alpha - Complete Setup Guide

## 🚀 Quick Start

```bash
# 1. Run setup script
bash setup.sh

# 2. Edit environment variables
nano .env

# 3. Start the application
python3 run.py

# (Optional) Start app + scheduler daemon
./start_all.sh

# 4. Open browser
http://localhost:7000
```

## 📋 Features

### Core Features
- ✅ **AI Image Generation** - Replicate API (Flux model)
- ✅ **AI Caption Writing** - Google Gemini API
- ✅ **Character Management** - Create and manage AI influencers
- ✅ **Content Bank** - Store and organize generated content
- ✅ **Post Scheduling** - Plan your content calendar
- ✅ **Analytics Dashboard** - Track performance metrics
- ✅ **Multi-user Support** - Admin and regular users

### Modern Tech Stack
- **Backend:** Flask + SQLAlchemy + Flask-JWT-Extended
- **Frontend:** Tailwind CSS + Alpine.js
- **Database:** SQLite (dev) / PostgreSQL (prod)
- **Authentication:** JWT tokens

## 🔑 API Keys Required

### 1. Replicate API (for image generation)
1. Go to https://replicate.com/account/api-tokens
2. Create a new token
3. Add to `.env`: `REPLICATE_API_TOKEN=your_token`

### 2. Google Gemini API (for captions)
1. Go to https://aistudio.google.com/app/apikey
2. Create new API key
3. Add to `.env`: `GOOGLE_API_KEY=your_key`

## 🎨 User Interface

### Pages
- `/` - Landing page
- `/login` - Authentication
- `/dashboard` - Main dashboard with stats
- `/characters` - Manage AI influencers
- `/content` - Generate and manage content
- `/scheduler` - Schedule posts
- `/analytics` - View performance
- `/settings` - Configuration

### Design
- Dark sidebar + light content area
- Modern card-based layout
- Responsive (mobile-friendly)
- Tailwind CSS styling

## 📁 Project Structure

```
Martha_gen_alpha/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── run.py                # Production runner
├── init_db.py            # Database initialization
├── setup.sh              # Setup script
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
├── models/               # Database models
│   ├── __init__.py
│   └── database.py       # User, Character, Post models
├── api/                  # REST API routes
│   ├── __init__.py
│   └── routes.py         # API endpoints
├── utils/                # Helper utilities
│   ├── __init__.py
│   └── ai_generator.py   # AI generation logic
├── templates/            # HTML templates
│   ├── index.html        # Landing page
│   ├── login.html        # Login page
│   ├── dashboard.html    # Main dashboard
│   ├── characters.html   # Character management
│   └── ...
├── static/               # Static assets
│   ├── css/
│   ├── js/
│   └── images/
└── uploads/              # Generated images
```

## 🔒 Security

- Passwords hashed with bcrypt
- JWT tokens for authentication
- API keys stored in environment variables
- CSRF protection
- Input validation

## 🚀 Deployment

### Option 1: Self-hosted
```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export FLASK_DEBUG=False
export SECRET_KEY=your-secret

# Run with gunicorn
gunicorn -w 4 -b 0.0.0.0:5001 app:create_app()
```

### Option 2: Docker
```bash
# Build image
docker build -t martha-alpha .

# Run container
docker run -p 5001:5001 --env-file .env martha-alpha
```

### Option 3: Cloud (Render/Railway)
1. Push to GitHub
2. Connect to Render/Railway
3. Add environment variables
4. Deploy

## 📝 API Endpoints

### Authentication
- `POST /api/auth/register` - Create account
- `POST /api/auth/login` - Get JWT token

### Characters
- `GET /api/characters` - List characters
- `POST /api/characters` - Create character
- `GET /api/characters/<id>` - Get character

### Posts
- `GET /api/posts` - List posts
- `POST /api/posts` - Create post
- `POST /api/posts/<id>/generate` - Generate AI content

### Stats
- `GET /api/stats` - Dashboard statistics

## 🐛 Troubleshooting

### Database errors
```bash
# Reset database
rm martha_alpha.db
python3 init_db.py
```

### API key errors
- Check `.env` file exists
- Verify API keys are valid
- Restart the application

### Port already in use
```bash
# Change port in .env
PORT=5002
```

## 🔄 Migration from Martha_gen (Original)

To migrate content from the old version:

1. Copy images from `Martha_gen/uploads/` to `Martha_gen_alpha/uploads/`
2. Export database from old version
3. Import to new database (or recreate content)

## 💡 Tips

1. **Start small** - Create one character first
2. **Test generation** - Try generating 1-2 images before bulk
3. **Monitor costs** - Replicate charges per image generation
4. **Backup regularly** - Export database periodically

## 📞 Support

For issues or questions:
- Check logs in terminal
- Review `.env` configuration
- Ensure API keys are valid

---

**Ready to create amazing AI content!** 🚀
