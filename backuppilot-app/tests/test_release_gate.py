import unittest,tempfile,subprocess
from pathlib import Path
from unittest.mock import patch
from backuppilot.release_gate import readiness,independent_scan
class GateTests(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.p=Path(t.name).resolve()
  for args in [('init','-q'),('config','user.email','test@example.invalid'),('config','user.name','Test')]:subprocess.run(['git','-C',str(self.p),*args],check=True)
  (self.p/'README.md').write_text('example');subprocess.run(['git','-C',str(self.p),'add','README.md'],check=True);subprocess.run(['git','-C',str(self.p),'commit','-qm','test'],check=True)
 def test_missing(self):
  with patch('backuppilot.release_gate.shutil.which',return_value=None):self.assertEqual(readiness(self.p)['status'],'BLOCKED')
 def test_ready(self):
  with patch('backuppilot.release_gate.shutil.which',return_value='gitleaks'),patch('backuppilot.release_gate.independent_scan',return_value={'history':'PASS','candidate':'PASS'}):self.assertEqual(readiness(self.p)['status'],'READY_FOR_MANUAL_REVIEW')
 def test_findings(self):
  with patch('backuppilot.release_gate.shutil.which',return_value='gitleaks'),patch('backuppilot.release_gate.independent_scan',return_value={'history':'FINDINGS','candidate':'PASS'}):self.assertEqual(readiness(self.p)['status'],'BLOCKED')
 def test_primary_blocks(self):
  (self.p/'private.txt').write_text('private')
  with patch('backuppilot.release_gate.independent_scan') as scan:self.assertEqual(readiness(self.p)['status'],'BLOCKED');scan.assert_not_called()
 def test_external_invocation(self):
  real=subprocess.run
  def fake(args,**kw):
   if args[0]=='gitleaks':return subprocess.CompletedProcess(args,42 if args[1]=='git' else 0)
   return real(args,**kw)
  with patch('backuppilot.release_gate.subprocess.run',side_effect=fake):self.assertEqual(independent_scan(self.p,'gitleaks'),{'history':'FINDINGS','candidate':'PASS'})
