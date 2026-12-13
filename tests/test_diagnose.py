import unittest
from pathlib import Path
from energybench.diagnose import diagnose

FIXTURE = Path(__file__).resolve().parents[1] / "examples/traffic"
PIN = "f64f0549d052f1355d1f03ddafc7af7a60beaccb9fbb4af9def6ba695c6ecd83"


class Diagnosis(unittest.TestCase):
    def test_accounting(self):
        r = diagnose(FIXTURE, PIN)
        self.assertEqual(
            r["outcomes"],
            dict(qualified=3, late_only=5, both=1, incorrect_only=0, incomplete=0),
        )
        self.assertEqual(r["scientific"], "SYNTHETIC")
        self.assertFalse(r["calibrated"])

    def test_pin(self):
        with self.assertRaises(ValueError):
            diagnose(FIXTURE, "0" * 64)
