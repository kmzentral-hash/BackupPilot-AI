import unittest,tempfile,subprocess
from pathlib import Path
from backuppilot.publication import audit,scan_bytes

class PublicationTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)
  self.git('init','-q');self.git('config','user.email','test@example.invalid');self.git('config','user.name','Test')
 def git(self,*a):return subprocess.run(['git','-C',str(self.p),*a],check=True,capture_output=True)
 def commit(self,name,data):
  (self.p/name).write_text(data);self.git('add','--',name);self.git('commit','-qm','test')
 def test_clean(self):
  self.commit('README.md','hello');self.assertEqual(audit(self.p)['status'],'PASS')
 def test_history(self):
  secret='gh'+'p_'+'a'*36;self.commit('README.md',secret);self.commit('README.md','removed');r=audit(self.p);self.assertEqual(r['status'],'BLOCKED');self.assertNotIn(secret,str(r));self.assertTrue(any(x['scope']=='history' for x in r['findings']))
 def test_staged(self):
  self.commit('README.md','hello');(self.p/'README.md').write_text('gh'+'p_'+'b'*36);self.git('add','README.md');(self.p/'README.md').write_text('hello');self.assertTrue(any(x['scope']=='index' for x in audit(self.p)['findings']))
 def test_unknown(self):
  (self.p/'private.txt').write_text('private');self.assertEqual(audit(self.p)['status'],'BLOCKED')
 def test_binary(self):self.assertEqual(scan_bytes('backuppilot-app/logo.png',b'\x00x'),['binary-review'])
 def test_ignored(self):
  self.commit('.gitignore','profiles.json\n');(self.p/'profiles.json').write_text('private');self.assertEqual(audit(self.p)['status'],'PASS')
 def test_nonrepo(self):
  with tempfile.TemporaryDirectory() as t:self.assertEqual(audit(t)['status'],'BLOCKED')
