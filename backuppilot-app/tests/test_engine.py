import unittest,tempfile
from pathlib import Path
from backuppilot.engine import disjoint,local_path,Engine
class EngineTests(unittest.TestCase):
 def test_overlap(self):
  with tempfile.TemporaryDirectory() as t:
   with self.assertRaises(ValueError): disjoint(t,Path(t)/'child')
 def test_relative(self):
  with self.assertRaises(ValueError):local_path('relative')
 def test_missing(self):
  with self.assertRaises(ValueError):Engine('/missing/restic','/tmp/repo','pw')
