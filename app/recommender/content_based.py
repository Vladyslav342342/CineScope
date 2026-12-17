"""Bounded TF-IDF and cosine similarity. No all-by-all matrix."""
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.models.database import get_db,fts_available

def document(row):
    return ((row['genre'] or '').replace('|',' ')+' ')*4+(row['title'] or '')+' '+(row['description'] or '')+' '+(row['director'] or '')
from functools import lru_cache

# Cache only public metadata; never cache user profiles or ratings.
@lru_cache(maxsize=1)
def _features(records):
    parts = []
    for column, weight in enumerate((.32, .35, .23, .10)):
        texts = [row[column] or '' for row in records]
        if column == 2:
            texts = [s.lower().replace(' ', '_').replace('|', ' ') for s in texts]
        if column == 3:
            texts = ['' if s.lower() in ('unknown','n/a','none') else s for s in texts]
        vectorizer = TfidfVectorizer(
            stop_words='english' if column == 1 else None,
            ngram_range=(1, 2) if column < 2 else (1, 1),
            max_features=60000, dtype=np.float32)
        try:
            parts.append((weight, vectorizer.fit_transform(texts)))
        except ValueError as exc:
            if 'empty vocabulary' not in str(exc):
                raise
    return parts

def recommendations(uid, limit=24):
    with get_db() as conn:
        excluded = {r[0] for r in conn.execute(
            'SELECT movie_id FROM ratings WHERE user_id=? UNION SELECT movie_id FROM favorites WHERE user_id=?',
            (uid, uid))}
        seeds = [r[0] for r in conn.execute("""
            SELECT id FROM movies WHERE id IN (
              SELECT movie_id FROM ratings WHERE user_id=? AND rating>=4
              UNION SELECT movie_id FROM favorites WHERE user_id=?)
            ORDER BY id LIMIT 100""", (uid, uid))]
        if not seeds:
            popular = conn.execute("""SELECT * FROM movies
                WHERE NOT EXISTS (SELECT 1 FROM ratings WHERE user_id=? AND movie_id=movies.id)
                AND NOT EXISTS (SELECT 1 FROM favorites WHERE user_id=? AND movie_id=movies.id)
                ORDER BY popularity DESC,rating DESC,id LIMIT ?""",(uid,uid,limit)).fetchall()
            return popular, 0
        # Include every seed even when the catalogue exceeds the memory budget.
        marks = ','.join('?' for _ in seeds)
        rows = conn.execute(f"""SELECT id,title,description,genre,director FROM movies
            ORDER BY id IN ({marks}) DESC, popularity DESC, rating DESC, id LIMIT 20000""",seeds).fetchall()
        # Stable feature ordering makes the cache reusable across accounts.
        ordered = sorted(rows,key=lambda r:r[0])
        index = {r[0]:i for i,r in enumerate(ordered)}
        source = [index[i] for i in seeds]
        features = _features(tuple(tuple(r)[1:] for r in ordered))
        score = np.zeros(len(rows))
        for weight, matrix in features:
            # TF-IDF rows are L2-normalized. Dot products give cosine similarities.
            profile = np.asarray(matrix[source].mean(axis=0)).ravel()
            score += weight * (matrix @ profile)
        candidates = [r[0] for r in rows if r[0] not in excluded]
        candidates.sort(key=lambda i:-score[index[i]])
        picks = candidates[:limit]
        if len(picks)<limit and len(rows)==20000:
            for r in conn.execute('SELECT id FROM movies ORDER BY popularity DESC,rating DESC,id'):
                if r[0] not in excluded and r[0] not in index:
                    picks.append(r[0])
                    if len(picks)==limit:
                        break
        result=[]
        for mid in picks:
            item = dict(conn.execute('SELECT * FROM movies WHERE id=?',(mid,)).fetchone())
            if mid in index and score[index[mid]]>0:
                matches = np.zeros(len(source))
                for weight, matrix in features:
                    matches += weight * (matrix[source] @ matrix[index[mid]].T).toarray().ravel()
                best = ordered[source[int(matches.argmax())]]
                item['match_title'] = best[1]
                item['match_id'] = best[0]
            result.append(item)
        return result,len(seeds)

def recommend_for_user(uid,limit=24):
    return recommendations(uid,limit)[0]

def search_by_description(message,limit=20):
    words=[w for w in re.findall(r'[^\W_]+',message.lower()) if len(w)>2][:12]
    with get_db() as conn:
        if words and fts_available(conn):
            query=' OR '.join('"'+w+'"*' for w in words)
            candidates=conn.execute('SELECT movies.* FROM movie_search JOIN movies ON movies.id=movie_search.rowid WHERE movie_search MATCH ? ORDER BY bm25(movie_search,5,4,3,1,1) LIMIT 2000',(query,)).fetchall()
        elif words:
            clause=' OR '.join('(title LIKE ? OR description LIKE ? OR genre LIKE ?)' for _ in words)
            params=[f'%{w}%' for w in words for _ in range(3)]
            candidates=conn.execute('SELECT * FROM movies WHERE '+clause+' ORDER BY popularity DESC,rating DESC LIMIT 2000',params).fetchall()
        else: candidates=[]
        if not candidates: return []
    try:
        matrix=TfidfVectorizer(stop_words='english',max_features=25000,ngram_range=(1,2)).fit_transform([message]+[document(m) for m in candidates])
        scores=cosine_similarity(matrix[0],matrix[1:]).ravel()
        return [candidates[i] for i in np.argsort(-scores,kind='stable')[:limit] if scores[i]>0]
    except ValueError: return []
