import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from flask import Flask
from app import player

class PlayerTests(unittest.TestCase):
    def test_links(self):
        for prefix in ['https://youtu.be/', 'https://www.youtube.com/watch?v=']:
            self.assertEqual(player.youtube_id(prefix+'abcdefghijk'),'abcdefghijk')
        for link in ['https://example.com/watch?v=abcdefghijk','https://youtube.com/results?search_query=test',None]:
            self.assertIsNone(player.youtube_id(link))

    def test_range(self):
        app=Flask(__name__)
        app.register_blueprint(player.bp)
        with TemporaryDirectory() as root, patch.object(player,'ROOT',Path(root)):
            folder=Path(root)/'1'
            folder.mkdir()
            (folder/'de-720p.mp4').write_bytes(b'12345')
            (folder/'other.txt').write_text('private')
            client=app.test_client()
            with client.get('/media/1/de-720p.mp4',headers={'Range':'bytes=1-2'}) as r:
                self.assertEqual((r.status_code,r.data),(206,b'23'))
            self.assertEqual(client.get('/media/1/other.txt').status_code,404)
