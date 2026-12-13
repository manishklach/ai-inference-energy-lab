"""Verify source-distribution examples without importing from the checkout."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ReleaseEvidence(unittest.TestCase):
    def test_independent_audit_from_outside_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "copy"
            shutil.copytree(ROOT / "examples/traffic", bundle)
            command = [sys.executable, "-I", str(ROOT / "tools/audit_traffic.py"), "copy"]

            def audit():
                return subprocess.run(command, cwd=tmp, capture_output=True, text=True)

            good = audit()
            self.assertEqual(good.returncode, 0, good.stderr)
            self.assertEqual(json.loads(good.stdout), dict(
                verified=True, synthetic=True, qualified=3, j_per_qualified=60.0
            ))
            trace = bundle / "trace.json"
            trace.write_bytes(trace.read_bytes() + b" ")
            self.assertNotEqual(audit().returncode, 0)
            trace.unlink()
            self.assertNotEqual(audit().returncode, 0)
