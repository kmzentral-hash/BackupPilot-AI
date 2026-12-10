import tempfile,unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from backuppilot.worker import run
class WorkerTests(unittest.TestCase):
 def test_once(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t); (p/'src').mkdir()
   output=StringIO()
   with patch('backuppilot.worker.load',return_value={'demo':{'source':str(p/'src'),'repo':str(p/'repo'),'interval':60}}),patch('backuppilot.worker.getpass.getpass',return_value='secret'),patch('backuppilot.worker.Engine') as e,redirect_stdout(output):
    e.return_value.backup_progress.side_effect=lambda source,callback:(callback({'percent_done':0.5,'files_done':1,'total_files':2,'bytes_done':1048576}) or {'snapshot_id':'abc'})
    run('restic','demo',True)
   e.return_value.backup_progress.assert_called_once()
   self.assertIn('50 %',output.getvalue())
