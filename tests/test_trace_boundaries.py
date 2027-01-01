"""One invented timeline, two public readers and independent fixture pins."""
from fractions import Fraction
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
    "unknown": "aabb35e0258bbc7a1c4f9981cf72d8003fc67369b67f7b6abfc2c78fe3300fb9",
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

    def test_frame_completion_controls_first_token(self):
        graphic = KIT.parent / "docs" / "figures" / "frame-delay.svg"
        svg = ET.parse(graphic)
        for case, end, qualified in [("on_time", 400, 1), ("late", 401, 0)]:
            with self.subTest(case=case):
                # Only complete newline-delimited application frames are visible.
                for pieces in [[(398, b"8"), (end, b"\n")], [(end, b"8\n")]]:
                    reads = [(300, b"H"), (360, b"\n\n"), *pieces, (750, b"END\n")]
                    received = b""
                    for t, chunk in reads:
                        received += chunk
                        if b"\n" in received.partition(b"\n\n")[2]:
                            break
                    self.assertEqual((reads[0][0], t, reads[-1][0]), (300, end, 750))
                    window, = self.check(SERVICE, reply(t), case)["windows"]
                    self.assertEqual(window["qualified"], qualified)
                    mark = svg.find(f".//*[@id='{case}']")
                    self.assertEqual(int(mark.attrib["cx"]), (t - 398) * 126)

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
        for mark, ms in [("byte", 300), ("headers", 360), ("token", 400)]:
            point = root.find(f".//{{*}}circle[@id='{mark}']")
            self.assertEqual(int(point.get("cx")), 90 + ms * 3 // 5)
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

    def test_reportable_metrics(self):
        # Extra synthetic observations, outside both wire profiles. The client
        # sends at the scheduled due time and finishes parsing headers at 360 ms.
        guide = (KIT / "README.md").read_text(encoding="utf8")
        for label, byte, first, tokens, drop in [
            ("Complete", 300, 400, 2, False),
            ("No first-byte timestamp", None, 400, 2, False),
            ("No first-token timestamp", 300, None, 2, False),
            ("No output count", 300, 400, None, False),
            ("Recovery gap", 300, 400, 2, True),
            ("First token late", 300, 401, 2, False),
        ]:
            with self.subTest(label=label):
                raw = reply(first)
                window, = json.loads(raw)["windows"]
                contract = window["contract"]
                due = contract["roster"][0]["due"]
                self.assertEqual(due, 0)
                key = {400: "on_time", 401: "late", None: "unknown"}[first]
                service = self.check(SERVICE, raw, key)
                if first is None:
                    self.assertEqual(service["error"], "FORMAT")
                    self.assertNotIn("windows", service)
                    q = ttft = None
                else:
                    q = service["windows"][0]["qualified"]
                    ttft = first - due

                data = power(1250 if drop else None)
                fixture = json.loads(data)
                origin = fixture["origin_ns"]
                duration = contract["horizon"]
                self.assertEqual(fixture["stop_ns"] - origin, duration * 10**6)
                self.assertEqual(fixture["tail_ns"] - origin, window["rows"][0]["end"] * 10**6)
                self.assertEqual(fixture["device"], window["config"])
                meter = self.check(BOARD, data, "gap" if drop else "complete")
                mj = meter["gross_mj"]
                mean = per_token = per_answer = None
                if mj is not None:
                    mean = f"{float(Fraction(mj, duration)):.2f}"
                    if tokens:
                        per_token = f"{float(Fraction(mj, 1000 * tokens)):.2f}"
                    if q is not None:
                        per_answer = f"{float(Fraction(mj, 1000 * q)):.2f}" if q else "undefined"
                ttfb = None if byte is None else byte - due
                fields = (label, ttfb, ttft, mean, per_token, per_answer)
                row = " | ".join("\u2014" if v is None else str(v) for v in fields)
                self.assertIn("| " + row + " |", [line for line in guide.splitlines() if line.startswith("| ")])
