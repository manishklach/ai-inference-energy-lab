import tempfile
import unittest
from pathlib import Path

from tools.demo import demonstrate
from tools.audit_traffic import audit


class Demo(unittest.TestCase):
    def test_challenge_leaves_original_intact(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trial"
            result = demonstrate(path)
            self.assertEqual(result["scope"], "SYNTHETIC")
            self.assertEqual(
                (result["qualified"], result["late_only"], result["wrong_and_late"]),
                (3, 5, 1),
            )
            self.assertEqual(
                (result["gross_j"], result["idle_tail_j"], result["j_per_qualified"]),
                (180, 48, 60),
            )
            self.assertEqual(result["changed_copy"], "rejected by both verifiers")
            self.assertTrue(audit(path)["verified"])
            with self.assertRaises(FileExistsError):
                demonstrate(path)
