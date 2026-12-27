import importlib.util,json,pathlib,shutil,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('validator_v2',ROOT/'tests/validate-package.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
class VisualStudio(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.root=pathlib.Path(self.tmp.name)/'plugin';shutil.copytree(ROOT,self.root,ignore=shutil.ignore_patterns('.git','__pycache__'))
 def test_both_suites(self):
  report=v.validate(self.root);self.assertEqual(report['benchmarks'],36);self.assertEqual(report['studio_benchmarks'],12)
 def test_missing_profile(self):
  (self.root/'references/visual/photo-editing.md').unlink()
  with self.assertRaisesRegex(ValueError,'broken local link|missing visual module'):v.validate(self.root)
 def test_case_id_collision(self):
  p=self.root/'tests/visual-studio-benchmarks.json';rows=json.loads(p.read_text());rows[0]['id']='W01';p.write_text(json.dumps(rows))
  with self.assertRaisesRegex(ValueError,'overlapping benchmark'):v.validate(self.root)
 def test_missing_portrait(self):
  (self.root/'tests/fixtures/portrait-synthetic.png').unlink()
  with self.assertRaisesRegex(ValueError,'missing fixture'):v.validate(self.root)
 def test_bad_fixture_path(self):
  p=self.root/'tests/visual-studio-benchmarks.json';rows=json.loads(p.read_text());rows[0]['fixture_paths']=['../missing.png'];p.write_text(json.dumps(rows))
  with self.assertRaisesRegex(ValueError,'invalid studio fixture'):v.validate(self.root)
if __name__=='__main__':unittest.main()
