"""Same offline vectors run against Python and optionally a local native reader."""

from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import subprocess
from tempfile import TemporaryDirectory
import unittest

from energybench.verify import screen_window

ROOT = Path(__file__).resolve().parents[1] / "verification"
reader = runpy.run_path(str(ROOT / "board.py"))
PIN = "7fd1bd68cb1660b08d4d584a7f3d1926b1d53722a6bf7896fffe625cc430aff7"
EXAMPLE = (ROOT / "board-example.json").read_bytes()


class Board(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(EXAMPLE)
        self.meter = self.record["meter"]
        self.points = self.meter["samples"]

    def compare(self, raw, pin):
        report = reader["audit"](raw, pin)
        if binary := os.getenv("ENERGYEVAL_BOARD_BIN"):
            with TemporaryDirectory() as directory:
                path = Path(directory) / "record.json"
                path.write_bytes(raw)
                run = subprocess.run(
                    [binary, str(path), "--pin", pin], capture_output=True, timeout=10
                )
                self.assertEqual(run.returncode, int("error" in report), run.stderr)
                self.assertEqual(
                    json.dumps(json.loads(run.stdout), sort_keys=True),
                    json.dumps(report, sort_keys=True),
                )
        return report

    def verify(self, reason):
        d = self.record
        raw = json.dumps(d).encode()
        r = self.compare(raw, sha256(raw).hexdigest())
        self.assertEqual(r["reason"], reason)
        legacy = screen_window(
            d["meter"],
            d["device"],
            d["origin_ns"],
            d["stop_ns"],
            d["tail_ns"],
            hardware=True,
        )
        self.assertEqual(r["status"], legacy["status"])
        self.assertEqual(r["calibration"], "UNASSESSED")
        if reason != "OK":
            self.assertIsNone(r["gross_mj"])
        else:
            self.assertEqual(r["gross_mj"] / 1000, legacy["joules"])
            for field, old in [
                ("sampled_j", "integrated_j"),
                ("tail_j", "tail_integral_j"),
            ]:
                self.assertAlmostEqual(
                    float(Fraction(*map(int, r[field]))), legacy[old], places=8
                )
        return r

    def test_interpolated_ramp(self):
        r = self.compare(EXAMPLE, PIN)
        self.assertEqual(r["source"], "synthetic")
        self.assertEqual(r["sampled_j"], ["4", "1"])
        self.assertEqual(r["tail_j"], ["23", "20"])
        self.assertEqual(r["gross_mj"], 4000)
        self.assertEqual(r["absolute_relative_error"], ["0", "1"])
        self.verify("OK")
        for point in self.points:
            point["power_mw"] = 20000 - point["power_mw"]
        self.assertEqual(self.verify("OK")["tail_j"], ["17", "20"])

    def test_between_samples(self):
        """Retain the original endpoints, tail and counter. Change one midpoint."""
        self.assertEqual(self.verify("OK")["sampled_j"], ["4", "1"])
        t = self.record["origin_ns"] + 200_000_000
        self.points.insert(2, dict(entry_ns=t - 1, monotonic_ns=t, exit_ns=t + 2, status=0))
        for power_mw, reason in [
            (10_000, "OK"),
            (14_000, "OK"),
            (14_001, "DISAGREEMENT"),
            (15_000, "DISAGREEMENT"),
        ]:
            with self.subTest(power_mw=power_mw):
                self.points[2]["power_mw"] = power_mw
                result = self.verify(reason)
                # Extra triangle = (0.2 s / 2) * (midpoint W - 10 W).
                extra = Fraction(power_mw - 10_000, 10_000)
                self.assertEqual(Fraction(*map(int, result["sampled_j"])), 4 + extra)
                self.assertEqual(Fraction(*map(int, result["absolute_relative_error"])), extra / 4)
                self.assertEqual(result["tail_j"], ["23", "20"])
                self.assertEqual(result["counter_mj"], 4000)

    def test_inclusive_agreement(self):
        for mw, reason in [
            (9000, "OK"),
            (11000, "OK"),
            (8999, "DISAGREEMENT"),
            (11001, "DISAGREEMENT"),
        ]:
            for point in self.points:
                point["power_mw"] = mw
            r = self.verify(reason)
            self.assertEqual(r["counter_mj"], 4000)
            self.assertEqual(
                Fraction(*map(int, r["absolute_relative_error"])),
                Fraction(abs(mw - 10000), 10000),
            )

    def test_boundaries(self):
        self.record["origin_ns"] += 8000000
        self.verify("OK")
        self.record["origin_ns"] += 1
        self.verify("BOUNDARY")
        self.record["origin_ns"] = self.meter["start_ns"] - 1
        self.verify("BOUNDARY")

    def test_gap_limit(self):
        for p in self.points:
            p["power_mw"] = 10000
        for delta, reason in ((50000000, "OK"), (1, "CADENCE")):
            for k in ("entry_ns", "monotonic_ns", "exit_ns"):
                self.points[2][k] += delta
            self.verify(reason)
        self.points.insert(1, deepcopy(self.points[0]))
        self.verify("CADENCE")

    def test_meter_absence_and_resets(self):
        self.meter["uuid"] = "different"
        self.verify("IDENTITY")
        self.meter["uuid"] = "example"
        self.meter["end_mj"] = self.meter["start_mj"]
        self.verify("COUNTER")
        self.meter["end_mj"] -= 1
        self.verify("COUNTER")
        self.record["meter"] = None
        self.verify("MISSING")

    def test_coverage(self):
        last = self.points.pop()
        self.verify("COVERAGE")
        self.points.append(last)
        self.points.pop(1)
        self.verify("COVERAGE")

    def test_sensor_error(self):
        self.points[0]["exit_ns"] += 1
        self.verify("READ_BOUNDS")
        self.points[0].update(status=1, power_mw=None)
        self.verify("SAMPLE")

    def test_hostile(self):
        self.assertEqual(self.compare(EXAMPLE + b" ", PIN)["error"], "PIN")
        for raw, reason in [
            (EXAMPLE.replace(b'"board"', b'"facility"'), "CONTRACT"),
            (EXAMPLE.replace(b"7000", b"true"), "FORMAT"),
            (EXAMPLE.replace(b"7000", b"1.0"), "FORMAT"),
            (EXAMPLE.replace(b"7000", b"9223372036854775808"), "FORMAT"),
            (EXAMPLE.replace(b'"status": 0', b'"status": 0,"status": 1'), "KEY"),
        ]:
            self.assertEqual(
                self.compare(raw, sha256(raw).hexdigest())["error"], reason
            )

    def test_large_times_and_fractional_edges(self):
        shift = 2**63 - 1 - self.points[-1]["exit_ns"]
        for obj in [self.record, self.meter, *self.points]:
            for key in obj:
                if key.endswith("_ns"):
                    obj[key] += shift
        self.verify("OK")
        self.record["tail_ns"] += 17
        self.points[1]["power_mw"] += 1
        self.verify("OK")

    def test_pinned_serial_projection(self):
        from energybench.traffic import Fixture, SyntheticMeter, Virtual, run
        from energybench.protocol import freeze, encode, sha
        from energybench.verify import evaluate
        from tools.extract_board import extract

        plan = freeze("bursts")
        clock = Virtual()
        trace = run(plan, Fixture(clock, plan), clock, SyntheticMeter(clock))
        for s in trace["meter"]["samples"]:
            s.update(entry_ns=s["monotonic_ns"], exit_ns=s["monotonic_ns"])
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            report = evaluate(plan, trace)
            files = {"plan": plan, "trace": trace, "report": report}
            for name, value in files.items():
                (folder / (name + ".json")).write_bytes(encode(value))
            manifest = encode({k: sha(encode(v)) for k, v in files.items()})
            (folder / "manifest.json").write_bytes(manifest)
            pin = sha(manifest)
            raw = extract(folder, pin, "synthetic")
            result = self.compare(raw, sha(raw))
            self.assertEqual(result["gross_mj"], 180000)
            self.assertEqual(result["tail_j"], ["48", "1"])
            self.assertEqual(report["service"], "FAIL")
            with self.assertRaises(ValueError):
                extract(folder, pin, "physical")
            (folder / "trace.json").write_bytes(b"{}")
            with self.assertRaises(ValueError):
                extract(folder, pin, "synthetic")
