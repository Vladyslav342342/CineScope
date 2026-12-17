"""Offline proxy test. Only movies and movie_genres are copied to a temporary DB."""
import csv
import sqlite3
import sys
import tempfile
from pathlib import Path
from statistics import mean, median
from time import perf_counter
from app.models import database
from benchmark import v8

def evaluate(path, output, rank):
    source = sqlite3.connect(path.resolve().as_uri()+'?mode=ro', uri=True)
    old = database.DATABASE
    with tempfile.TemporaryDirectory() as tmp:
        database.DATABASE = Path(tmp)/'evaluation.db'
        try:
            with database.get_db() as db:
                for table in ('movies','movie_genres'):
                    db.execute(source.execute('SELECT sql FROM sqlite_master WHERE name=?',(table,)).fetchone()[0])
                    records=source.execute('SELECT * FROM '+table)
                    db.executemany('INSERT INTO '+table+' VALUES ('+','.join('?'*len(records.description))+')',records)
                source.close()
                db.executescript('CREATE TABLE ratings(user_id,movie_id,rating); CREATE TABLE favorites(user_id,movie_id); CREATE INDEX ix_genre ON movie_genres(genre,movie_id);')
                groups=dict(db.execute('SELECT id,collection_id FROM movies WHERE collection_id>0 ORDER BY id'))
                cases=[i for i,g in groups.items() if list(groups.values()).count(g)>1]
                if not cases:
                    raise SystemExit('No multi-title collections. Supply the expanded app.db.')
                print('catalogue, queries:',db.execute('SELECT count(*) FROM movies').fetchone()[0],len(cases),flush=True)
                rows=[]
                for i in cases:
                    db.execute('DELETE FROM ratings')
                    db.execute('INSERT INTO ratings VALUES (1,?,5)',(i,))
                    db.commit()
                    start=perf_counter()
                    ids=[r['id'] for r in rank(1,10)]
                    ms=(perf_counter()-start)*1000
                    assert i not in ids and len(ids)==len(set(ids))
                    positions=[k for k,j in enumerate(ids,1) if groups.get(j)==groups[i]]
                    rows.append((i,groups[i],positions[0] if positions else 0,len(positions),round(ms,2),' '.join(map(str,ids))))
            with output.open('w',newline='') as f:
                w=csv.writer(f)
                w.writerow(['seed','collection','first_hit_or_zero','hits','ms','top10'])
                w.writerows(rows)
            print('Hits, HR@10, MRR@10, median ms:',sum(bool(r[2]) for r in rows),mean(bool(r[2]) for r in rows),mean(1/r[2] if r[2] else 0 for r in rows),median(r[4] for r in rows))
        finally:
            source.close()
            database.DATABASE=old

if __name__=='__main__':
    from app.recommender.content_based import recommend_for_user
    mode=sys.argv[1]
    if mode not in ('v8','new'): raise SystemExit('Choose v8 or new')
    evaluate(Path(sys.argv[2]) if len(sys.argv)>2 else Path('app.db'),Path(mode+'.csv'),v8.recommend_for_user if mode=='v8' else recommend_for_user)
