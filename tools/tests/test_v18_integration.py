"""Synthetic failures with an existing output folder, no repository changes."""
from pathlib import Path
import tempfile
import unittest

from tools.v18_integration import check_assets, require_build


class IntegrationTests(unittest.TestCase):
    pack = '{"protectedSha":"abc","mode":"check","exit":0}\n'
    scan = ('[public-people] 155 people, keys ok=true, circle lines=1056, hits=155 '
            '(han 155, en-letters 0, en-words 0), limit=155, added=0, basis=6')

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dist = Path(folder.name)
        (self.dist/'.vite').mkdir()
        (self.dist/'.vite/manifest.json').write_text('{}')
        (self.dist/'index.html').write_text('<main></main>')
        self.good = self.pack + self.scan

    def test_complete(self):
        require_build(0, self.good, self.dist)

    def test_failed_build_never_accepts_leftover_output(self):
        with self.assertRaises(SystemExit):
            require_build(1, self.good, self.dist)

    def test_missing_or_invalid_gates(self):
        for log in (self.pack, self.scan, self.good.replace('added=0', 'added=1'),
                    self.good.replace('hits=155', 'hits=156'), self.good.replace('basis=6', 'basis=7'),
                    self.good + '\nSome chunks are larger than 500 kB'):
            with self.subTest(log=log), self.assertRaises(SystemExit):
                require_build(0, log, self.dist)

    def test_player_not_public(self):
        (self.dist/'v18/intro').mkdir(parents=True)
        with self.assertRaises(SystemExit):
            require_build(0, self.good, self.dist)

    def test_unregistered_media(self):
        path = ['site/public/new/room.glb']
        with self.assertRaises(SystemExit):
            check_assets(path, '', lambda _: '')
        check_assets(path, '[CC0-1.0] new/room.glb https://example.org/source', lambda _: '')
        check_assets(path, '', lambda _: '| room.glb | CC0 | https://example.org/source |')


if __name__ == '__main__':
    unittest.main()
