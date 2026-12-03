import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from backuppilot.worker import run
class WorkerTests(unittest.TestCase):
 def test_once(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t); (p/'src').mkdir()
   with patch('backuppilot.worker.load',return_value={'demo':{'source':str(p/'src'),'repo':str(p/'repo'),'interval':60}}),patch('backuppilot.worker.getpass.getpass',return_value='secret'),patch('backuppilot.worker.Engine') as e:
    run('restic','demo',True); e.return_value.backup.assert_called_once_with(str(p/'src'))
