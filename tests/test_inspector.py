"""Replay the teaching report and fail closed on malformed imports."""

import runpy
import unittest
from pathlib import Path

demo = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "verification" / "inspector.py")
)


def integral(samples):
    return sum((b - a) * (x + y) / 2000 for (a, x), (b, y) in zip(samples, samples[1:]))


class Inspector(unittest.TestCase):
    def setUp(self):
        self.data = demo["fixture"]()

    def test_windows(self):
        for w in self.data["windows"]:
            self.assertAlmostEqual(integral(w["power"]), w["sampled_j"])
            self.assertAlmostEqual(integral(w["io"]), 18 if w["run"] == "short" else 24)
        rows = self.data["requests"]
        misses = [r for r in rows if r["outcome"] == "late"]
        self.assertEqual(len(misses), 4)
        for r in misses:
            ref = next(x for x in rows if x["id"] == r["id"] and x["run"] == "short")
            self.assertEqual(ref["outcome"], "qualified")
            self.assertEqual(ref["tokens"], r["tokens"])
            self.assertEqual(r["start_ms"] - ref["start_ms"], 70)
            self.assertEqual(r["finish_ms"] - ref["finish_ms"], 70)
            self.assertEqual(
                next(
                    x["finish_ms"]
                    for x in rows
                    if x["run"] == r["run"] and x["id"] == r["blocker"]
                ),
                r["start_ms"],
            )

    def test_guard(self):
        for bad in (
            {"tokens": float("nan")},
            {"raw": "unsupported"},
            {"finish_ms": -2},
            {"source": "unknown"},
            {"outcome": "qualified", "finish_ms": 151},
        ):
            trace = demo["fixture"]()
            trace["requests"][0].update(bad)
            with self.assertRaises(ValueError):
                demo["render"](trace)
        self.data["requests"].append(self.data["requests"][0])
        with self.assertRaises(ValueError):
            demo["render"](self.data)

    def test_encoding(self):
        self.data["requests"][0]["family"] = "</script><script>alert(1)</script>"
        html = demo["render"](self.data)
        self.assertNotIn("REPORT_PAYLOAD", html)
        self.assertNotIn("<script>alert", html)
        self.assertIn("default-src 'none'", html)

    def test_missing(self):
        self.data.pop("windows")
        demo["render"](self.data)
        self.data["windows"] = [dict(run="absent", domain="board", status="none")]
        with self.assertRaises(ValueError):
            demo["render"](self.data)
