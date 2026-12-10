import json
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest.mock import patch

import bootstrap


class BootstrapTests(unittest.TestCase):
    def test_check_aliases_only_scan(self):
        for alias in ('--check', '--check-only'):
            for restic, expected in ((None, 1), ('fixture-restic', 0)):
                with (self.subTest(alias=alias, restic=restic),
                      patch('sys.argv', ['bootstrap.py', alias]),
                      patch('bootstrap.scan', return_value={'restic': restic, 'winget': True, 'disk_free': 2**30}) as scan,
                      patch('builtins.input') as prompt,
                      patch('subprocess.run') as child,
                      patch('backuppilot.webapp.serve') as serve,
                      redirect_stdout(StringIO()) as stdout,
                      self.assertRaises(SystemExit) as result):
                    bootstrap.main()
                self.assertEqual(result.exception.code, expected)
                self.assertEqual(json.loads(stdout.getvalue())['restic'], restic)
                scan.assert_called_once_with()
                prompt.assert_not_called()
                child.assert_not_called()
                serve.assert_not_called()

    def test_check_rejects_other_actions_without_running_them(self):
        for args in (['--check-only', '--self-test'], ['--check', '--archive'],
                     ['--check-only', '--worker', 'Beispiel'], ['--chec'], ['--unbekannt']):
            with (self.subTest(args=args), patch('sys.argv', ['bootstrap.py', *args]),
                  patch('bootstrap.scan') as scan, redirect_stderr(StringIO()),
                  self.assertRaises(SystemExit) as result):
                bootstrap.main()
            self.assertEqual(result.exception.code, 2)
            scan.assert_not_called()

    def test_no_browser_keeps_dashboard_server(self):
        scanned={'restic': 'fixture-restic', 'disk_free': 2**30}
        with (patch('sys.argv', ['bootstrap.py', '--no-browser']), patch.dict(os.environ),
              patch('bootstrap.scan', return_value=scanned), redirect_stdout(StringIO()),
              patch('backuppilot.webapp.serve') as serve):
            bootstrap.main()
        serve.assert_called_once_with(scanned, open_browser=False)
