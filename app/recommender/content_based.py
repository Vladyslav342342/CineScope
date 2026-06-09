from app.models.database import get_db
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd


def recommend_for_user(user_id, limit=12):
    conn = get_db()
    movies = conn.execute('SELECT * FROM movies').fetchall()
    ratings = conn.execute('SELECT movie_id, rating FROM ratings WHERE user_id=? AND rating >= 4', (user_id,)).fetchall()
    conn.close()
    if not movies:
        return []
    df = pd.DataFrame([dict(m) for m in movies])
    df['features'] = (df['genre'].fillna('') + ' ' + df['description'].fillna('') + ' ' + df['director'].fillna('')).str.replace('|', ' ', regex=False)
    tfidf = TfidfVectorizer(stop_words='english')
    matrix = tfidf.fit_transform(df['features'])

    liked_ids = [r['movie_id'] for r in ratings]
    if not liked_ids:
        return [dict(x) for x in df.sort_values('rating', ascending=False).head(limit).to_dict('records')]

    liked_indices = df.index[df['id'].isin(liked_ids)].tolist()
    scores = cosine_similarity(matrix[liked_indices], matrix).mean(axis=0)
    df['score'] = scores
    result = df[~df['id'].isin(liked_ids)].sort_values(['score', 'rating'], ascending=False).head(limit)
    return result.to_dict('records')
