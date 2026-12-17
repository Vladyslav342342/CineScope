import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from app import create_app
from app.models import database as db
from app.recommender.content_based import recommendations

class RankingTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.patch_db(tmp)
        self.client=create_app().test_client()
        with self.client.session_transaction() as s:
            s.update(user_id=1,username='test',csrf='token')

    def patch_db(self,tmp):
        p=patch.object(db,'DATABASE',Path(tmp.name)/'test.db')
        p.start()
        self.addCleanup(p.stop)

    def test_cold(self):
        self.assertIn(b'Popular titles',self.client.get('/recommendations').data)
        self.assertEqual(len(recommendations(1)[0]),24)

    def test_exclude_many_low_ratings(self):
        with db.get_db() as c:
            c.execute('INSERT INTO ratings(user_id,movie_id,rating) SELECT 1,id,2 FROM movies ORDER BY rating DESC LIMIT 210')
        self.assertEqual(len(recommendations(1)[0]),24)

    def test_overlap_and_isolation(self):
        with db.get_db() as c:
            c.execute('INSERT INTO favorites(user_id,movie_id) VALUES(1,2)')
            c.execute('INSERT INTO ratings(user_id,movie_id,rating) VALUES(1,2,5),(1,4,1)')
        rows,n=recommendations(1)
        self.assertEqual(n,1)
        self.assertFalse({2,4}&{r['id'] for r in rows})
        self.assertEqual(rows[0]['match_id'],2)
        self.assertEqual(recommendations(2)[1],0)

    def test_feedback(self):
        self.assertEqual(self.client.post('/rate/2',data=dict(csrf='token',rating='4')).status_code,302)
        self.assertIn(b'Closest match',self.client.get('/recommendations').data)
        self.client.post('/rate/2',data=dict(csrf='token',rating='3'))
        self.assertEqual(recommendations(1)[1],0)

    def test_empty_metadata(self):
        with db.get_db() as c:
            c.execute("UPDATE movies SET title='',description=NULL,director=NULL,genre=NULL")
            c.execute('INSERT INTO favorites(user_id,movie_id) VALUES(1,1)')
        self.assertEqual(len(recommendations(1)[0]),24)

    def test_languages(self):
        for lang in ('pl','de','uk','en'):
            with self.client.session_transaction() as s:
                s['prefs']={'lang':lang}
            response=self.client.get('/recommendations')
            self.assertEqual(response.status_code,200)
            self.assertNotIn(b'rec_tip',response.data)
