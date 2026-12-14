import json
import tempfile
import unittest
from pathlib import Path

from tools.demo import demonstrate
from tools.audit_traffic import audit, check_fixture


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
            self.assertEqual(result["workload"]["arrivals_ms"], [0] * 3 + [6000] * 3 + [12000] * 3)
            self.assertEqual(result["workload"]["first_token_ms"], 500)
            self.assertEqual(result["workload"]["completion_ms"], 1000)
            self.assertEqual((result["task"], result["service"]), ("FAIL", "FAIL"))
            self.assertTrue(audit(path)["verified"])
            with self.assertRaises(FileExistsError):
                demonstrate(path)

    def test_reconstruction_rejects_false_claims_even_without_digest_check(self):
        root = Path(__file__).resolve().parents[1] / "examples" / "traffic"
        plan, trace, report = [
            json.loads((root / (name + ".json")).read_bytes())
            for name in ("plan", "trace", "report")
        ]
        for field, value in (
            ("service", "PASS"), ("correctness", "PASS"), ("calibrated", True),
            ("attempted", 8), ("domain", "board_sensor"), ("scientific", "PASS"),
            ("measurement", dict(report["measurement"], tail_integral_j=0)),
            ("requests", [dict(report["requests"][0], qualified=False)]
             + report["requests"][1:]),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                check_fixture(plan, trace, {**report, field: value})
