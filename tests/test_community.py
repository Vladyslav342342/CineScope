import os, tempfile, unittest, sqlite3
from pathlib import Path
from unittest.mock import patch

class CommunityTests(unittest.TestCase):
    def setUp(self):
        from app.models import database
        from app import create_app
        self.temp=tempfile.TemporaryDirectory()
        self.old=database.DATABASE
        database.DATABASE=Path(self.temp.name)/'test.db'
        self.db=database
        self.app=create_app()
        self.app.testing=True
        self.client=self.app.test_client()
        self.other=self.app.test_client()
    def tearDown(self):
        self.db.DATABASE=self.old
        self.temp.cleanup()
    def post(self,client,url,**data):
        with client.session_transaction() as s: s['csrf']='test-token'
        return client.post(url,data={**data,'csrf':'test-token'},follow_redirects=True)
    def login(self,client,name):
        self.post(client,'/register',username=name,email=name+'@example.test',password='test1234')
        self.post(client,'/login',username=name,password='test1234')
    def test_existing_facts(self):
        with self.db.get_db() as db:
            db.execute("UPDATE movies SET detailed=1,tmdb_id=1234 WHERE id=1")
        data=dict(id=1234,release_date='2003-05-01',budget=4000000,revenue=0,
            credits=dict(cast=[dict(name='Test actor',character='Role A')],
            crew=[dict(job=job,name=job+' name') for job in ['Director','Screenplay','Producer']]))
        with patch('app.tmdb.configured',return_value=True),patch('app.tmdb.get',return_value=data) as api:
            response=self.client.get('/movie/1/facts')
            for name in ['Role A','Test actor','Director name','Screenplay name','Producer name','USD','01.05.2003']:
                self.assertIn(name.encode(),response.data)
            self.assertNotIn(b'Box office',response.data)
            self.client.get('/movie/1/facts')
            self.assertEqual(api.call_count,1)
            self.assertIn(b'01.05.2003',self.client.get('/movie/1').data)
    def test_series_facts(self):
        from app.facts import extract
        info=extract(dict(first_air_date='1969-04-07',created_by=[dict(name='A')],
            aggregate_credits=dict(cast=[dict(name='B',roles=[dict(character='C')])],
            crew=[dict(name='D',jobs=[dict(job='Writer'),dict(job='Screenplay')])])),'tv')
        self.assertEqual(info['people'],dict(creators=['A'],written=['D']))
        self.assertEqual(info['cast'][0]['role'],'C')
        self.assertEqual(info['premiere'],'07.04.1969')
    def test_profile_art(self):
        from io import BytesIO
        self.login(self.client,'designer')
        self.login(self.other,'another')
        image=Path('app/static/cine.png').read_bytes()
        self.post(self.client,'/profile/design',frame='ice',cover=(BytesIO(image),'a.png'),portrait=(BytesIO(image),'b.png'))
        for name in ('portrait','cover'):
            path='/profile/image/'+name
            self.assertEqual(self.client.get(path).mimetype,'image/webp')
            self.assertEqual(self.other.get(path).status_code,404)
        self.post(self.client,'/profile/design',frame='gold',cover=(BytesIO(b'bad'),'a.png'))
        self.assertIn(b'data-frame="ice"',self.client.get('/profile').data)
        self.post(self.client,'/profile/design',frame='plain',clear_cover='on')
        self.assertEqual(self.client.get('/profile/image/cover').status_code,404)
        self.assertEqual(self.client.get('/profile/image/portrait').status_code,200)
    def test_error_pages(self):
        from flask import abort
        for code in (400,403,404,405,413,500,503):
            self.app.add_url_rule('/err'+str(code),str(code),lambda n=code:abort(n))
        for code in (400,403,404,405,413,500,503):
            response=self.client.get('/err'+str(code))
            self.assertEqual(response.status_code,code)
            self.assertIn(b'Back to catalogue',response.data)
    def test_v6_trailer(self):
        with self.db.get_db() as db:
            db.execute("UPDATE movies SET trailer_url='',tmdb_id=777777,detailed=1 WHERE id=1")
        with patch('app.tmdb.configured',return_value=True),patch('app.tmdb.get',return_value={'results':[dict(site='YouTube',type='Trailer',key='abcdefghijk')]}) as api:
            self.assertEqual(self.client.get('/movie/1/trailer').json['key'],'abcdefghijk')
            self.assertEqual(self.client.get('/movie/1/trailer').json['key'],'abcdefghijk')
            self.assertEqual(api.call_count,1)
    def test_v6_ai(self):
        from app.gemini import AIUnavailable
        self.login(self.client,'testai6')
        with patch('app.gemini.configured',return_value=True),patch('app.gemini.generate',side_effect=AIUnavailable('ai_quota')):
            self.assertIn(b'429',self.post(self.client,'/chat',message='space').data)
        with self.client.session_transaction() as s: s['prefs']={'lang':'pl'}
        with patch('app.gemini.generate',return_value='Testowy opis'):
            self.assertEqual(self.post(self.client,'/movie/1/translate').json['description'],'Testowy opis')
            self.assertIn(b'Testowy opis',self.client.get('/movie/1').data)
    def test_recently_added_and_immutable_timestamp(self):
        from app.tmdb import upsert
        with self.db.get_db() as conn:
            data=dict(id=20001,title='Newly Added Demo',release_date='1980-01-01',genre_ids=[18],original_language='en',overview='Demo')
            mid=upsert(conn,data,'movie')
            added=conn.execute('SELECT added_at FROM movies WHERE id=?',(mid,)).fetchone()[0]
            self.assertTrue(added)
            conn.execute("UPDATE movies SET added_at='2026-01-01T00:00:00Z' WHERE id=?",(mid,))
            upsert(conn,{**data,'vote_average':7},'movie')
            self.assertEqual(conn.execute('SELECT added_at FROM movies WHERE id=?',(mid,)).fetchone()[0],'2026-01-01T00:00:00Z')
            data2=dict(id=20002,title='Newest catalogue entry',release_date='1970-01-01',genre_ids=[16],original_language='ja')
            mid2=upsert(conn,data2,'movie')
            self.assertNotEqual(mid,mid2)
        r=self.client.get('/?sort=added')
        self.assertIn(b'Newest catalogue entry',r.data)
        self.assertIn(b'Newest catalogue entry',self.client.get('/?category=anime&sort=added').data)
    def test_ukrainian(self):
        self.login(self.client,'student')
        r=self.post(self.client,'/settings',lang='uk',theme='dark',accent='purple',shape='rounded',density='comfortable')
        self.assertIn('Налаштування збережено'.encode(),r.data)
        self.assertIn(b'lang="uk"',self.client.get('/').data)
        from app.i18n import STRINGS
        self.assertTrue(all('uk' in values for values in STRINGS.values()))
    def test_ai_search_and_private_discussion(self):
        self.login(self.client,'student')
        self.login(self.other,'other')
        with self.db.get_db() as conn: title=conn.execute('SELECT title FROM movies WHERE id=1').fetchone()[0]
        import json
        with patch('app.gemini.configured',return_value=True), patch('app.gemini.generate',return_value=json.dumps({'titles':[title,'Not in current database'],'explanation':'Model identified this.'})):
            r=self.post(self.client,'/chat',message='A difficult description')
            self.assertIn(b'Model identified this.',r.data)
            self.assertIn(b'Not in current database',r.data)
        with patch('app.gemini.configured',return_value=True),patch('app.gemini.generate',return_value='A thoughtful discussion answer.') as generate:
            r=self.post(self.client,'/movie/1/ai',message='Explain the themes',spoilers='0')
            self.assertIn(b'A thoughtful discussion answer.',r.data)
            self.assertIn('Do not reveal twists',generate.call_args.args[1])
        self.assertNotIn(b'A thoughtful discussion answer.',self.other.get('/movie/1/ai').data)
        self.assertNotIn(b'A thoughtful discussion answer.',self.client.get('/movie/1/ai?spoilers=1').data)
        self.assertEqual(self.post(self.client,'/movie/1/ai',action='clear',spoilers='0').status_code,200)
        self.assertNotIn(b'A thoughtful discussion answer.',self.client.get('/movie/1/ai').data)
    def test_community_two_accounts(self):
        self.login(self.client,'student')
        self.login(self.other,'other')
        r=self.post(self.client,'/movie/1/community',message='<script>alert(1)</script> movie opinion',spoilers='1')
        self.assertEqual(r.status_code,200)
        self.assertNotIn(b'<script>alert(1)</script>',r.data)
        rows=self.other.get('/movie/1/community/messages').json
        self.assertEqual(len(rows),1)
        self.assertTrue(rows[0]['spoilers'])
        self.assertFalse(rows[0]['own'])
        self.assertEqual(rows[0]['username'],'student')
        self.assertEqual(self.other.get('/movie/2/community/messages').json,[])
        mid=rows[0]['id']
        r=self.post(self.other,'/movie/1/community',action='delete',message_id=mid)
        self.assertEqual(r.status_code,403)
        self.post(self.other,'/movie/1/community',action='report',message_id=mid)
        self.assertTrue(self.other.get('/movie/1/community/messages').json[0]['reported'])
        self.post(self.client,'/movie/1/community',action='delete',message_id=mid)
        self.assertEqual(self.other.get('/movie/1/community/messages').json,[])
        self.assertEqual(self.app.test_client().get('/movie/1/community/messages').status_code,401)

if __name__=='__main__': unittest.main()
