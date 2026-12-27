import importlib.util, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

PATH=Path(__file__).resolve().parents[1]/'skills'/'design-layout'/'scripts'/'deck_catalog.py'
spec=importlib.util.spec_from_file_location('deck_catalog',PATH)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def ref(title,slug,category,description=''):
    return {'kind':'reference','title':title,'url':f'https://www.deck.gallery/{slug}/','categories':[category],'slide_count':12,'description':description,'cover':'https://example.test/image.png'}

class CatalogTest(unittest.TestCase):
    def setUp(self):
        self.raw=[ref('Revenue report','revenue','report','Quarterly performance'),ref('Pitch deck','pitch','pitch','SaaS revenue'),ref('Visual identity','identity','guideline')]
    def test_safe_and_minimal(self):
        invalid={**self.raw[0],'url':'https://evil.example/x/'}
        unknown={**self.raw[0],'kind':'template'}
        records=m.sanitize(self.raw+[invalid,unknown,self.raw[0]])
        self.assertEqual(3,len(records)); out=m.search(records,'revenue',(),6)
        self.assertEqual(['Revenue report','Pitch deck'],[x['title'] for x in out]);self.assertNotIn('description',out[0]);self.assertNotIn('cover',out[0])
    def test_filter_and_no_invention(self):
        records=m.sanitize(self.raw)
        self.assertEqual(['Pitch deck'],[x['title'] for x in m.search(records,'revenue',['pitch'])]);self.assertEqual([],m.search(records,'foobar'));self.assertFalse(m.safe_url('https://deck.gallery/a/?x=secret'))
    def test_cached_no_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/'catalog.json').write_text(json.dumps(self.raw))
            with patch.object(m,'build_opener',side_effect=AssertionError('network must not run')):
                records,status=m.cached_fetch(p)
            self.assertEqual('cached',status);self.assertEqual(3,len(records))
    def test_backoff_no_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/'retry-after.txt').write_text(str(m.time.time()+6000))
            with patch.object(m,'build_opener',side_effect=AssertionError('network must not run')):
                with self.assertRaisesRegex(RuntimeError,'rate limited'):m.cached_fetch(p)
if __name__=='__main__':unittest.main()
