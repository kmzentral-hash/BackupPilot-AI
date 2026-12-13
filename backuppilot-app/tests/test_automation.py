import json, tempfile, unittest, sys, queue, time
from pathlib import Path
from unittest.mock import patch, Mock
from backuppilot.activity import Activity
from backuppilot.webapp import State
from backuppilot import folders
from backuppilot.engine import Engine
from backuppilot.__main__ import App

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
    def test_desktop_backup_uses_and_displays_restic_progress(self):
        app=App.__new__(App);app.busy=False;app.events=queue.Queue();app.buttons=[];app.status=Mock()
        progress={'percent_done':0.5,'files_done':1,'total_files':2,'bytes_done':1048576}
        with patch('backuppilot.__main__.Engine') as engine:
            engine.return_value.backup_progress.side_effect=lambda source,callback:(callback(progress) or {'snapshot_id':'abc'})
            app.start('backup',{'exe':'restic','repo':'repo','password':'secret','source':'source'})
            update=app.events.get(timeout=1)
            result=app.events.get(timeout=1)
        engine.return_value.backup_progress.assert_called_once()
        self.assertEqual(update,('progress',progress))
        self.assertEqual(result[0],'result')
        app.busy=True;app.action='backup';app.started=time.monotonic();app.log=Mock();app.schedule=None;app.root=Mock()
        app.events.put(update)
        app.poll()
        self.assertEqual(app.status.set.call_args.args[0],'Backup läuft … 50 % · 1/2 Dateien · 1 MiB')
    def test_picker(self):
        with patch('backuppilot.folders.subprocess.run') as r:
            r.return_value.returncode=0;r.return_value.stdout=json.dumps('C:/Test');self.assertEqual(folders.choose(),'C:/Test')
            r.return_value.stdout=json.dumps('');self.assertEqual(folders.choose(),'')
            r.return_value.returncode=1
            with self.assertRaises(ValueError):folders.choose()
