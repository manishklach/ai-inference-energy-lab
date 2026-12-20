"""Independent arithmetic for the public synthetic traffic example."""

from pathlib import Path
import runpy
import unittest

ROOT = Path(__file__).resolve().parents[1]
demo = runpy.run_path(str(ROOT / "verification/neighbors.py"))
simulate = demo["simulate"]


class PeerCost(unittest.TestCase):
    def test_sweep(self):
        for delta in range(61):
            for extra in (False, True):
                run = simulate(extra, delta)
                a, b, c = run["requests"]
                wait = max(0, (75 if extra else 5) - delta)
                self.assertEqual([b["wait_ms"], c["wait_ms"]], [wait, wait])
                self.assertEqual(
                    [r["qualified"] for r in (a, b, c)], [extra, wait <= 50, wait <= 60]
                )
                self.assertEqual(
                    run["qualified"],
                    (1 + (delta >= 15) + (delta >= 25)) if extra else 2,
                )
                self.assertAlmostEqual(run["qualified_per_s"] * 0.24, run["qualified"])
                for key, field in [
                    ("USD", "usd"),
                    ("J", "joules"),
                    ("MB", "host_to_device_MB"),
                ]:
                    self.assertAlmostEqual(
                        run["per_qualified"][key] * run["qualified"], run[field]
                    )

    def test_matched_offers(self):
        def offers(extra):
            return [
                (r["id"], r["arrival_ms"], r["first_due_ms"], r["due_ms"])
                for r in simulate(extra)["requests"]
            ]

        self.assertEqual(offers(True), offers(False))
        self.assertEqual(
            simulate(False)["per_qualified"], dict(J=12, USD=0.006, MB=4.5)
        )
        self.assertEqual(
            simulate(True, 25)["per_qualified"], dict(J=10, USD=0.006, MB=4)
        )

    def test_inputs(self):
        for invalid in [-1, 61, False, 0.5]:
            with self.assertRaises(ValueError):
                simulate(True, invalid)

    def test_chart(self):
        self.assertEqual(
            demo["figure"](),
            (ROOT / "docs/neighbor-cost.svg").read_text(encoding="utf8"),
        )
