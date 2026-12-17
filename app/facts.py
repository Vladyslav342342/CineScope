"""Small per-title cache shared by the importer and the detail page."""
from datetime import date
import json
import re
from flask import Blueprint,abort,render_template
from app import tmdb
from app.models.database import get_db
from app.localization import resolve_tmdb_id

bp=Blueprint('facts',__name__)
JOBS={'Director':'directed','Screenplay':'written','Writer':'written',
      'Teleplay':'written','Producer':'produced','Executive Producer':'executive'}

def extract(data,kind):
    tv=kind=='tv'
    credits=data.get('aggregate_credits') or data.get('credits') or {}
    result={'people':{},'cast':[]}
    def add(role,name):
        if name:
            names=result['people'].setdefault(role,[])
            if name not in names: names.append(name)
    for person in data.get('created_by') or []:
        add('creators',person.get('name'))
    for person in credits.get('crew') or []:
        for task in person.get('jobs') or [person]:
            role=JOBS.get(task.get('job'))
            if role: add(role,person.get('name'))
    for actor in credits.get('cast') or []:
        if not actor.get('name'): continue
        path=actor.get('profile_path') or ''
        roles=[r.get('character') for r in actor.get('roles') or [actor]]
        result['cast'].append(dict(name=actor['name'],role=', '.join(dict.fromkeys(filter(None,roles))),
            photo='https://image.tmdb.org/t/p/w185'+path if re.fullmatch(r'/[\w.-]+',path) else ''))
    raw=data.get('first_air_date' if tv else 'release_date') or ''
    try: result['premiere']=date.fromisoformat(raw).strftime('%d.%m.%Y')
    except (ValueError,TypeError): pass
    if not tv:
        for field in ('budget','revenue'):
            amount=data.get(field)
            if type(amount) is int and amount>0:
                result[field]=format(amount,',').replace(',',' ')+' USD'
    return result

def save_facts(db,mid,data,kind):
    facts=extract(data,kind)
    db.execute("""INSERT INTO film_facts(movie_id,payload) VALUES (?,?)
        ON CONFLICT(movie_id) DO UPDATE SET payload=excluded.payload,updated=CURRENT_TIMESTAMP""",
        (mid,json.dumps(facts,ensure_ascii=False)))
    return facts

def cached(db,mid):
    row=db.execute("SELECT payload,updated>=datetime('now','-30 days') FROM film_facts WHERE movie_id=?",(mid,)).fetchone()
    return (json.loads(row[0]),bool(row[1])) if row else ({},False)

@bp.get('/movie/<int:mid>/facts')
def load(mid):
    with get_db() as db:
        movie=db.execute('SELECT * FROM movies WHERE id=?',(mid,)).fetchone()
        if not movie: abort(404)
        facts,fresh=cached(db,mid)
    if not fresh and tmdb.configured():
        try:
            remote=resolve_tmdb_id(movie)
            kind=movie['media_type']
            if remote:
                data=tmdb.get(f'/{kind}/{remote}',append_to_response='aggregate_credits' if kind=='tv' else 'credits',_timeout=9,_attempts=1)
                if data.get('id')==remote and not data.get('adult'):
                    with get_db() as db:
                        facts=save_facts(db,mid,data,kind)
        except (tmdb.TMDBError,ValueError,TypeError):
            pass
    return render_template('_facts.html',facts=facts,movie=movie),200,{'Cache-Control':'private, no-store'}
