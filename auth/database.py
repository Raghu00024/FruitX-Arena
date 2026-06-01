import os
import sqlite3
import hashlib
import binascii
from auth.user import UserProfile


class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self.cursor = self.connection.cursor()

    def initialize(self):
        self.cursor.execute(
            """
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
                streak INTEGER DEFAULT 0,
                games_played INTEGER DEFAULT 0,
                last_played TIMESTAMP
            )
            """
        )
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS leaderboard (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                score INTEGER,
                coins INTEGER,
                streak INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.connection.commit()
        self._ensure_column("users", "games_played", "INTEGER DEFAULT 0")
        self._ensure_column("users", "last_played", "TIMESTAMP")
        self._ensure_column("users", "last_login", "INTEGER DEFAULT 0")
        if self._leaderboard_is_empty():
            self._populate_leaderboard_samples()

    def _column_exists(self, table: str, column: str) -> bool:
        self.cursor.execute(f"PRAGMA table_info({table})")
        return any(row[1] == column for row in self.cursor.fetchall())

    def _ensure_column(self, table: str, column: str, definition: str) -> None:
        if not self._column_exists(table, column):
            try:
                self.cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
                self.connection.commit()
            except sqlite3.OperationalError:
                pass

    def _leaderboard_is_empty(self) -> bool:
        self.cursor.execute("SELECT 1 FROM leaderboard LIMIT 1")
        return self.cursor.fetchone() is None

    def _populate_leaderboard_samples(self) -> None:
        sample_scores = [
            ("Raghu Prasad", 85000, 500, 12),
            ("Nandini", 23500, 200, 4),
            ("Shashi", 22100, 180, 3),
            ("vyshnavi", 20800, 170, 3),
            ("Priya", 19900, 140, 2),
            ("cheery", 18500, 130, 2),
            ("Kiran yadav", 17200, 120, 2),
            ("lasya", 16800, 110, 2),
            ("Vivek", 15700, 100, 1),
            ("sravani", 14900, 90, 1),
        ]
        self.cursor.executemany(
            "INSERT INTO leaderboard (username, score, coins, streak) VALUES (?, ?, ?, ?)",
            sample_scores,
        )
        self.connection.commit()

    def hash_password(self, password: str) -> str:
        salt = hashlib.sha256(os.urandom(64)).hexdigest().encode("ascii")
        hash_bytes = hashlib.pbkdf2_hmac("sha512", password.encode("utf-8"), salt, 100000)
        pwd_hash = binascii.hexlify(hash_bytes)
        return (salt + pwd_hash).decode("ascii")

    def verify_password(self, stored_password: str, provided_password: str) -> bool:
        salt = stored_password[:64].encode("ascii")
        stored_hash = stored_password[64:]
        hash_bytes = hashlib.pbkdf2_hmac("sha512", provided_password.encode("utf-8"), salt, 100000)
        pwd_hash = binascii.hexlify(hash_bytes).decode("ascii")
        return pwd_hash == stored_hash

    def signup(self, username: str, password: str) -> bool:
        try:
            password_hash = self.hash_password(password)
            self.cursor.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, password_hash),
            )
            self.connection.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def login(self, username: str, password: str) -> UserProfile | None:
        self.cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,),
        )
        record = self.cursor.fetchone()
        if record and self.verify_password(record["password_hash"], password):
            profile = self.record_to_profile(record)
            self._set_last_login(profile.username)
            return profile
        return None

    def record_to_profile(self, record: sqlite3.Row) -> UserProfile:
        inventory = [item.strip() for item in record["blade_inventory"].split(",") if item.strip()]
        achievements = [item.strip() for item in record["achievements"].split(",") if item.strip()]
        return UserProfile(
            user_id=record["id"],
            username=record["username"],
            coins=record["coins"],
            xp=record["xp"],
            level=record["level"],
            high_score=record["high_score"],
            selected_blade=record["selected_blade"],
            blade_inventory=inventory,
            achievements=achievements,
            daily_reward_claimed=bool(record["daily_reward_claimed"]),
            streak=record["streak"],
            games_played=record["games_played"] if "games_played" in record.keys() else 0,
            last_played=record["last_played"] if "last_played" in record.keys() else None,
        )

    def save_profile(self, profile: UserProfile):
        inventory_text = ",".join(profile.blade_inventory)
        achievements_text = ",".join(profile.achievements)
        self.cursor.execute(
            """
            UPDATE users SET coins = ?, xp = ?, level = ?, high_score = ?, selected_blade = ?,
            blade_inventory = ?, achievements = ?, daily_reward_claimed = ?, streak = ?,
            games_played = ?, last_played = ?
            WHERE id = ?
            """,
            (
                profile.coins,
                profile.xp,
                profile.level,
                profile.high_score,
                profile.selected_blade,
                inventory_text,
                achievements_text,
                int(profile.daily_reward_claimed),
                profile.streak,
                profile.games_played,
                profile.last_played,
                profile.user_id,
            ),
        )
        self.connection.commit()
        self._set_last_login(profile.username)

    def _set_last_login(self, username: str) -> None:
        self.cursor.execute("UPDATE users SET last_login = 0")
        self.cursor.execute("UPDATE users SET last_login = 1 WHERE username = ?", (username,))
        self.connection.commit()

    def clear_last_login(self) -> None:
        self.cursor.execute("UPDATE users SET last_login = 0")
        self.connection.commit()

    def get_last_logged_in_profile(self) -> UserProfile | None:
        self.cursor.execute("SELECT * FROM users WHERE last_login = 1 LIMIT 1")
        record = self.cursor.fetchone()
        if not record:
            return None
        return self.record_to_profile(record)

    def submit_score(self, profile: UserProfile, score: int):
        self.cursor.execute(
            "INSERT INTO leaderboard (username, score, coins, streak) VALUES (?, ?, ?, ?)",
            (profile.username, score, profile.coins, profile.streak),
        )
        self.cursor.execute(
            "UPDATE users SET games_played = games_played + 1, last_played = CURRENT_TIMESTAMP WHERE username = ?",
            (profile.username,),
        )
        self.connection.commit()

    def get_top_leaderboard(self, limit: int = 10):
        self.cursor.execute(
            "SELECT username, score, coins, streak, created_at FROM leaderboard ORDER BY score DESC, created_at ASC LIMIT ?",
            (limit,),
        )
        return self.cursor.fetchall()

    def get_user_rank(self, username: str, score: int):
        self.cursor.execute(
            """
            SELECT COUNT(*) + 1 AS rank FROM (
                SELECT username, MAX(score) AS best_score
                FROM leaderboard
                GROUP BY username
                HAVING best_score > ?
            )
            """,
            (score,),
        )
        result = self.cursor.fetchone()
        return result["rank"] if result else 1

    def get_user_history_count(self, username: str) -> int:
        self.cursor.execute(
            "SELECT COUNT(1) AS count FROM leaderboard WHERE username = ?",
            (username,),
        )
        result = self.cursor.fetchone()
        return int(result["count"] if result else 0)

    def get_user_last_played(self, username: str) -> str | None:
        self.cursor.execute(
            "SELECT MAX(created_at) AS last_played FROM leaderboard WHERE username = ?",
            (username,),
        )
        result = self.cursor.fetchone()
        return result["last_played"] if result else None

    def get_user_latest_score(self, username: str) -> int:
        self.cursor.execute(
            "SELECT score FROM leaderboard WHERE username = ? ORDER BY created_at DESC LIMIT 1",
            (username,),
        )
        result = self.cursor.fetchone()
        return int(result["score"] if result else 0)

    def get_user_history(self, username: str):
        self.cursor.execute(
            "SELECT score, coins, streak, created_at FROM leaderboard WHERE username = ? ORDER BY created_at DESC",
            (username,),
        )
        return self.cursor.fetchall()
