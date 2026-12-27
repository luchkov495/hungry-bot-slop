"""Preservation of the 24 original scenarios plus usable new cases."""
import json
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]

class Cases(unittest.TestCase):
    def test_distribution(self):
        rows=json.loads((ROOT/'tests/benchmarks.json').read_text())
        self.assertEqual(len(rows),36)
        self.assertEqual({a:sum(v['area']==a for v in rows) for a in ('writing','image','design')},{'writing':14,'image':11,'design':11})
        for row in rows:
            self.assertTrue(row['prompt'] and row['checks'])
            for path in row['fixture_paths']: self.assertTrue((ROOT/path).is_file())

if __name__=='__main__':unittest.main()
