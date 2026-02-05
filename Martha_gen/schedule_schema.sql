-- Scheduled Posts Table
CREATE TABLE IF NOT EXISTS scheduled_posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER,
    image_url TEXT NOT NULL,
    video_url TEXT,
    caption TEXT,
    hashtags TEXT,
    content_type TEXT DEFAULT 'post', -- 'post' or 'reel'
    scheduled_date DATE NOT NULL,
    scheduled_time TIME NOT NULL,
    status TEXT DEFAULT 'active', -- 'active', 'paused', 'posted', 'failed'
    instagram_post_id TEXT,
    posted_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (post_id) REFERENCES posts(id)
);

CREATE INDEX IF NOT EXISTS idx_scheduled_date ON scheduled_posts(scheduled_date);
CREATE INDEX IF NOT EXISTS idx_scheduled_status ON scheduled_posts(status);

-- Instagram Settings
CREATE TABLE IF NOT EXISTS instagram_settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    access_token TEXT,
    page_id TEXT,
    instagram_account_id TEXT,
    username TEXT,
    is_connected INTEGER DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert default
INSERT OR IGNORE INTO instagram_settings (id) VALUES (1);
