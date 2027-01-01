"""One invented timeline, two public readers and independent fixture pins."""
import json
import os
from pathlib import Path
import runpy
import subprocess
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

KIT = Path(__file__).resolve().parents[1] / "verification"
SERVICE = runpy.run_path(str(KIT / "reference.py"))["audit"]
BOARD = runpy.run_path(str(KIT / "board.py"))["audit"]
PINS = {
    "on_time": "42cad44fe0f9a65a852c5bd123095d76b10d45a3acd5d6078e7ca7d0da1d8fac",
    "late": "2330e4d49ccc3c45db4104b90383dc3fb9a428564162a2e44c4a4f0ed5e82333",
    "complete": "bbc9d9152fdcc8da5252f978eb7124069d10b51e44fa7bebd1225d4f554d947b",
    "gap": "b04bb6851747df5976c109d4cc679d59886c1b0aa7ef3b32eee4c4b8dd5b8e80",
}


def encode(record):
    return (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode()


def reply(first):
    contract = dict(task="plus-one/1", clock="origin-ms", scope="simulation",
                    meter="interval-mJ/1", ttft=400, deadline=800, horizon=1500,
                    roster=[dict(id="r", due=0, input=7)])
    row = dict(id="r", status="returned", admit=100, dispatch=250, first=first,
               end=750, answer=8)
    window = dict(config="demo", offset=0, contract=contract, rows=[row], energy=None)
    return encode(dict(profile="ev-open/1", op="single", windows=[window]))


def power(omit=None):
    origin = 10**9
    points = []
    for ms in range(0, 1501, 250):
        if ms == omit:
            continue
        t = origin + ms * 10**6
        points.append(dict(entry_ns=t-1, monotonic_ns=t, exit_ns=t+1,
                           power_mw=8000 if ms <= 750 else 4000, status=0))
    stop = origin + 1500 * 10**6
    meter = dict(uuid="demo", start_ns=origin, end_ns=stop,
                 start_mj=500, end_mj=10000, samples=points)
    return encode(dict(profile="ev-board/1", source="synthetic", scope="board",
                       clock="monotonic_ns", device="demo", origin_ns=origin,
                       stop_ns=stop, tail_ns=origin + 750 * 10**6, meter=meter))


class TraceBoundaries(unittest.TestCase):
    def check(self, reader, raw, case):
        pin = PINS[case]
        report = reader(raw, pin)
        env = "ENERGYEVAL_BOARD_BIN" if reader is BOARD else "ENERGYEVAL_OPEN_BIN"
        if binary := os.getenv(env):
            with TemporaryDirectory() as d:
                path = Path(d) / "record.json"
                path.write_bytes(raw)
                run = subprocess.run([binary, str(path), "--pin", pin],
                                     capture_output=True, timeout=10)
                self.assertEqual(run.returncode, int("error" in report))
                self.assertEqual(json.loads(run.stdout), report)
        return report

    def test_due_to_first_includes_waiting(self):
        for first, case, q in [(400, "on_time", 1), (401, "late", 0)]:
            with self.subTest(first=first):
                report = self.check(SERVICE, reply(first), case)
                window, = report["windows"]
                self.assertEqual((window["correct"], window["qualified"]), (1, q))
                self.assertIsNone(window["jqa"])

    def test_tail_inside_gross(self):
        result = self.check(BOARD, power(), "complete")
        self.assertEqual(result["status"], "CONSISTENT")
        self.assertEqual(result["gross_mj"], 9500)
        self.assertEqual(result["sampled_j"], ["19", "2"])
        self.assertEqual(result["tail_j"], ["7", "2"])
        self.assertEqual(result["calibration"], "UNASSESSED")

    def test_missing_tail_sample_has_its_own_trusted_pin(self):
        result = self.check(BOARD, power(omit=1250), "gap")
        self.assertEqual(result["integrity"], "MATCH")
        self.assertEqual((result["status"], result["reason"]), ("INELIGIBLE", "CADENCE"))
        self.assertIsNone(result["gross_mj"])
        self.assertNotIn("tail_j", result)

    def test_plotted_observations(self):
        chart = KIT.parent / "docs/figures/trace-boundaries.svg"
        root = ET.parse(chart).getroot()
        for lane, omit, baseline in [("complete", None, 311), ("gap", 1250, 409)]:
            points = root.findall(f".//{{*}}g[@id='{lane}']/{{*}}circle")
            plotted = [(int(x.get("cx")), int(x.get("cy"))) for x in points]
            record = json.loads(power(omit))
            # 900 px per 1,500 ms and 7 px per watt on both power strips.
            expected = [
                (90 + (s["monotonic_ns"] - record["origin_ns"]) * 3 // 5000000,
                 baseline - 7 * s["power_mw"] // 1000)
                for s in record["meter"]["samples"]
            ]
            self.assertEqual(plotted, expected)

    def test_changed_bytes_fail_before_cadence(self):
        result = self.check(BOARD, power(omit=1250), "complete")
        self.assertEqual((result["integrity"], result["error"]), ("FAIL", "PIN"))
        self.assertNotIn("status", result)
