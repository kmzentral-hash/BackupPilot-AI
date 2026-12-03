import unittest,tempfile,subprocess
from pathlib import Path
from unittest.mock import patch
from backuppilot.final_review import final_review,license_kind
from backuppilot.release_gate import find_gitleaks

class FinalTests(unittest.TestCase):
 def test_report(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t).resolve(); (root/'backuppilot-app').mkdir(); (root/'README.md').write_text('sample'); (root/'LICENSE').write_text('Apache License Version 2.0'); (root/'backuppilot-app/LICENSE').write_text('MIT License Permission is hereby granted')
   with patch('backuppilot.final_review.review',return_value={'status':'READY_FOR_MANUAL_REVIEW','candidate_files':['README.md']}),patch('backuppilot.final_review.git',return_value=b'123@example.invalid'):
    r=final_review(root); self.assertEqual(r['status'],'MANUAL_APPROVAL_PENDING'); self.assertFalse(r['published']); self.assertFalse(r['future_commit_email_noreply']); self.assertNotIn('example.invalid',str(r)); self.assertEqual(len(r['candidate_sha256']['README.md']),64); self.assertEqual(r['licenses']['root'],'APACHE-2.0_TEXT_DETECTED')
 def test_missing_license(self):
  with tempfile.TemporaryDirectory() as t:self.assertEqual(license_kind(Path(t)/'LICENSE'),'MISSING_OR_LINK')
 def test_scanner_path(self):
  with patch('backuppilot.release_gate.shutil.which',return_value='gitleaks'):self.assertEqual(find_gitleaks(),'gitleaks')
