import json, os, runpy, subprocess, tempfile, unittest
from hashlib import sha256
from pathlib import Path

mod = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "verification/recovery.py")
)
pins, example, work, encode, join = [
    mod[n] for n in ("PINS", "example", "work", "encode", "join")
]


class Recovery(unittest.TestCase):
    def compare(self, raw, pin):
        report = mod["board"]["audit"](raw, pin)
        if binary := os.getenv("ENERGYEVAL_BOARD_BIN"):
            with tempfile.TemporaryDirectory() as d:
                p = Path(d) / "board.json"
                p.write_bytes(raw)
                run = subprocess.run(
                    [binary, str(p), "--pin", pin], capture_output=True, timeout=10
                )
                self.assertEqual(run.returncode, int("error" in report))
                self.assertEqual(json.loads(run.stdout), report)
        return report

    def test_reversal(self):
        for name, expected in [
            ("A", (40, 49, 89, 2, 44.5)),
            ("B", (48, 17, 65, 2, 32.5)),
        ]:
            raw = encode(example(name))
            self.assertEqual(self.compare(raw, pins[name])["reason"], "OK")
            row = join(raw, pins[name], work(name))
            self.assertEqual(
                tuple(row[k] for k in ("early", "tail", "gross", "qualified", "jqa")),
                expected,
            )
            self.assertEqual(row["service"], "PASS")

    def test_pin(self):
        self.assertIn("error", self.compare(encode(example("A")) + b" ", pins["A"]))

    def test_meter(self):
        for reason in ("MISSING", "COVERAGE", "DISAGREEMENT"):
            data = example("A")
            if reason == "MISSING":
                data["meter"] = None
            if reason == "COVERAGE":
                data["meter"]["samples"] = data["meter"]["samples"][2:]
            if reason == "DISAGREEMENT":
                data["meter"]["end_mj"] += 30000
            raw = encode(data)
            pin = sha256(
                raw
            ).hexdigest()  # Intentionally changed fixture isolates meter logic.
            self.assertEqual(self.compare(raw, pin)["reason"], reason)
            with self.assertRaisesRegex(ValueError, reason):
                join(raw, pin, work("A"))

    def test_zero(self):
        w = work("B")
        for q in w["rows"]:
            q["answer"] = 99
        row = join(encode(example("B")), pins["B"], w)
        self.assertIsNone(row["jqa"])
        self.assertEqual(row["service"], "FAIL")

    def test_join(self):
        raw = encode(example("A"))
        for field in ("energy", "horizon", "device", "last"):
            w = work("A")
            if field == "energy":
                w["energy"] = []
            if field == "horizon":
                w["contract"]["horizon"] += 1
            if field == "device":
                w["config"] = "B"
            if field == "last":
                w["rows"][-1]["end"] -= 1
            with self.assertRaisesRegex(
                ValueError,
                "duplicate energy" if field == "energy" else "unmatched boundaries",
            ):
                join(raw, pins["A"], w)
