import importlib.util,json,shutil,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('validator',ROOT/'tests/validate-package.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
class Package(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup)
  self.root=Path(self.t.name)/'plugin';shutil.copytree(ROOT,self.root,ignore=shutil.ignore_patterns('.git','__pycache__'))
 def test_valid(self):self.assertEqual(v.validate(self.root)['benchmarks'],36)
 def test_empty_hydration_directory(self):
  (self.root/'skills/obsolete/references').mkdir(parents=True);self.assertEqual(v.validate(self.root)['skills'],4)
 def test_missing_motion_route(self):
  p=self.root/'workflows/core.md'
  p.write_text(p.read_text().replace('../skills/motion-studio-pro/SKILL.md','../skills/design-layout/SKILL.md'))
  with self.assertRaisesRegex(ValueError,'missing route: motion-studio-pro'):v.validate(self.root)
 def test_missing_motion_core(self):
  p=self.root/'skills/motion-studio-pro/SKILL.md'
  p.write_text(p.read_text().replace('../../workflows/core.md','../../workflows/visual-studio.md'))
  with self.assertRaisesRegex(ValueError,'missing common core'):v.validate(self.root)
 def test_unexpected_skill(self):
  p=self.root/'skills/unexpected';p.mkdir();(p/'SKILL.md').write_text('---\nname: unexpected\ndescription: test\n---\n')
  with self.assertRaisesRegex(ValueError,'routing skills'):v.validate(self.root)
 def test_broken_link(self):
  p=self.root/'workflows/core.md';p.write_text(p.read_text()+'\n[missing](../missing.md)\n')
  with self.assertRaisesRegex(ValueError,'broken local link'):v.validate(self.root)
 def test_manifest_drift(self):
  p=self.root/'.codex-plugin/plugin.json';m=json.loads(p.read_text());m['version']='0.0.1';p.write_text(json.dumps(m))
  with self.assertRaisesRegex(ValueError,'compatibility mismatch'):v.validate(self.root)
 def test_fixture_corruption(self):
  p=self.root/'tests/fixtures/steps.png';p.write_bytes(p.read_bytes()+b'changed')
  with self.assertRaisesRegex(ValueError,'hash mismatch'):v.validate(self.root)
 def test_frozen_prompt(self):
  p=self.root/'tests/benchmarks.json';rows=json.loads(p.read_text());rows[0]['prompt']='changed';p.write_text(json.dumps(rows))
  with self.assertRaisesRegex(ValueError,'frozen case'):v.validate(self.root)
if __name__=='__main__':unittest.main()
