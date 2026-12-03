import json,tempfile,unittest,os
from pathlib import Path
from unittest.mock import patch,Mock
from backuppilot.engine import Engine, snapshot_path
from backuppilot.selftest import run
class RestoreTests(unittest.TestCase):
 def test_subtree(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t); exe=p/'restic';exe.touch(); source=p/'src';source.mkdir(); e=Engine(str(exe),str(p/'repo'),'secret')
   expected = ('/' + source.drive[0].upper() + '/' + '/'.join(source.parts[1:])) if os.name == 'nt' else source.as_posix()
   with patch.object(e,'run',side_effect=[json.dumps({'type':'dir','path':expected}),'ok']) as call:
    self.assertEqual(e.restore('abcdef12',str(p/'target'),str(source)),'ok')
    call.assert_called_with('restore','abcdef12:'+expected,'--target',str(p/'target'))
 def test_missing_subtree(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t); exe=p/'restic';exe.touch();e=Engine(str(exe),str(p/'repo'),'secret')
   with patch.object(e,'run',return_value='') as call:
    with self.assertRaises(ValueError):e.restore('abcdef12',str(p/'target'),str(p/'src'))
    self.assertEqual(call.call_count,1)
 def test_cleanup_error_preserves_primary(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'fixture';p.mkdir()
   with patch('backuppilot.selftest.tempfile.mkdtemp',return_value=str(p)),patch('backuppilot.selftest.Engine',side_effect=RuntimeError('primary')),patch('backuppilot.selftest.shutil.rmtree',side_effect=PermissionError('cleanup')):
    r=run('restic');self.assertEqual(r['error'],'primary');self.assertEqual(r['status'],'FAIL');self.assertIn('cleanup',r['cleanup_error'])

 def test_windows_path(self):
  self.assertEqual(snapshot_path(r'c:\Users\Test User\synthetic',True),'/C/Users/Test User/synthetic')
 def test_posix_path(self):
  self.assertEqual(snapshot_path('/tmp/synthetic',False),'/tmp/synthetic')
 def test_windows_root(self):
  self.assertEqual(snapshot_path('D:\\',True),'/D')
 def test_relative_snapshot_path(self):
  with self.assertRaises(ValueError): snapshot_path('relative',True)
