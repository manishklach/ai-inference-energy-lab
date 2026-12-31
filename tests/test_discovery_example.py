"""Check the public release exercise against independently computed outcomes."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from xml.etree import ElementTree

from tools.discovery_example import investigate, trial


ROOT = Path(__file__).resolve().parents[1]
ANSWER = '{"count":12}'


class DiscoveryExample(unittest.TestCase):
    def test_walkthrough_and_figure(self):
        rows = json.loads(subprocess.check_output(
            [sys.executable, "-B", str(ROOT / "tools/discovery_example.py")], cwd=ROOT))
        expected = ["REJECT", "ABSTAIN", "REPLICATE"]
        self.assertEqual([r["decision"] for r in rows], expected)
        self.assertEqual([r["candidate"]["window_j"] for r in rows], [14, None, 14])
        self.assertIsNone(rows[0]["comparison"]["candidate"]["j_per_qualified"])
        self.assertNotIn("comparison", rows[1])
        self.assertEqual(rows[2]["comparison"]["candidate"]["j_per_qualified"], 14)
        figure = ElementTree.parse(ROOT / "docs/figures/answer-gates.svg")
        labels = [t.text for t in figure.iter("{http://www.w3.org/2000/svg}text")]
        self.assertEqual([s for s in labels if s in expected], expected)
        self.assertEqual(labels.count("14 J"), 2)
        self.assertEqual(labels.count("Unknown"), 1)
        for row in rows:
            self.assertEqual(row["source"], "synthetic")
            self.assertFalse(row["deployment"])
            self.assertEqual(row["physical_accuracy"], "unknown")
            self.assertEqual(row["baseline"]["window_j"], 20)

    def test_failure_survives_simultaneous_coverage_loss(self):
        for bad in ('{"count":"12"}', '{"count":12,"count":12}', '{"count":12.0}',
                    '{"count":11}', '{}'):
            for coverage in (True, False):
                self.assertEqual(investigate(trial(bad, 7, coverage))["decision"], "REJECT")

    def test_only_strict_improvement_merits_replication(self):
        for watts in (1, 9, 10, 11, 50):
            outcome = investigate(trial(ANSWER, watts))
            self.assertEqual(outcome["decision"], "REPLICATE" if watts < 10 else "NO_GAIN")
            self.assertEqual(outcome["candidate"]["window_j"], 2 * watts)

    def test_invalid_or_fractional_input_never_truncated(self):
        for w in (True, 0, -1, 7.5, None, float("nan")):
            with self.assertRaises(ValueError):
                trial(ANSWER, w)
        with self.assertRaises(ValueError):
            investigate(dict(accepted=True, window_j=14.5))
        with self.assertRaises(ValueError):
            trial(ANSWER, 7, "unknown")
