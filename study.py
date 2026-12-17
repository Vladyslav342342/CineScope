"""Private, local comparison of two top-10 lists from one real account."""
import random
from app.models.database import get_db
from app.recommender.content_based import recommendations
from benchmark.v8 import recommend_for_user

def main():
    name=input('Nazwa własnego konta CineScope / Your username: ').strip()
    with get_db() as db:
        user=db.execute('SELECT id FROM users WHERE username=?',(name,)).fetchone()
    if not user:
        raise SystemExit('Account not found.')
    new,n=recommendations(user[0],10)
    if n<3:
        raise SystemExit('First rate at least three titles 4–5 stars or add them to favourites.')
    old=recommend_for_user(user[0],10)
    if min(len(old),len(new))<10:
        raise SystemExit('Not enough candidates for Precision@10.')
    titles={m['id']:m for m in old+new}
    order=list(titles)
    random.SystemRandom().shuffle(order)
    votes={}
    for mid in order:
        m=titles[mid]
        print('\n',m['title'],m['year'],m['genre'])
        print(m['description'] or '')
        vote=input('Czy ta propozycja pasuje do Twojego gustu? 1 = tak, 0 = nie: ').strip()
        while vote not in ('0','1'):
            vote=input('1 / 0: ').strip()
        votes[mid]=int(vote)
    for version,ranking in [('V8',old),('V8.1',new)]:
        print(version, 'Precision@10:',sum(votes[m['id']] for m in ranking)/10)
    print('One participant only. No answers saved.')
if __name__=='__main__':
    main()
