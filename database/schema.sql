-- SQLite schema for FRUIT X ARENA

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password_hash TEXT,
    coins INTEGER DEFAULT 250,
    xp INTEGER DEFAULT 0,
    level INTEGER DEFAULT 1,
    high_score INTEGER DEFAULT 0,
    selected_blade TEXT DEFAULT 'Neon Blade',
    blade_inventory TEXT DEFAULT 'Neon Blade,Cyberpunk Blade',
    achievements TEXT DEFAULT '',
    daily_reward_claimed INTEGER DEFAULT 0,
    streak INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS leaderboard (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    score INTEGER,
    coins INTEGER,
    streak INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
