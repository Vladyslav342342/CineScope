from urllib.parse import urlparse,parse_qs
from pathlib import Path
import re
from flask import Blueprint,abort,send_from_directory,url_for
from app.config import BASE_DIR
from app.models.database import get_db
from app.localization import resolve_tmdb_id
from app import tmdb

bp=Blueprint('player',__name__)
ROOT=BASE_DIR/'media'
FILE=re.compile(r'(?:(?:en|de|pl|uk|original)-(?:360|480|540|720|1080|1440|2160)p\.(?:mp4|webm)|(?:en|de|pl|uk)\.vtt)')
def youtube_id(url):
    try:
        u=urlparse(url or '')
        if u.scheme not in ('http','https'): return None
        if u.hostname=='youtu.be': key=u.path.strip('/')
        elif u.hostname in ('youtube.com','www.youtube.com','m.youtube.com','www.youtube-nocookie.com'):
            key=parse_qs(u.query).get('v',[''])[0] if u.path=='/watch' else u.path.split('/')[-1] if u.path.startswith(('/embed/','/shorts/')) else ''
        else: return None
        return key if re.fullmatch('[a-zA-Z0-9_-]{11}',key) else None
    except ValueError: return None

def assets(mid):
    folder=ROOT/str(mid)
    if not folder.is_dir() or folder.is_symlink(): return []
    return [{'name':p.name,'url':url_for('player.stream',mid=mid,name=p.name)}
            for p in sorted(folder.iterdir()) if FILE.fullmatch(p.name) and not p.is_symlink() and p.is_file()]

@bp.get('/media/<int:mid>/<name>')
def stream(mid,name):
    folder=ROOT/str(mid)
    if not FILE.fullmatch(name) or folder.is_symlink() or (folder/name).is_symlink(): abort(404)
    return send_from_directory(folder,name,conditional=True,mimetype='text/vtt' if name.endswith('.vtt') else None)

@bp.get('/movie/<int:mid>/providers')
def providers(mid):
    with get_db() as db:
        m=db.execute('SELECT * FROM movies WHERE id=?',(mid,)).fetchone()
    if not m: abort(404)
    if not tmdb.configured(): return {'groups':{}}
    try:
        remote=resolve_tmdb_id(m)
        if not remote:return {'groups':{}}
        data=tmdb.get(f"/{m['media_type']}/{remote}/watch/providers",_timeout=6,_attempts=1)
        pl=data.get('results',{}).get('PL',{})
        groups={k:[i['provider_name'] for i in pl.get(k,[]) if i.get('provider_name')] for k in ('flatrate','free','ads','rent','buy') if pl.get(k)}
        link=pl.get('link','')
        return {'groups':groups,'link':link if link.startswith('https://www.themoviedb.org/') else ''}
    except (tmdb.TMDBError,ValueError,TypeError):return {'groups':{}}

@bp.get('/movie/<int:mid>/trailer')
def trailer(mid):
    with get_db() as db:
        movie=db.execute('SELECT * FROM movies WHERE id=?',(mid,)).fetchone()
    if not movie: abort(404)
    key=youtube_id(movie['trailer_url'])
    if key: return {'key':key}
    if not tmdb.configured(): return {'key':None}
    try:
        remote=resolve_tmdb_id(movie)
        if not remote: return {'key':None}
        from flask import session
        from app.localization import LOCALES
        lang=session.get('prefs',{}).get('lang','en')
        for locale in dict.fromkeys([LOCALES.get(lang,'en-US'),'en-US',None]):
            data=tmdb.get(f"/{movie['media_type']}/{remote}/videos",language=locale or '',_timeout=5,_attempts=1)
            videos=sorted(data.get('results',[]),key=lambda v:(v.get('type')=='Trailer',bool(v.get('official'))),reverse=True)
            for video in videos:
                if video.get('site')!='YouTube' or video.get('type') not in ('Trailer','Teaser'): continue
                key=video.get('key') or ''
                if re.fullmatch('[a-zA-Z0-9_-]{11}',key):
                    with get_db() as db:
                        db.execute('UPDATE movies SET trailer_url=? WHERE id=?',('https://www.youtube.com/watch?v='+key,mid))
                    return {'key':key}
    except (tmdb.TMDBError,ValueError,TypeError):
        return {'key':None},503
    return {'key':None}
