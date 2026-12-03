import json, tempfile, unittest, sys
from pathlib import Path
from unittest.mock import patch
from backuppilot.activity import Activity
from backuppilot.webapp import State
from backuppilot import folders
from backuppilot.engine import Engine

class AutomationTests(unittest.TestCase):
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'profiles.json'; s=State({},p)
            s.activity.add(dict(action='backup',status='success',started=1,finished=2,password='never-store'))
            self.assertEqual(State({},p).history,[dict(action='backup',status='success',started=1,finished=2)])
            self.assertNotIn(b'never-store',(p.parent/'activity.sqlite3').read_bytes())
    def test_progress(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); src=p/'source';src.mkdir()
            e=Engine.__new__(Engine); e.exe=sys.executable;e.repo=p/'repo';e.password='test'
            import subprocess
            original=subprocess.Popen
            script="import json; print(json.dumps({'message_type':'status','percent_done':0.5,'files_done':1,'total_files':2})); print(json.dumps({'message_type':'summary','total_files_processed':2,'snapshot_id':'abc'}))"
            def fake(args,**kw): return original([sys.executable,'-c',script],**kw)
            seen=[]
            with patch('backuppilot.engine.subprocess.Popen',side_effect=fake): result=e.backup_progress(str(src),seen.append)
            self.assertEqual(seen[0]['percent_done'],0.5);self.assertEqual(seen[-1]['percent_done'],1.0);self.assertEqual(result['total_files_processed'],2)
    def test_picker(self):
        with patch('backuppilot.folders.subprocess.run') as r:
            r.return_value.returncode=0;r.return_value.stdout=json.dumps('C:/Test');self.assertEqual(folders.choose(),'C:/Test')
            r.return_value.stdout=json.dumps('');self.assertEqual(folders.choose(),'')
            r.return_value.returncode=1
            with self.assertRaises(ValueError):folders.choose()
