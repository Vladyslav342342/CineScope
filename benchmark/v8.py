"""Bounded TF-IDF and cosine similarity. No all-by-all matrix."""
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.models.database import get_db,fts_available

def document(row):
    return ((row['genre'] or '').replace('|',' ')+' ')*4+(row['title'] or '')+' '+(row['description'] or '')+' '+(row['director'] or '')
def recommend_for_user(uid,limit=24):
    with get_db() as conn:
        liked=conn.execute('''SELECT DISTINCT movies.* FROM movies WHERE id IN (SELECT movie_id FROM ratings WHERE user_id=? AND rating>=4 UNION SELECT movie_id FROM favorites WHERE user_id=?) LIMIT 100''',(uid,uid)).fetchall()
        excluded={r[0] for r in conn.execute('SELECT movie_id FROM ratings WHERE user_id=? UNION SELECT movie_id FROM favorites WHERE user_id=?',(uid,uid))}
        if not liked:
            return [r for r in conn.execute('SELECT * FROM movies ORDER BY popularity DESC,rating DESC LIMIT 200') if r['id'] not in excluded][:limit]
        genres=list({g for m in liked for g in (m['genre'] or '').split('|') if g})
        if genres:
            q=','.join('?'*len(genres))
            candidates=conn.execute(f'''SELECT movies.* FROM movies JOIN movie_genres ON movies.id=movie_genres.movie_id WHERE movie_genres.genre IN ({q}) GROUP BY movies.id ORDER BY COUNT(*) DESC,popularity DESC,rating DESC LIMIT 3000''',genres).fetchall()
        else: candidates=conn.execute('SELECT * FROM movies ORDER BY popularity DESC,rating DESC LIMIT 3000').fetchall()
    candidates=[r for r in candidates if r['id'] not in excluded]
    if not candidates: return []
    docs=[document(m) for m in liked+candidates]
    try:
        matrix=TfidfVectorizer(stop_words='english',max_features=25000,ngram_range=(1,2),sublinear_tf=True).fit_transform(docs)
        scores=np.asarray(cosine_similarity(matrix[len(liked):],matrix[:len(liked)]).mean(axis=1)).ravel()
        return [candidates[i] for i in np.argsort(-scores,kind='stable')[:limit]]
    except ValueError: return candidates[:limit]

