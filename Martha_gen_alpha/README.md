# Martha Gen Alpha - Modern AI Content Platform

A professional AI-powered content generation and social media management platform.

## Features

- 🤖 AI Image Generation (Replicate + Gemini)
- 📱 Social Media Automation (Instagram, TikTok)
- 📊 Analytics Dashboard
- 🎨 Content Management
- 👤 Multi-user Support
- 🌙 Dark/Light Mode
- 📱 Responsive Design

## Tech Stack

- **Backend:** Flask + SQLAlchemy + Flask-JWT-Extended
- **Frontend:** Tailwind CSS + Alpine.js
- **Database:** SQLite (dev) / PostgreSQL (prod)
- **AI:** Replicate (images) + Google Gemini (text)

## Installation

```bash
pip install -r requirements.txt
python app.py
```

## Structure

```
Martha_gen_alpha/
├── app.py                 # Main application
├── models/               # Database models
├── api/                  # REST API endpoints
├── templates/            # HTML templates
├── static/              # CSS, JS, images
└── utils/               # Helper functions
```

## API Keys Required

- REPLICATE_API_TOKEN
- GOOGLE_API_KEY (Gemini)

Add to `.env` file.
