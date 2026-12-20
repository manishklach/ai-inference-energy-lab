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
