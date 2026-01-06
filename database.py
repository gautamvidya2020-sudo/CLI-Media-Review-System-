import sqlite3

DB_NAME = "media_review.db"


def get_connection():
    """Get a database connection with thread-safe settings."""
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def create_tables():
    """Create all necessary database tables."""
    conn = get_connection()
    cur = conn.cursor()

    # Create users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    """)

    # Create media table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS media (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            type TEXT NOT NULL
        )
    """)

    # Create reviews table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            media_id INTEGER NOT NULL,
            rating INTEGER NOT NULL CHECK(rating >= 1 AND rating <= 5),
            comment TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(media_id) REFERENCES media(id)
        )
    """)

    # Create favorites table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            media_id INTEGER NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, media_id),
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(media_id) REFERENCES media(id)
        )
    """)

    conn.commit()
    conn.close()


def init_db():
    """Initialize database and create tables."""
    create_tables()


def insert_sample_media():
    """Insert sample media data if database is empty."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM media")
    count = cursor.fetchone()[0]

    if count == 0:
        media_data = [
            # Movies
            ("3 Idiots", "movie"),
            ("Dangal", "movie"),
            ("Sholay", "movie"),
            ("Lagaan", "movie"),
            ("PK", "movie"),
            # Web Shows
            ("Mirzapur", "webshow"),
            ("Sacred Games", "webshow"),
            ("Panchayat", "webshow"),
            ("The Family Man", "webshow"),
            # Songs
            ("Kal Ho Naa Ho", "song"),
            ("Tum Hi Ho", "song"),
            ("Chaiyya Chaiyya", "song"),
            ("Kesariya", "song")
        ]

        cursor.executemany(
            "INSERT INTO media (title, type) VALUES (?, ?)",
            media_data
        )
        conn.commit()

    conn.close()
