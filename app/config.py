from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE = BASE_DIR / 'app.db'
MOVIES_CSV = BASE_DIR / 'data' / 'movies.csv'
SECRET_KEY = 'diploma-movie-recommender-secret-key'
