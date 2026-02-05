-- Database schema for AI Content Generator
-- Run this to set up the database

CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prediction_id TEXT UNIQUE,
    character_id TEXT,
    character_name TEXT,
    image_url TEXT,
    caption TEXT,
    hashtags TEXT,
    full_post TEXT,
    style TEXT,
    setting TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'active'
);

CREATE INDEX IF NOT EXISTS idx_posts_created ON posts(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_posts_character ON posts(character_id);

-- Hashtag sets storage (for manually researched hashtags)
CREATE TABLE IF NOT EXISTS hashtag_sets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT,
    hashtags TEXT,
    source TEXT DEFAULT 'manual',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_hashtag_category ON hashtag_sets(category);
