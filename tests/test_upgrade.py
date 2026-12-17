import os, shutil, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

class UpgradeTests(unittest.TestCase):
    def setUp(self):
        from app import config
        from app.models import database
        self.temp=tempfile.TemporaryDirectory()
        self.path=Path(self.temp.name)/'test.db'
        self.old=database.DATABASE
        database.DATABASE=self.path
        self.database=database
        self.database.init_db()
        from app import create_app
        self.app=create_app()
        self.app.testing=True
        self.client=self.app.test_client()
    def tearDown(self):
        self.database.DATABASE=self.old
        self.temp.cleanup()
    def post(self,path,data):
        with self.client.session_transaction() as s:
            s['csrf']='test-token'
        return self.client.post(path,data={**data,'csrf':'test-token'},follow_redirects=True)
    def login(self):
        r=self.post('/register',dict(username='student',email='student@example.test',password='test1234'))
        self.assertEqual(r.status_code,200)
        r=self.post('/login',dict(username='student',password='test1234'))
        self.assertEqual(r.status_code,200)
    def test_pages_and_account(self):
        self.assertIn(b'Find your next favourite',self.client.get('/').data)
        self.assertEqual(self.client.get('/?year=1994&genre=Drama&category=movie').status_code,200)
        self.assertEqual(self.client.get('/?page=oops').status_code,200)
        self.login()
        self.assertEqual(self.post('/rate/1',{'rating':'5'}).status_code,200)
        self.assertEqual(self.post('/favorite/1',{}).status_code,200)
        self.assertIn(b'5 / 5',self.client.get('/profile').data)
        self.assertEqual(self.client.get('/recommendations').status_code,200)
        self.assertEqual(self.client.get('/movie/1').status_code,200)
        self.assertEqual(self.client.get('/movie/999999').status_code,404)
        self.assertEqual(self.post('/chat',{'message':'space science fiction'}).status_code,200)
    def test_preferences(self):
        self.login()
        reply=self.post('/settings',dict(lang='de',theme='light',accent='green',shape='square',density='compact'))
        self.assertIn(b'Einstellungen gespeichert',reply.data)
        self.assertIn(b'data-theme="light"',reply.data)
        self.post('/logout',{})
        self.post('/login',dict(username='student',password='test1234'))
        self.assertIn(b'data-accent="green"',self.client.get('/').data)
    def test_import_identity(self):
        from app.tmdb import upsert
        with self.database.get_db() as db:
            old=db.execute('SELECT * FROM movies WHERE id=1').fetchone()
            payload=dict(id=999,title=old['title'],release_date=f"{old['year']}-01-01",genre_ids=[18],poster_path=old['poster_url'].split('/w500')[-1],original_language='en',overview='New description',vote_average=8)
            self.assertEqual(upsert(db,payload,'movie'),1)
            self.assertEqual(upsert(db,payload,'movie'),1)
            tv=dict(id=999,name='A new anime series',first_air_date='2025-01-01',genre_ids=[16],original_language='ja',overview='Test fixture')
            new_id=upsert(db,tv,'tv')
            self.assertNotEqual(new_id,1)
            self.assertEqual(db.execute('SELECT category FROM movies WHERE id=?',(new_id,)).fetchone()[0],'anime')
            self.assertEqual(db.execute('SELECT COUNT(*) FROM movies WHERE tmdb_id=999').fetchone()[0],2)
        self.assertIn(b'A new anime series',self.client.get('/?category=anime&year=2025&genre=Animation').data)

if __name__=='__main__': unittest.main()
