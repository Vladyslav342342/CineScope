import os
from pathlib import Path
from dotenv import load_dotenv
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')
DATABASE = Path(os.getenv('MOVIE_DB', str(BASE_DIR / 'app.db')))
MOVIES_CSV = BASE_DIR / 'data' / 'movies.csv'
