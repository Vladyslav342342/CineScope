import csv
import sqlite3
from app.config import DATABASE, MOVIES_CSV

class ClosingConnection(sqlite3.Connection):
    def __exit__(self, *args):
        try: return super().__exit__(*args)
        finally: self.close()

def get_db():
    conn = sqlite3.connect(DATABASE, timeout=30, factory=ClosingConnection)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    conn.execute('PRAGMA busy_timeout=30000')
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('PRAGMA journal_mode=WAL')
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, email TEXT UNIQUE NOT NULL, password TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS movies(id INTEGER PRIMARY KEY, title TEXT NOT NULL, year INTEGER, genre TEXT, description TEXT, rating REAL, poster_url TEXT, trailer_url TEXT, runtime INTEGER, director TEXT);
        CREATE TABLE IF NOT EXISTS film_facts(movie_id INTEGER PRIMARY KEY REFERENCES movies(id) ON DELETE CASCADE, payload TEXT NOT NULL, updated TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS ratings(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, movie_id INTEGER NOT NULL, rating INTEGER NOT NULL, UNIQUE(user_id,movie_id));
        CREATE TABLE IF NOT EXISTS favorites(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, movie_id INTEGER NOT NULL, UNIQUE(user_id,movie_id));
        CREATE TABLE IF NOT EXISTS views(user_id INTEGER NOT NULL,movie_id INTEGER NOT NULL, viewed_at TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(user_id,movie_id));
        CREATE TABLE IF NOT EXISTS designs(user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE, frame TEXT DEFAULT "orbit", portrait BLOB, cover BLOB);
        CREATE TABLE IF NOT EXISTS preferences(user_id INTEGER PRIMARY KEY, lang TEXT, theme TEXT, accent TEXT, shape TEXT, density TEXT);
        CREATE TABLE IF NOT EXISTS ai_discussion(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,movie_id INTEGER NOT NULL REFERENCES movies(id) ON DELETE CASCADE,spoilers INTEGER NOT NULL DEFAULT 0,role TEXT NOT NULL CHECK(role IN ('user','assistant')),body TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE INDEX IF NOT EXISTS ix_ai_discussion ON ai_discussion(user_id,movie_id,spoilers,id);
        CREATE TABLE IF NOT EXISTS community_messages(id INTEGER PRIMARY KEY AUTOINCREMENT,movie_id INTEGER NOT NULL REFERENCES movies(id) ON DELETE CASCADE,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,body TEXT NOT NULL,spoilers INTEGER NOT NULL DEFAULT 0,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE INDEX IF NOT EXISTS ix_community_room ON community_messages(movie_id,id);
        CREATE TABLE IF NOT EXISTS community_reports(message_id INTEGER NOT NULL REFERENCES community_messages(id) ON DELETE CASCADE,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,PRIMARY KEY(message_id,user_id));
        CREATE TABLE IF NOT EXISTS movie_localizations(
            movie_id INTEGER NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
            lang TEXT NOT NULL, title TEXT NOT NULL DEFAULT '', description TEXT NOT NULL DEFAULT '',
            fetched_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(movie_id,lang));
        CREATE INDEX IF NOT EXISTS ix_local_lang ON movie_localizations(lang,movie_id);
        CREATE TABLE IF NOT EXISTS skipped_imports(media_type TEXT,tmdb_id INTEGER, PRIMARY KEY(media_type,tmdb_id));
        """)
        fields = {r['name'] for r in conn.execute('PRAGMA table_info(movies)')}
        additions = {'tmdb_id':'INTEGER', 'media_type':"TEXT NOT NULL DEFAULT 'movie'", 'category':"TEXT NOT NULL DEFAULT 'movie'", 'original_language':'TEXT', 'original_title':'TEXT', 'vote_count':'INTEGER NOT NULL DEFAULT 0', 'popularity':'REAL NOT NULL DEFAULT 0', 'detailed':'INTEGER NOT NULL DEFAULT 0', 'collection_id':'INTEGER', 'backdrop_url':'TEXT', 'seasons':'INTEGER', 'added_at':'TEXT'}
        for name, spec in additions.items():
            if name not in fields:
                conn.execute(f'ALTER TABLE movies ADD COLUMN {name} {spec}')
        # Older databases have no reliable original insertion timestamps. Keep them NULL.
        # New rows get UTC timestamps; metadata refreshes do not change insertion order.
        conn.execute("""CREATE TRIGGER IF NOT EXISTS movies_added_at AFTER INSERT ON movies
            WHEN NEW.added_at IS NULL BEGIN
            UPDATE movies SET added_at=strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE id=NEW.id;
            END""")
        conn.execute('CREATE INDEX IF NOT EXISTS ix_added ON movies(added_at DESC,id DESC)')
        conn.execute('CREATE INDEX IF NOT EXISTS ix_category_added ON movies(category,added_at DESC,id DESC)')
        if conn.execute('SELECT COUNT(*) FROM movies').fetchone()[0] == 0:
            with MOVIES_CSV.open(newline='',encoding='utf-8-sig') as f:
                for r in csv.DictReader(f):
                    conn.execute('INSERT INTO movies(id,title,year,genre,description,rating,poster_url,trailer_url,runtime,director) VALUES (?,?,?,?,?,?,?,?,?,?)',tuple(r[k] for k in ('id','title','year','genre','description','rating','poster_url','trailer_url','runtime','director')))
        conn.execute("UPDATE movies SET category='animation' WHERE tmdb_id IS NULL AND ('|'||genre||'|') LIKE '%|Animation|%' AND category='movie'")
        conn.executescript("""
        CREATE UNIQUE INDEX IF NOT EXISTS uq_tmdb ON movies(media_type,tmdb_id);
        CREATE INDEX IF NOT EXISTS ix_catalog ON movies(category,year,rating DESC);
        CREATE INDEX IF NOT EXISTS ix_rating ON movies(rating DESC,id);
        CREATE INDEX IF NOT EXISTS ix_popularity ON movies(popularity DESC,id);
        CREATE INDEX IF NOT EXISTS ix_title ON movies(title COLLATE NOCASE);
        CREATE INDEX IF NOT EXISTS ix_collection ON movies(collection_id);
        CREATE INDEX IF NOT EXISTS ix_poster ON movies(poster_url);
        CREATE INDEX IF NOT EXISTS ix_year ON movies(year);
        CREATE TABLE IF NOT EXISTS genres(name TEXT PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS movie_genres(movie_id INTEGER NOT NULL,genre TEXT NOT NULL,PRIMARY KEY(movie_id,genre));
        CREATE INDEX IF NOT EXISTS ix_genres ON movie_genres(genre,movie_id);
        CREATE TABLE IF NOT EXISTS catalog_meta(key TEXT PRIMARY KEY,value TEXT);
        """)
        if not conn.execute("SELECT 1 FROM catalog_meta WHERE key='genre_index_v1'").fetchone():
            for r in conn.execute('SELECT id,genre FROM movies').fetchall():
                update_genres(conn,r['id'],r['genre'])
            conn.execute("INSERT INTO catalog_meta VALUES('genre_index_v1','1')")
        # FTS5 index avoids scanning every overview when searching large catalogues.
        try:
            conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS movie_search USING fts5(title,original_title,genre,description,director,content='movies',content_rowid='id')")
            conn.executescript("""
            CREATE TRIGGER IF NOT EXISTS movies_search_insert AFTER INSERT ON movies BEGIN
                INSERT INTO movie_search(rowid,title,original_title,genre,description,director) VALUES (new.id,new.title,new.original_title,new.genre,new.description,new.director);
            END;
            CREATE TRIGGER IF NOT EXISTS movies_search_delete AFTER DELETE ON movies BEGIN
                INSERT INTO movie_search(movie_search,rowid,title,original_title,genre,description,director) VALUES ('delete',old.id,old.title,old.original_title,old.genre,old.description,old.director);
            END;
            CREATE TRIGGER IF NOT EXISTS movies_search_update AFTER UPDATE OF title,original_title,genre,description,director ON movies BEGIN
                INSERT INTO movie_search(movie_search,rowid,title,original_title,genre,description,director) VALUES ('delete',old.id,old.title,old.original_title,old.genre,old.description,old.director);
                INSERT INTO movie_search(rowid,title,original_title,genre,description,director) VALUES (new.id,new.title,new.original_title,new.genre,new.description,new.director);
            END;
            """)
            if not conn.execute("SELECT 1 FROM catalog_meta WHERE key='fts_v1'").fetchone():
                conn.execute("INSERT INTO movie_search(movie_search) VALUES ('rebuild')")
                conn.execute("INSERT INTO catalog_meta VALUES('fts_v1','1')")
        except sqlite3.OperationalError as exc:
            if 'no such module' not in str(exc).lower(): raise

def fts_available(conn):
    return bool(conn.execute("SELECT 1 FROM sqlite_master WHERE name='movie_search'").fetchone())


def update_genres(conn, movie_id, genres):
    conn.execute('DELETE FROM movie_genres WHERE movie_id=?',(movie_id,))
    items = sorted({x.strip() for x in (genres or '').split('|') if x.strip()})
    conn.executemany('INSERT OR IGNORE INTO genres VALUES (?)',[(g,) for g in items])
    conn.executemany('INSERT INTO movie_genres VALUES (?,?)',[(movie_id,g) for g in items])

def query_db(query,args=(),one=False):
    with get_db() as conn:
        return conn.execute(query,args).fetchone() if one else conn.execute(query,args).fetchall()
