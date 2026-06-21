import sqlite3
import os

DB_PATH = "database/proctor_system.db"

def setup_db():
    # Ensure database directory exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    # Remove existing db if we are re-initializing
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create Users table
    cursor.execute('''
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL
    )
    ''')

    # Create Questions table
    cursor.execute('''
    CREATE TABLE questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        text TEXT NOT NULL,
        option_a TEXT NOT NULL,
        option_b TEXT NOT NULL,
        option_c TEXT NOT NULL,
        option_d TEXT NOT NULL,
        answer TEXT NOT NULL
    )
    ''')

    # Create Logs table
    cursor.execute('''
    CREATE TABLE logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT,
        log_type TEXT NOT NULL,
        message TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Create AI Alerts table
    cursor.execute('''
    CREATE TABLE ai_alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT,
        alert_type TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Seed data
    cursor.execute("INSERT INTO users (email, password, role) VALUES ('student@test.com', 'password', 'student')")
    cursor.execute("INSERT INTO users (email, password, role) VALUES ('admin@test.com', 'adminpass', 'admin')")

    questions = [
        ("What does AI stand for?", "Artificial Intelligence", "Automated Interface", "Active Integration", "Anonymous Internet", "A"),
        ("Which language is primarily used for web frontend?", "Python", "Java", "JavaScript", "C++", "C"),
        ("What is the main purpose of an OS?", "Browsing internet", "Managing hardware and software", "Editing videos", "Playing games", "B")
    ]
    
    cursor.executemany("INSERT INTO questions (text, option_a, option_b, option_c, option_d, answer) VALUES (?, ?, ?, ?, ?, ?)", questions)

    conn.commit()
    conn.close()
    print("Database initialized at", DB_PATH)

if __name__ == "__main__":
    setup_db()
