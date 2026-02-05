# setup.sh - Martha Gen Alpha Setup Script
#!/bin/bash

echo "╔════════════════════════════════════════════════════════════╗"
echo "║   Martha Gen Alpha - Setup Script                         ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    echo "→ Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "→ Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "→ Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Create .env file if not exists
if [ ! -f ".env" ]; then
    echo "→ Creating .env file..."
    cat > .env << 'EOF'
# Martha Gen Alpha - Environment Configuration

# Flask
SECRET_KEY=your-secret-key-here-change-in-production
FLASK_DEBUG=False

# Database
DATABASE_URL=sqlite:///martha_alpha.db

# JWT
JWT_SECRET_KEY=your-jwt-secret-key-here

# API Keys (Required for AI generation)
REPLICATE_API_TOKEN=your_replicate_token_here
GOOGLE_API_KEY=your_gemini_api_key_here

# Social Media (Optional - for auto-posting)
INSTAGRAM_USERNAME=
INSTAGRAM_PASSWORD=
TIKTOK_USERNAME=
TIKTOK_PASSWORD=
EOF
    echo "✓ Created .env file - Please edit with your API keys"
fi

# Initialize database
echo "→ Initializing database..."
python3 init_db.py

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║   ✅ Setup Complete!                                       ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "Next steps:"
echo "  1. Edit .env file with your API keys"
echo "  2. Run: python3 run.py"
echo "  3. Open: http://localhost:5001"
echo ""
echo "Default login:"
echo "  Username: admin"
echo "  Password: admin123"
echo ""
