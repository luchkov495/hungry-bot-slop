import contextlib,csv,io,json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import pairwise_eval as ev

class Evaluation(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
  self.d=Path(self.temp.name);self.src=self.d/'input.jsonl';self.out=self.d/'blind.csv';self.key=self.d/'key.json'
 def prepare(self,rows,cases=None):
  self.src.write_text('\n'.join(json.dumps(r) for r in rows))
  with contextlib.redirect_stdout(io.StringIO()):return ev.prepare(self.src,self.out,self.key,42,cases)
 def ratings(self,rows):
  p=self.d/'rated.csv'
  with p.open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=['id','rater','winner','reason']);w.writeheader();w.writerows(rows)
  with contextlib.redirect_stdout(io.StringIO()):return ev.summarize(p,self.key)
 def row(self,id='P0001',rater='r',winner='tie',reason='test'):return dict(id=id,rater=rater,winner=winner,reason=reason)
 def single(self):return self.prepare([dict(id='a',baseline='a',plugin='b')])
 def meta(self):return dict(baseline_version='1.5.2',plugin_version='1.6.0',model='test',date='2026-11-17',tool='fixture')
 def test_repeats_and_raters_not_independent_cases(self):
  p=self.prepare([dict(id='a1',case_id='A',baseline='old',plugin='new'),dict(id='a2',case_id='A',baseline='old',plugin='new'),dict(id='b1',case_id='B',baseline='old',plugin='new')])
  rows=[]
  for ident,sides in p['pairs'].items():
   side=next(s for s in ('left','right') if sides[s]==('baseline' if sides['case_id']=='A' else 'plugin'))
   rows.append(self.row(ident,winner=side))
   if sides['case_id']=='B':rows.append(self.row(ident,'second',side))
  result=self.ratings(rows)
  self.assertEqual(result['independent_runs'],3);self.assertEqual(result['macro_plugin_share'],.5)
  self.assertEqual(result['case_plugin_shares'],{'A':0.,'B':1.})
 def test_ties_invalid_unrated(self):
  self.prepare([dict(id=str(i),baseline='a',plugin='b') for i in range(3)])
  r=self.ratings([self.row(f'P{i+1:04}',winner=w,reason='test' if w else '') for i,w in enumerate(['tie','invalid',''])])
  self.assertEqual(r['macro_plugin_share'],.5);self.assertEqual(r['rating_counts']['invalid'],1);self.assertEqual(r['rating_counts']['unrated'],1)
 def test_all_invalid_no_score(self):
  self.single();self.assertIsNone(self.ratings([self.row(winner='invalid')])['macro_plugin_share'])
 def test_disagreement(self):
  self.single();r=self.ratings([self.row(rater='a',winner='left'),self.row(rater='b',winner='right')])
  self.assertEqual(r['rater_disagreements'],['P0001']);self.assertEqual(r['macro_plugin_share'],.5)
 def test_duplicate_run(self):
  with self.assertRaisesRegex(ValueError,'duplicate run'):self.prepare([dict(id='x',baseline='a',plugin='b')]*2)
 def test_empty_output(self):
  with self.assertRaisesRegex(ValueError,'nonempty'):self.prepare([dict(id='x',baseline='',plugin='b')])
 def test_missing_artifact(self):
  with self.assertRaisesRegex(ValueError,'artifact'):self.prepare([dict(id='x',baseline_artifact='missing.png',plugin='b')])
 def test_artifact_blinding(self):
  (self.d/'plugin-version-secret.png').write_bytes((ROOT/'tests/fixtures/robot.png').read_bytes())
  self.prepare([dict(id='x',baseline='a',plugin_artifact='plugin-version-secret.png')])
  self.assertNotIn('plugin-version-secret',self.out.read_text(encoding='utf-8-sig'));self.assertTrue(list((self.d/'artifacts').glob('P0001-*.png')))
 def test_missing_metadata(self):
  with self.assertRaisesRegex(ValueError,'metadata'):self.prepare([dict(id='W11',baseline='a',plugin='b')],ROOT/'tests/benchmarks.json')
 def test_repeat_specification(self):
  with self.assertRaisesRegex(ValueError,'repeat count'):self.prepare([dict(id='I01-1',case_id='I01',baseline='a',plugin='b',metadata=self.meta())],ROOT/'tests/benchmarks.json')
 def test_fixture_copy_and_coverage(self):
  p=self.prepare([dict(id='D07',baseline='a',plugin='b',metadata=self.meta())],ROOT/'tests/benchmarks.json')
  self.assertEqual((self.d/'fixtures/steps.png').read_bytes(),(ROOT/'tests/fixtures/steps.png').read_bytes());self.assertEqual(len(p['omitted_cases']),35)
 def test_duplicate_rater(self):
  self.single()
  with self.assertRaisesRegex(ValueError,'duplicate rating'):self.ratings([self.row(),self.row()])
 def test_missing_rating(self):
  self.single()
  with self.assertRaisesRegex(ValueError,'missing rating'):self.ratings([])
 def test_unknown_winner(self):
  self.single()
  with self.assertRaisesRegex(ValueError,'unsupported winner'):self.ratings([self.row(winner='maybe')])
 def test_reason_required(self):
  self.single()
  with self.assertRaisesRegex(ValueError,'reason'):self.ratings([self.row(reason='')])
 def test_no_overwrite(self):
  self.single()
  with self.assertRaisesRegex(ValueError,'already exists'):self.single()

if __name__=='__main__':unittest.main()
