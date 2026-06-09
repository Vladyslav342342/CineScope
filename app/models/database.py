import csv
import sqlite3
from werkzeug.security import generate_password_hash
from app.config import DATABASE, MOVIES_CSV


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS movies (
        id INTEGER PRIMARY KEY,
        title TEXT NOT NULL,
        year INTEGER,
        genre TEXT,
        description TEXT,
        rating REAL,
        poster_url TEXT,
        trailer_url TEXT,
        runtime INTEGER,
        director TEXT
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS ratings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        movie_id INTEGER NOT NULL,
        rating INTEGER NOT NULL,
        UNIQUE(user_id, movie_id)
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS favorites (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        movie_id INTEGER NOT NULL,
        UNIQUE(user_id, movie_id)
    )''')

    count = cur.execute('SELECT COUNT(*) FROM movies').fetchone()[0]
    if count == 0:
        with open(MOVIES_CSV, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                cur.execute('''INSERT INTO movies
                    (id, title, year, genre, description, rating, poster_url, trailer_url, runtime, director)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                    (row['id'], row['title'], row['year'], row['genre'], row['description'], row['rating'], row['poster_url'], row['trailer_url'], row['runtime'], row['director']))

    # demo user for quick presentation
    cur.execute('SELECT id FROM users WHERE username=?', ('demo',))
    if not cur.fetchone():
        cur.execute('INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                    ('demo', 'demo@example.com', generate_password_hash('demo123')))
    conn.commit()
    conn.close()


def query_db(query, args=(), one=False):
    conn = get_db()
    rows = conn.execute(query, args).fetchall()
    conn.close()
    return (rows[0] if rows else None) if one else rows
