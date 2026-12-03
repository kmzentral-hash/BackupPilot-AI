import tempfile,unittest
from pathlib import Path
from backuppilot.profiles import save,load
class ProfilesTests(unittest.TestCase):
 def test_no_secret(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t); (p/'src').mkdir(); f=p/'profiles.json'; save('test',{'source':str(p/'src'),'repo':str(p/'repo'),'interval':'60','password':'private'},f)
   self.assertNotIn('private',f.read_text());self.assertEqual(load(f)['test']['interval'],60)
 def test_overlap(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t); self.assertRaises(ValueError,save,'test',{'source':t,'repo':str(p/'repo'),'interval':60},p/'profiles.json')
