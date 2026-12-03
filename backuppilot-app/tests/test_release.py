import tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
from backuppilot.release import verify_zip,digest,sync,REPO
from backuppilot import autostart
class ReleaseTests(unittest.TestCase):
 def test_hash(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'a.zip'
   with zipfile.ZipFile(p,'w') as z:z.writestr('hello','world')
   verify_zip(p,digest(p));self.assertRaises(ValueError,verify_zip,p,'0'*64)
 def test_origin(self):
  with patch('backuppilot.release.git',return_value='https://example.com/other') as g:
   self.assertRaises(ValueError,sync,Path('.'));self.assertEqual(g.call_count,1)
 def test_dirty_push(self):
  with patch('backuppilot.release.git',side_effect=[f'https://github.com/{REPO}.git',f'https://github.com/{REPO}.git','','main',' M README.md']) as g:
   self.assertRaises(ValueError,sync,Path('.'),True);self.assertEqual(g.call_count,5)
 def test_autostart(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t); app=p/'start.bat';app.touch();dest=p/'startup'/'app.bat'
   with patch.object(autostart,'location',return_value=dest),patch.object(autostart.profiles,'location',return_value=p/'profiles.json'),patch.object(autostart.profiles,'load',return_value={'demo':{}}),patch.object(autostart.profiles,'validate'):
    autostart.configure('demo',app);self.assertEqual(autostart.profile(),'demo');self.assertIn('--autostart-worker',dest.read_text());autostart.configure('demo',app);autostart.disable();self.assertFalse(dest.exists())
