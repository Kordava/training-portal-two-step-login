"""Verify training-portal-two-step-login through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('challenge lifecycle',
          [['start', 'trainee', 'notebook'],
           ['factor', '000000'],
           ['factor', '246810'],
           ['start', 'trainee', 'notebook'],
           ['start', 'trainee', 'wrong'],
           ['factor', '246810'],
           ['start', 'trainee', 'notebook'],
           ['factor', '246810']],
          [{'status': 'challenge', 'session': None},
           {'status': 'factor-rejected', 'session': None},
           {'status': 'no-challenge', 'session': None},
           {'status': 'challenge', 'session': None},
           {'status': 'credentials-rejected', 'session': None},
           {'status': 'no-challenge', 'session': None},
           {'status': 'challenge', 'session': None},
           {'status': 'authenticated', 'session': 'training-session'}],
          None)]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["training-portal-two-step-login", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)
