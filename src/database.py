import sqlite3
import datetime
from pathlib import Path

DB_NAME = "indexing_bot.db"

def get_db_connection():
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return None

def init_db():
    conn = get_db_connection()
    if conn:
        try:
            # Submissions table
            conn.execute('''
                CREATE TABLE IF NOT EXISTS submissions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT UNIQUE NOT NULL,
                    status TEXT DEFAULT 'PENDING', -- PENDING, INDEXED, CRAWLED_NOT_INDEXED, SUBMITTED
                    last_checked TIMESTAMP,
                    service_account TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Key Usage table
            conn.execute('''
                CREATE TABLE IF NOT EXISTS key_usage (
                    key_file TEXT,
                    usage_count INTEGER DEFAULT 0,
                    date DATE,
                    PRIMARY KEY (key_file, date)
                )
            ''')
            
            conn.commit()
            print("Database initialized successfully.")
        except sqlite3.Error as e:
            print(f"Error initializing database: {e}")
        finally:
            conn.close()

def add_url(url):
    conn = get_db_connection()
    if conn:
        try:
            conn.execute('INSERT OR IGNORE INTO submissions (url) VALUES (?)', (url,))
            conn.commit()
        finally:
            conn.close()

def get_pending_urls(limit=50):
    conn = get_db_connection()
    urls = []
    if conn:
        try:
            cur = conn.execute("SELECT url FROM submissions WHERE status = 'PENDING' LIMIT ?", (limit,))
            urls = [row['url'] for row in cur.fetchall()]
        finally:
            conn.close()
    return urls

def update_url_status(url, status, service_account=None):
    conn = get_db_connection()
    if conn:
        try:
            params = [status, datetime.datetime.now()]
            query = "UPDATE submissions SET status = ?, last_checked = ?"
            
            if service_account:
                query += ", service_account = ?"
                params.append(service_account)
            
            query += " WHERE url = ?"
            params.append(url)
            
            conn.execute(query, params)
            conn.commit()
        finally:
            conn.close()

def log_key_usage(key_file):
    conn = get_db_connection()
    if conn:
        today = datetime.date.today()
        try:
            conn.execute('''
                INSERT INTO key_usage (key_file, usage_count, date) 
                VALUES (?, 1, ?)
                ON CONFLICT(key_file, date) 
                DO UPDATE SET usage_count = usage_count + 1
            ''', (key_file, today))
            conn.commit()
        finally:
            conn.close()

def get_key_usage(key_file):
    conn = get_db_connection()
    usage = 0
    if conn:
        today = datetime.date.today()
        try:
            cur = conn.execute('SELECT usage_count FROM key_usage WHERE key_file = ? AND date = ?', (key_file, today))
            row = cur.fetchone()
            if row:
                usage = row['usage_count']
        finally:
            conn.close()
    return usage

if __name__ == "__main__":
    init_db()
