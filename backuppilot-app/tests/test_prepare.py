import tempfile, subprocess, unittest
from pathlib import Path
from backuppilot.prepare import prepare
class PrepareTests(unittest.TestCase):
 def test_preview_apply_repeat(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'repo';p.mkdir();subprocess.run(['git','init','-q',str(p)],check=True)
   a=p/'backuppilot-app';a.mkdir()
   for n in ('README.md','LICENSE','.gitignore'): (p/n).write_text('old\n')
   for n in ('PORTFOLIO_README.md','LICENSE','.gitignore'): (a/n).write_text('new\n')
   self.assertEqual(prepare(p)['status'],'PREVIEW');self.assertEqual((p/'README.md').read_text(),'old\n')
   r=prepare(p,True);self.assertEqual((p/'LICENSE').read_text(),'old\n');self.assertEqual((p/'README.md').read_text(),'new\n');self.assertEqual((Path(r['backup'])/'README.md').read_text(),'old\n');self.assertIn('old',(p/'.gitignore').read_text());self.assertEqual(prepare(p,True)['changed'],[])
