import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from html.parser import HTMLParser
from urllib.parse import urlparse,parse_qs

class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.genres=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='a' and 'genre-link' in attrs.get('class','').split():
            self.genres.append(attrs['href'])

class LocalizationTests(unittest.TestCase):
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
        self.mock=patch('app.tmdb.configured',return_value=True)
        self.mock.start()
    def tearDown(self):
        self.mock.stop()
        self.db.DATABASE=self.old
        self.temp.cleanup()
    def language(self,lang):
        with self.client.session_transaction() as s:
            s['prefs']={'lang':lang}
    def test_genre_links(self):
        # Both card and details tags navigate to the actual SQL-filtered catalogue.
        for url in ('/','/movie/1'):
            page=self.client.get(url)
            self.assertEqual(page.status_code,200)
            links=Links();links.feed(page.data.decode())
            self.assertTrue(links.genres)
            address=links.genres[0]
            args=parse_qs(urlparse(address).query)
            self.assertIn('genre',args)
            self.assertEqual(urlparse(address).fragment,'catalog')
            result=self.client.get(address)
            self.assertEqual(result.status_code,200)
            self.assertIn(b'onchange="this.form.requestSubmit()"',result.data)
            self.assertIn(('value="'+args['genre'][0]+'" selected').encode(),result.data)
    def test_localization_cache_and_english_preserved(self):
        with self.db.get_db() as conn:
            old=conn.execute('SELECT title,description FROM movies WHERE id=1').fetchone()
            original=tuple(old)
            conn.execute("UPDATE movies SET tmdb_id=9911,detailed=1 WHERE id=1")
        self.language('uk')
        self.assertIn(b'data-localization-url=',self.client.get('/movie/1').data)
        with patch('app.tmdb.get',return_value={'title':'Українська назва','overview':'Український опис'}) as get:
            result=self.client.get('/movie/1/localization')
            self.assertEqual(result.json['title'],'Українська назва')
            self.assertEqual(result.json['description'],'Український опис')
            self.assertEqual(get.call_args.kwargs['language'],'uk-UA')
            self.assertTrue(result.json['complete'])
            self.client.get('/movie/1/localization')
            self.assertEqual(get.call_count,1)
        self.assertIn('Український опис'.encode(),self.client.get('/movie/1').data)
        self.assertIn('Українська назва'.encode(),self.client.get('/?search=Українська назва').data)
        self.language('pl')
        with patch('app.tmdb.get',return_value={'title':'Polski tytuł','overview':''}) as get:
            result=self.client.get('/movie/1/localization')
            self.assertEqual(result.json['title'],'Polski tytuł')
            self.assertEqual(result.json['description'],original[1])
            self.assertEqual(get.call_args.kwargs['language'],'pl-PL')
        self.language('en')
        with patch('app.tmdb.get') as get:
            self.assertEqual(self.client.get('/movie/1/localization').json['title'],original[0])
            get.assert_not_called()
        with self.db.get_db() as conn:
            self.assertEqual(tuple(conn.execute('SELECT title,description FROM movies WHERE id=1').fetchone()),original)
            self.assertEqual(conn.execute('SELECT COUNT(*) FROM movie_localizations WHERE movie_id=1').fetchone()[0],2)
    def test_legacy_resolution_and_failure(self):
        from app.tmdb import TMDBError
        with self.db.get_db() as conn:
            item=conn.execute('SELECT title,year,description FROM movies WHERE id=1').fetchone()
        self.language('de')
        response={'results':[{'id':991,'title':item['title'],'release_date':str(item['year'])+'-01-01'}]}
        with patch('app.tmdb.get',side_effect=[response,{'title':'Deutscher Titel','overview':'Deutsche Handlung'}]) as get:
            result=self.client.get('/movie/1/localization')
            self.assertEqual(result.json['title'],'Deutscher Titel')
            self.assertEqual(get.call_args_list[0].args[0],'/search/movie')
            self.assertEqual(get.call_args_list[1].args[0],'/movie/991')
        self.language('uk')
        with patch('app.tmdb.get',side_effect=TMDBError(429)):
            result=self.client.get('/movie/1/localization')
            self.assertEqual(result.json['title'],item['title'])
            self.assertFalse(result.json['complete'])
        with self.db.get_db() as conn:
            self.assertIsNone(conn.execute('SELECT tmdb_id FROM movies WHERE id=1').fetchone()[0])

if __name__=='__main__': unittest.main()
