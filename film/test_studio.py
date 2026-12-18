"""Run with python -m unittest discover -s film."""
from pathlib import Path
import json
import subprocess
import sys
import unittest
from studio.balance import check

FILM = Path(__file__).parent

class StudioTest(unittest.TestCase):
    def test_floor_is_configurable_and_inclusive(self):
        rows = [['full', 'classic'], ['whole', 'roses']]
        self.assertEqual(check(rows, [7, 3], .7), 7)
        self.assertEqual(check(rows, [9, 1], .7), 9)
        with self.assertRaises(ValueError):
            check(rows, [7, 3], .8)

    def test_cut(self):
        rows = [['full','ivy',.4,'plates','vine'], ['seal','ivy',.2,'full','ivy']]
        self.assertEqual(check(rows, [10, 20], .6), 20)

    def test_episodes(self):
        for path in sorted((FILM/'episodes').glob('*/build.json')):
            with self.subTest(path=path):
                subprocess.run([sys.executable, FILM/'build.py', path.parent.name.split('-')[0],
                                'check'], check=True)
                for prop in json.loads((FILM/'studio/policy.json').read_text())['excluded_props']:
                    self.assertNotIn(prop, (path.parent/'film.py').read_text())

if __name__ == '__main__':
    unittest.main()
