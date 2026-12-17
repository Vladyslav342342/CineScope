"""Import a quick catalogue or stream the complete regular TMDB ID exports."""
import argparse, datetime, gzip, json, time, sys
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from app.config import BASE_DIR
from app.models.database import init_db,get_db
from app.tmdb import get,details,upsert,configured,TMDBError

def export(kind,date):
    prefix='movie_ids' if kind=='movie' else 'tv_series_ids'
    filename=f'{prefix}_{date:%m_%d_%Y}.json.gz'
    directory=BASE_DIR/'data'/'tmdb_exports'; directory.mkdir(exist_ok=True)
    path=directory/filename
    if not path.exists():
        part=path.with_suffix('.part')
        with urlopen('https://files.tmdb.org/p/exports/'+filename,timeout=90) as response, part.open('wb') as out:
            while chunk:=response.read(1024*1024): out.write(chunk)
        part.replace(path)
    return path

def quick(conn,pages):
    for kind,extra,label in [('movie',{},'Movies'),('tv',{},'TV'),('movie',{'with_genres':16},'Animation movies'),('tv',{'with_genres':16},'Animation TV'),('movie',{'with_genres':16,'with_original_language':'ja'},'Anime movies'),('tv',{'with_genres':16,'with_original_language':'ja'},'Anime TV')]:
        for page in range(1,pages+1):
            d=get('/discover/'+kind,page=page,sort_by='popularity.desc',include_adult='false',**extra)
            for item in d.get('results',[]): upsert(conn,item,kind)
            conn.commit()
            print(f'{label}: page {page}/{pages}',flush=True)
            if page>=d.get('total_pages',0): break
            time.sleep(.15)

def full(conn,kinds,date,limit,refresh):
    for kind in kinds:
        selected=None
        for offset in range(0,4):
            candidate=date-datetime.timedelta(days=offset)
            try: selected=export(kind,candidate); break
            except HTTPError as e:
                if e.code!=404: raise
        if selected is None: raise RuntimeError('No recent TMDB export found.')
        print('Reading',selected.name,flush=True)
        n=0
        with gzip.open(selected,'rt',encoding='utf8') as f:
            for line in f:
                item=json.loads(line); mid=item['id']
                if item.get('adult'): continue
                if not refresh and conn.execute("SELECT 1 FROM movies WHERE media_type=? AND tmdb_id=? AND detailed=1 UNION SELECT 1 FROM skipped_imports WHERE media_type=? AND tmdb_id=?",(kind,mid,kind,mid)).fetchone(): continue
                try:
                    d=details(kind,mid)
                    upsert(conn,d,kind,True)
                    if d.get('adult'): conn.execute('INSERT OR IGNORE INTO skipped_imports VALUES (?,?)',(kind,mid))
                except TMDBError as exc:
                    if exc.status!=404: raise
                    conn.execute('INSERT OR IGNORE INTO skipped_imports VALUES (?,?)',(kind,mid))
                conn.commit(); n+=1
                if n%25==0: print(f'{kind}: {n} processed in this run',flush=True)
                if limit and n>=limit: break
                time.sleep(.12)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--all',action='store_true',help='Complete regular movie and TV ID exports (resumable, long running)')
    p.add_argument('--pages',type=int,default=10,help='Pages per quick category, 1–500')
    p.add_argument('--type',choices=['movie','tv','both'],default='both',help='Full import media type')
    p.add_argument('--date',type=datetime.date.fromisoformat,default=datetime.datetime.now(datetime.timezone.utc).date()-datetime.timedelta(days=1))
    p.add_argument('--limit',type=int,default=0,help='Maximum newly processed IDs per media type in full mode; 0=unlimited')
    p.add_argument('--refresh',action='store_true',help='Re-fetch previously detailed IDs in full mode')
    a=p.parse_args()
    if not configured(): p.error('Set TMDB_API_KEY or TMDB_READ_TOKEN in your local .env')
    if not 1<=a.pages<=500 or a.limit<0: p.error('Invalid pages or limit.')
    init_db()
    conn=get_db()
    try:
        # Fail fast before starting a large import if credentials do not work.
        get('/configuration')
        if a.all: full(conn,['movie','tv'] if a.type=='both' else [a.type],a.date,a.limit,a.refresh)
        else: quick(conn,a.pages)
    except KeyboardInterrupt: print('\nStopped safely. Run the same command to continue.')
    except TMDBError as e: print(f'Import stopped: {e}. Previously committed rows are safe.',file=sys.stderr); return 1
    finally:
        print('Catalogue counts:',dict((r[0],r[1]) for r in conn.execute('SELECT category,COUNT(*) FROM movies GROUP BY category')))
        conn.close()
    return 0
if __name__=='__main__': sys.exit(main())
