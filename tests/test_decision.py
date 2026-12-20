import unittest, runpy, subprocess, sys, hashlib, tempfile, json
from pathlib import Path

file = Path(__file__).resolve().parents[1] / "verification/decision.py"
api = runpy.run_path(str(file))
analyze, example = api["analyze"], api["example"]


class TestDecision(unittest.TestCase):
    def test_tradeoff(self):
        r = analyze(example())
        self.assertEqual(r["gates"], ["NOISE", "PEER"])
        self.assertEqual(r["delta_ms"], {"early": -70, "peer": 75})
        self.assertEqual(r["A"]["modeled_cents"], r["B"]["modeled_cents"])
        self.assertIsNone(r["invoice_savings"])

    def test_bad(self):
        for field in [
            "id",
            "first",
            "due",
            "extra",
            "energy",
            "profile",
            "unit",
            "billing",
        ]:
            x = example()
            s = x["B"]
            w = s["service"]["windows"][0]
            if field == "billing":
                x["seconds"] = "60"
            if field == "id":
                w["rows"][1]["id"] = "early"
            if field == "first":
                w["rows"][0]["first"] = 0
            if field == "due":
                w["contract"]["roster"][0]["input"] = 0
            if field == "extra":
                x["secret"] = "never emit"
            if field == "energy":
                w["energy"][0]["mj"] += 1
            if field == "profile":
                s["service"]["profile"] = "other"
            if field == "unit":
                s["board"]["clock"] = "seconds"
            with self.assertRaises(ValueError):
                analyze(x)

    def test_missing(self):
        x = example()
        x["A"]["board"]["meter"] = None
        self.assertIsNone(analyze(x)["A"]["jqa"])
        x = example()
        x["A"]["board"]["meter"]["samples"].pop()
        self.assertIn("METER", analyze(x)["gates"])

    def test_late_zero(self):
        x = example()
        for k in "AB":
            x[k]["service"]["windows"][0]["contract"]["ttft"] = 1
        r = analyze(x)
        self.assertEqual(r["A"]["deadline_misses"], 2)
        self.assertIsNone(r["A"]["modeled_cents_per_qualified"])

    def test_tick(self):
        x = example()
        x["B"]["service"]["windows"][0]["rows"][1]["end"] = 500
        x["B"]["board"]["tail_ns"] = 500000000
        for delta, expected in [(1000, "WITHHOLD"), (999, "COMPARABLE")]:
            x["controls_mj"] = [[1, 1 + delta], [1, 1]]
            self.assertEqual(analyze(x)["status"], expected)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "trace.json"
            for raw, code in [
                (json.dumps(example()).encode(), 2),
                (b'{"a":2,"a":1}', 1),
            ]:
                p.write_bytes(raw)
                for pin, expected in [
                    (hashlib.sha256(raw).hexdigest(), code),
                    ("0" * 64, 1),
                ]:
                    self.assertEqual(
                        subprocess.run(
                            [sys.executable, "-I", file, "--file", p, "--pin", pin],
                            capture_output=True,
                        ).returncode,
                        expected,
                    )

    def test_median_bound(self):
        def screen(xs, independent=True, bias=2):
            return api["credible_effect"](
                xs,
                [-3, 1],
                independent=independent,
                bounds=dict(
                    resolution=1, bias=bias, observer=1, boundary=2, integration=1
                ),
                practical=4,
            )

        self.assertEqual(screen([12] * 6)["median_interval_ticks"], [5, 19])
        self.assertEqual(screen([12] * 6)["verdict"], "LOWER")
        self.assertEqual(screen([-12] * 6)["verdict"], "HIGHER")
        self.assertEqual(screen([12] * 6)["minimum_observed_ticks"], 12)
        for case in [
            screen([11] * 6),
            screen([12] * 5),
            screen([12] * 6, False),
            screen([12] * 6, bias=None),
            screen([0] + [12] * 5),
        ]:
            self.assertEqual(case["verdict"], "WITHHOLD")
        self.assertEqual(screen([12] * 9)["order"], 2)
        with self.assertRaises(ValueError):
            screen([True] * 6)
        with self.assertRaises(ValueError):
            screen([12] * 6, bias=-1)
        self.assertEqual(analyze(example())["credibility_mj"]["verdict"], "WITHHOLD")


class MathematicalEvidence(unittest.TestCase):
    def test_horizon(self):
        r = api["verify_math"]()
        self.assertEqual(r["common_horizon"]["j_per_qualified"], "201/20")
        self.assertEqual(r["million_offered"]["j_per_qualified"], "21/2")
        self.assertIsNone(r["invoice"])
        self.assertEqual(
            subprocess.run(
                [sys.executable, "-I", file, "math"], capture_output=True
            ).returncode,
            0,
        )

    def test_traffic_does_not_guarantee_savings(self):
        cost = api["locality"]
        self.assertEqual(cost(1000, 2000, 10, 2, 3000), 3000)
        self.assertIsNone(cost(1000, 2000, None, 2, 3000))
        self.assertLess(cost(1000, 2000, 10, 2, 7000), 0)

    def test_boundaries(self):
        audit = api["ledger"]
        node = frozenset(["cpu", "gpu"])
        gpu = frozenset(["gpu"])
        a = (node, 0, 10, 500)
        self.assertIsNone(audit([a], 0, [])["j_per_qualified"])
        for invalid in [
            (gpu, 3, 4, 10),
            (node, 9, 12, 100),
            (gpu, 0, 1, 0),
            (gpu, 1, 1, 20),
        ]:
            with self.assertRaises(ValueError):
                audit([a, invalid], 1, [])
        with self.assertRaises(ValueError):
            audit([a], 1, [("memory", "gpu", 5, 11)])
        events = [("memory", "gpu", 5, 11), ("kernel", "gpu", 5, 10)]
        result = audit([a, (gpu, 10, 12, 100)], 1, events)
        self.assertEqual(result["gross_mj"], 600)
        self.assertIsNone(result["links"]["memory"]["component_mj"])
        self.assertEqual(result["links"]["memory"]["regions"], [0, 1])
