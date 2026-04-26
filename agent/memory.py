"""
memory.py — Persistent Memory System using SQLite
"""
import sqlite3, json, os
from datetime import datetime
from typing import List, Dict, Any

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "memory.db")

class MemoryManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = os.path.abspath(db_path)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._connect() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS profile (
                    id INTEGER PRIMARY KEY, data TEXT NOT NULL, updated_at TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, role TEXT NOT NULL,
                    content TEXT NOT NULL, created_at TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS job_analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, job_title TEXT,
                    match_score INTEGER, matched_skills TEXT, missing_skills TEXT,
                    explanation TEXT, suggestions TEXT, full_result TEXT, analyzed_at TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS stats (key TEXT PRIMARY KEY, value INTEGER DEFAULT 0);
            """)
            conn.execute("INSERT OR IGNORE INTO stats VALUES ('analyses', 0)")
            conn.execute("INSERT OR IGNORE INTO stats VALUES ('chats', 0)")
            conn.commit()

    def save_profile(self, data: Dict):
        with self._connect() as conn:
            existing = conn.execute("SELECT id FROM profile LIMIT 1").fetchone()
            ts = datetime.now().isoformat()
            if existing:
                conn.execute("UPDATE profile SET data=?, updated_at=? WHERE id=?",
                             (json.dumps(data), ts, existing["id"]))
            else:
                conn.execute("INSERT INTO profile (data, updated_at) VALUES (?, ?)",
                             (json.dumps(data), ts))
            conn.commit()

    def get_profile(self) -> Dict:
        with self._connect() as conn:
            row = conn.execute("SELECT data FROM profile LIMIT 1").fetchone()
            return json.loads(row["data"]) if row else {}

    def save_chat_history(self, messages: List[Dict]):
        with self._connect() as conn:
            conn.execute("DELETE FROM chat_history")
            ts = datetime.now().isoformat()
            for msg in messages:
                conn.execute("INSERT INTO chat_history (role, content, created_at) VALUES (?, ?, ?)",
                             (msg["role"], msg["content"], ts))
            conn.commit()

    def get_chat_history(self) -> List[Dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT role, content FROM chat_history ORDER BY id ASC").fetchall()
            return [{"role": r["role"], "content": r["content"]} for r in rows]

    def save_analysis(self, result: Dict):
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO job_analyses
                   (job_title, match_score, matched_skills, missing_skills,
                    explanation, suggestions, full_result, analyzed_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (result.get("job_title","Unknown"), result.get("match_score",0),
                 json.dumps(result.get("matched_skills",[])), json.dumps(result.get("missing_skills",[])),
                 result.get("explanation",""), json.dumps(result.get("suggestions",[])),
                 json.dumps(result), datetime.now().isoformat()))
            conn.commit()

    def get_recent_analyses(self, limit=5) -> List[Dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM job_analyses ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
            return [dict(r) for r in rows]

    def get_all_analyses(self) -> List[Dict]:
        return self.get_recent_analyses(limit=100)

    def increment_stat(self, key: str):
        with self._connect() as conn:
            conn.execute("UPDATE stats SET value = value + 1 WHERE key = ?", (key,))
            conn.commit()

    def get_stats(self) -> Dict:
        with self._connect() as conn:
            rows = conn.execute("SELECT key, value FROM stats").fetchall()
            return {r["key"]: r["value"] for r in rows}

    def delete_analyses(self):
        with self._connect() as conn:
            conn.execute("DELETE FROM job_analyses")
            conn.execute("UPDATE stats SET value=0 WHERE key='analyses'")
            conn.commit()

    def delete_profile(self):
        with self._connect() as conn:
            conn.execute("DELETE FROM profile")
            conn.commit()