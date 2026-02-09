import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Any, Optional

DB_NAME = "content_generator.db"

class StorageManager:
    def __init__(self, db_name: str = DB_NAME):
        self.db_name = db_name
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    username TEXT PRIMARY KEY,
                    password_hash TEXT,
                    preferences TEXT
                )
            """)
            
            # Migration: Check if password_hash column exists, if not add it
            cursor.execute("PRAGMA table_info(users)")
            columns = [info[1] for info in cursor.fetchall()]
            if 'password_hash' not in columns:
                cursor.execute("ALTER TABLE users ADD COLUMN password_hash TEXT")
            
            # History table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    content_type TEXT,
                    topic TEXT,
                    tone TEXT,
                    target_audience TEXT,
                    length TEXT,
                    keywords TEXT,
                    generated_content TEXT
                )
            """)

            # Templates table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS templates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE,
                    content_type TEXT,
                    template_text TEXT,
                    created_at TEXT
                )
            """)
            conn.commit()

    def create_user(self, username, password):
        # In a real app, hash the password! For this demo, we'll store specific mock users or simple text
        # If the user already exists, we update the password (simple reset)
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO users (username, password_hash, preferences)
                VALUES (?, ?, COALESCE((SELECT preferences FROM users WHERE username=?), '{}'))
            """, (username, password, username))
            conn.commit()
            
    def verify_user(self, username, password):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
            row = cursor.fetchone()
            if row:
                stored_password = row[0]
                # Default "demo" checking or actual match
                if stored_password == password:
                    return True
        return False

    def save_preferences(self, username: str, preferences: Dict[str, Any]):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # Preserve password if it exists
            cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
            row = cursor.fetchone()
            pwd = row[0] if row else None
            
            cursor.execute("""
                INSERT OR REPLACE INTO users (username, password_hash, preferences)
                VALUES (?, ?, ?)
            """, (username, pwd, json.dumps(preferences)))
            conn.commit()

    def get_preferences(self, username: str) -> Dict[str, Any]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT preferences FROM users WHERE username = ?", (username,))
            row = cursor.fetchone()
            if row and row[0]:
                return json.loads(row[0])
            return {}

    def save_content_to_history(self, content_type: str, topic: str, tone: str, 
                                target_audience: str, length: str, keywords: str, 
                                generated_content: str):
        timestamp = datetime.now().isoformat()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO history (timestamp, content_type, topic, tone, target_audience, length, keywords, generated_content)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (timestamp, content_type, topic, tone, target_audience, length, keywords, generated_content))
            conn.commit()

    def get_history(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        query = "SELECT * FROM history"
        params = []
        
        if filters:
            conditions = []
            if filters.get("content_type"):
                conditions.append("content_type = ?")
                params.append(filters["content_type"])
            # Add more filters as needed
            
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY id DESC"
        
        with self.get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            return [dict(row) for row in rows]

    def clear_history(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM history")
            conn.commit()

    # ---------------- Template Management ----------------
    def save_template(self, name: str, content_type: str, template_text: str):
        timestamp = datetime.now().isoformat()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO templates (name, content_type, template_text, created_at)
                VALUES (?, ?, ?, ?)
            """, (name, content_type, template_text, timestamp))
            conn.commit()

    def get_custom_templates(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM templates ORDER BY created_at DESC")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_template_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM templates WHERE name = ?", (name,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def delete_template(self, name: str):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM templates WHERE name = ?", (name,))
            conn.commit()

