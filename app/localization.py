"""Language-specific metadata cache, leaving English ML features untouched."""
from threading import BoundedSemaphore
from urllib.parse import urlparse
import unicodedata
from app.models.database import get_db
from app import tmdb

LOCALES={'en':'en-US','pl':'pl-PL','de':'de-DE','uk':'uk-UA'}
# Bound concurrent requests when a page opens several posters at once.
_network_slots=BoundedSemaphore(4)

def fallback(movie):
    return {'title':movie['title'],'description':movie['description'] or ''}

def cached(movie,lang):
    with get_db() as conn:
        return conn.execute('''SELECT title,description,
            fetched_at >= datetime('now',CASE WHEN description='' THEN '-1 hour' ELSE '-30 days' END) AS fresh
            FROM movie_localizations WHERE movie_id=? AND lang=?''',(movie['id'],lang)).fetchone()

def combine(movie,row):
    base=fallback(movie)
    if row:
        base['title']=row['title'] or base['title']
        base['description']=row['description'] or base['description']
    return base

def display_metadata(movie,lang):
    """Render immediately with cached translation or original metadata; no HTTP calls."""
    if lang not in LOCALES or lang=='en':
        return {**fallback(movie),'needs_fetch':False}
    row=cached(movie,lang)
    return {**combine(movie,row),'needs_fetch':tmdb.configured() and not (row and row['fresh'])}

def normalize(s):
    return unicodedata.normalize('NFKC',s or '').casefold().strip()

def resolve_tmdb_id(movie):
    if movie['tmdb_id']:
        return movie['tmdb_id']
    # Legacy records lack IDs. Require an unambiguous exact title/year match.
    if not movie['year'] or not movie['title']:
        return None
    kind=movie['media_type']
    year_arg='year' if kind=='movie' else 'first_air_date_year'
    result=tmdb.get('/search/'+kind,query=movie['title'],language='en-US',
                    include_adult='false',_timeout=6,_attempts=1,**{year_arg:movie['year']})
    names={normalize(movie['title']),normalize(movie['original_title'])}-{''}
    candidates=[]
    for item in result.get('results',[]):
        dt=item.get('release_date') or item.get('first_air_date') or ''
        titles={normalize(item.get(k)) for k in ('title','original_title','name','original_name')}-{''}
        if (dt[:4]==str(movie['year']) and names.intersection(titles)
            and item.get('id') and not item.get('adult')):
            candidates.append(item)
    if len(candidates)==1:
        return candidates[0]['id']
    poster=urlparse(movie['poster_url'] or '').path.rsplit('/',1)[-1]
    matches=[m for m in candidates if poster and (m.get('poster_path') or '').rsplit('/',1)[-1]==poster]
    return matches[0]['id'] if len(matches)==1 else None

def localized_metadata(movie,lang):
    """Fetch one selected title on demand. Cache successes and missing translations."""
    if lang not in LOCALES or lang=='en':
        return fallback(movie),True
    row=cached(movie,lang)
    if row and row['fresh']:
        return combine(movie,row),True
    if not tmdb.configured():
        return combine(movie,row),False
    if not _network_slots.acquire(timeout=4):
        return combine(movie,row),False
    try:
        # Another request may have populated the cache while we waited.
        row=cached(movie,lang)
        if row and row['fresh']:
            return combine(movie,row),True
        remote_id=resolve_tmdb_id(movie)
        title=''; description=''
        if remote_id:
            data=tmdb.get(f"/{movie['media_type']}/{remote_id}",language=LOCALES[lang],_timeout=7,_attempts=1)
            title=(data.get('title') or data.get('name') or '').strip()
            description=(data.get('overview') or '').strip()
        with get_db() as conn:
            conn.execute('''INSERT INTO movie_localizations(movie_id,lang,title,description)
                VALUES (?,?,?,?) ON CONFLICT(movie_id,lang) DO UPDATE SET
                title=excluded.title,description=CASE WHEN excluded.description='' THEN movie_localizations.description ELSE excluded.description END,fetched_at=CURRENT_TIMESTAMP''',
                (movie['id'],lang,title,description))
        return combine(movie,{'title':title,'description':description}),True
    except (tmdb.TMDBError,ValueError,TypeError):
        return combine(movie,row),False
    finally:
        _network_slots.release()
