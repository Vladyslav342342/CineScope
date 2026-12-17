"""TMDB client. API keys are never included in the repository or error text."""
import json, os, time
from urllib.request import Request, urlopen
from urllib.parse import urlencode, quote_plus
from urllib.error import HTTPError, URLError
from app.models.database import update_genres
BASE = 'https://api.themoviedb.org/3'
IMG = 'https://image.tmdb.org/t/p/'
GENRES = {28:'Action',12:'Adventure',16:'Animation',35:'Comedy',80:'Crime',99:'Documentary',18:'Drama',10751:'Family',14:'Fantasy',36:'History',27:'Horror',10402:'Music',9648:'Mystery',10749:'Romance',878:'Science Fiction',10770:'TV Movie',53:'Thriller',10752:'War',37:'Western',10759:'Action & Adventure',10762:'Kids',10763:'News',10764:'Reality',10765:'Sci-Fi & Fantasy',10766:'Soap',10767:'Talk',10768:'War & Politics'}
class TMDBError(Exception):
    def __init__(self,status): self.status=status; super().__init__(f'TMDB request failed ({status})')
def configured(): return bool(os.getenv('TMDB_API_KEY') or os.getenv('TMDB_READ_TOKEN'))
def get(path, *, _timeout=30, _attempts=6, **params):
    key=os.getenv('TMDB_API_KEY')
    token=os.getenv('TMDB_READ_TOKEN')
    if not (key or token): raise TMDBError('missing credentials')
    params.setdefault('language','en-US')
    headers={'Accept':'application/json','User-Agent':'MovieRecommenderDiploma/2.0'}
    if token: headers['Authorization']='Bearer '+token
    else: params['api_key']=key
    url=BASE+path+'?'+urlencode(params)
    for i in range(_attempts):
        try:
            with urlopen(Request(url,headers=headers),timeout=_timeout) as resp: return json.load(resp)
        except HTTPError as exc:
            code=exc.code
            if code not in (429,500,502,503,504): raise TMDBError(code) from None
            try: delay=float(exc.headers.get('Retry-After','0'))
            except ValueError: delay=0
        except (URLError,TimeoutError): code='network'; delay=0
        if i==_attempts-1: raise TMDBError(code) from None
        time.sleep(max(delay,min(2**i,30)))
def details(kind,tmdb_id):
    return get(f'/{kind}/{tmdb_id}',append_to_response='videos,aggregate_credits' if kind=='tv' else 'videos,credits')
def extract(d,kind,detailed=False):
    title=d.get('title') or d.get('name') or d.get('original_title') or d.get('original_name') or 'Untitled'
    genre_ids=d.get('genre_ids') or [g['id'] for g in d.get('genres',[])]
    genre='|'.join(g['name'] for g in d.get('genres',[]) if g.get('name')) or '|'.join(GENRES.get(i,'') for i in genre_ids if i in GENRES)
    lang=d.get('original_language') or ''
    category=('anime' if lang=='ja' else 'animation') if 16 in genre_ids else kind
    date=d.get('release_date') or d.get('first_air_date') or ''
    videos=[v for v in d.get('videos',{}).get('results',[]) if v.get('site')=='YouTube' and v.get('key') and v.get('type') in ('Trailer','Teaser')]
    videos.sort(key=lambda v:(v.get('type')=='Trailer',v.get('official',False)),reverse=True)
    trailer='https://www.youtube.com/watch?v='+videos[0]['key'] if videos else ''
    director=next((x.get('name','') for x in d.get('credits',{}).get('crew',[]) if x.get('job')=='Director'),'') or ', '.join(x['name'] for x in d.get('created_by',[]) if x.get('name'))
    runs=d.get('episode_run_time') or []
    return dict(tmdb_id=d['id'],media_type=kind,category=category,title=title,year=int(date[:4]) if date[:4].isdigit() else None,genre=genre,description=d.get('overview') or '',rating=d.get('vote_average') or 0,poster_url=IMG+'w500'+d['poster_path'] if d.get('poster_path') else '',backdrop_url=IMG+'w1280'+d['backdrop_path'] if d.get('backdrop_path') else '',trailer_url=trailer,runtime=d.get('runtime') or (runs[0] if runs else None),director=director,original_language=lang,original_title=d.get('original_title') or d.get('original_name') or title,vote_count=d.get('vote_count') or 0,popularity=d.get('popularity') or 0,detailed=int(detailed),collection_id=(d.get('belongs_to_collection') or {}).get('id'),seasons=d.get('number_of_seasons'))
def upsert(conn,data,kind,detailed=False):
    if data.get('adult'): return None
    r=extract(data,kind,detailed)
    existing=conn.execute('SELECT * FROM movies WHERE media_type=? AND tmdb_id=?',(kind,r['tmdb_id'])).fetchone()
    if not existing and kind=='movie':
        # Reuse an old local ID only when there is a unique matching poster or title/year.
        candidates=conn.execute("SELECT * FROM movies WHERE tmdb_id IS NULL AND media_type='movie' AND poster_url=?",(r['poster_url'],)).fetchall() if r['poster_url'] else []
        if not candidates and r['year']:
            candidates=conn.execute("SELECT * FROM movies WHERE tmdb_id IS NULL AND media_type='movie' AND title=? COLLATE NOCASE AND year=?",(r['title'],r['year'])).fetchall()
        if len(candidates)==1: existing=candidates[0]
    if existing:
        if existing['detailed'] and not detailed: return existing['id']
        # A missing TMDB field must not erase a valid legacy field.
        for k in ('description','poster_url','backdrop_url','trailer_url','director','runtime','genre','year','collection_id','seasons'):
            if not r[k] and existing[k]: r[k]=existing[k]
        local_id=existing['id']
        conn.execute('UPDATE movies SET '+','.join(k+'=?' for k in r)+' WHERE id=?',(*r.values(),local_id))
    else:
        cur=conn.execute('INSERT INTO movies('+','.join(r)+') VALUES ('+','.join('?' for _ in r)+')',tuple(r.values()))
        local_id=cur.lastrowid
    if detailed and ('credits' in data or 'aggregate_credits' in data):
        from app.facts import save_facts
        save_facts(conn,local_id,data,kind)
    update_genres(conn,local_id,r['genre'])
    return local_id
