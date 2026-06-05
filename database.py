import sqlite3
import os

# Database file location
DB_NAME = "mindtrack.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # USERS TABLE
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            anonymous_id TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'student',
            consent_flag INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # CHECKINS TABLE
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS checkins (
            checkin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            mood_score INTEGER NOT NULL,
            journal_text TEXT,
            sentiment_score REAL,
            sentiment_label TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    ''')

    # SUGGESTIONS TABLE
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS suggestions (
            suggestion_id INTEGER PRIMARY KEY AUTOINCREMENT,
            mood_min INTEGER NOT NULL,
            mood_max INTEGER NOT NULL,
            suggestion_text TEXT NOT NULL,
            suggestion_type TEXT NOT NULL
        )
    ''')

    # COMMUNITY POSTS TABLE
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS community_posts (
            post_id INTEGER PRIMARY KEY AUTOINCREMENT,
            anonymous_id TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_flagged INTEGER DEFAULT 0
        )
    ''')

    # ALERTS TABLE
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
            anonymous_id TEXT NOT NULL,
            triggered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            counselor_notified INTEGER DEFAULT 0,
            resolved INTEGER DEFAULT 0
        )
    ''')

    # RESOURCES TABLE
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resources (
            resource_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            resource_type TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()
    print("✅ All tables created successfully!")

def insert_default_suggestions():
    conn = get_connection()
    cursor = conn.cursor()

    # Check if suggestions already exist
    cursor.execute("SELECT COUNT(*) FROM suggestions")
    count = cursor.fetchone()[0]

    if count == 0:
        suggestions = [
            (1, 3, "You seem to be having a tough time. Please consider reaching out to a counselor.", "crisis"),
            (1, 3, "Remember: it is okay to ask for help. Use the SOS button if you need immediate support.", "crisis"),
            (4, 6, "Try taking a short 5-minute break and do some deep breathing exercises.", "mild"),
            (4, 6, "A short walk outside can help clear your mind. You are doing okay!", "mild"),
            (7, 10, "Great job! Keep up the positive energy. You are doing wonderful!", "positive"),
            (7, 10, "You are in a good place today. Keep taking care of yourself!", "positive"),
        ]
        cursor.executemany('''
            INSERT INTO suggestions (mood_min, mood_max, suggestion_text, suggestion_type)
            VALUES (?, ?, ?, ?)
        ''', suggestions)
        conn.commit()
        print("✅ Default suggestions inserted!")

    conn.close()

# Run when this file is executed directly
if __name__ == "__main__":
    create_tables()
    insert_default_suggestions()
def check_and_create_alerts():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT u.user_id, u.anonymous_id FROM users u
        WHERE u.consent_flag = 1 AND u.role = 'student'
    ''')
    students = cursor.fetchall()

    for student in students:
        cursor.execute('''
            SELECT mood_score FROM checkins
            WHERE user_id = ?
            ORDER BY timestamp DESC LIMIT 3
        ''', (student['user_id'],))
        recent = cursor.fetchall()

        if len(recent) == 3:
            all_critical = all(row['mood_score'] <= 3 for row in recent)
            if all_critical:
                cursor.execute('''
                    SELECT COUNT(*) as count FROM alerts
                    WHERE anonymous_id = ? AND resolved = 0
                ''', (student['anonymous_id'],))
                existing = cursor.fetchone()['count']
                if existing == 0:
                    cursor.execute('''
                        INSERT INTO alerts (anonymous_id)
                        VALUES (?)
                    ''', (student['anonymous_id'],))

    conn.commit()
    conn.close()