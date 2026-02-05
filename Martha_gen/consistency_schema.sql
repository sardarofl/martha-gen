-- Character consistency support
CREATE TABLE IF NOT EXISTS character_references (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    character_id TEXT,
    reference_type TEXT, -- 'face', 'full_body', 'outfit'
    reference_image_url TEXT,
    description TEXT,
    seed INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_char_ref_character ON character_references(character_id);

-- Add consistency settings to admin_settings
INSERT OR IGNORE INTO admin_settings (setting_key, setting_value) VALUES
('consistency_mode', 'off'),
('consistency_strength', '0.7'),
('character_seed', '123456'),
('use_reference_image', 'false'),
('reference_image_url', '');
