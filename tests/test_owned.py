import datetime, hashlib, json, runpy, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from copy import deepcopy

ROOT = Path(__file__).resolve().parents[1]
C = runpy.run_path(str(ROOT / "tools/collect_owned.py"))
R = runpy.run_path(str(ROOT / "tools/robust.py"))
V = C["V"]
wire, sha = C["wire"], C["sha"]
PIN = "41b89b444b4af25f290ae9516e08d538d2ef52fd73047d77f40d9d9ae753f476"


class Bundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        t = tempfile.TemporaryDirectory()
        cls.addClassCleanup(t.cleanup)
        cls.root = Path(t.name)
        d = cls.root / "private"
        cls.out = cls.root / "preview"
        with patch("socket.socket.connect", side_effect=AssertionError):
            cls.pin = C["finalize"](d, C["capture"](d), cls.out)
        cls.s, cls.b = [
            json.loads((cls.out / k).read_bytes())
            for k in ["service.json", "board.json"]
        ]

    def test_exact(self):
        self.assertEqual(self.pin, PIN)
        r = V["replay"](self.out, PIN, 400)
        self.assertEqual(
            (r["qualified"], r["ratio_j"], r["board"]["tail_j"]),
            (9, ["9001", "45"], ["160", "1"]),
        )
        r = V["replay"](self.out, PIN, 399)
        self.assertEqual(
            (r["qualified"], r["service"], r["ratio_j"]), (0, "FAIL", None)
        )
        with self.assertRaises(ValueError):
            V["replay"](self.out, "a" * 64)

    def test_semantics(self):
        for change in [
            lambda s: s.update(profile="owned/1"),
            lambda s: s.update(stop=s["stop"] - 1),
            lambda s: s["rows"].pop(),
            lambda s: s["rows"][1].update(logical=0),
            lambda s: s["rows"][0].update(retry=1),
            lambda s: s["rows"][0].update(input="b" * 64),
            lambda s: s["rows"][0].update(correct=False),
            lambda s: s.update(device="sim-123456789abcdef0"),
            lambda s: s.update(extra="field"),
            lambda s: s["rows"][0].update(dispatch=1),
            lambda s: s.update(cleanup="pending"),
        ]:
            z = deepcopy(self.s)
            change(z)
            with self.assertRaises(ValueError):
                V["compute"](z, self.b)

    def test_invalid_energy_keeps_service(self):
        for change in [
            lambda m: m.update(end_mj=0),
            lambda m: m["samples"].pop(),
            lambda m: m["samples"].__delitem__(slice(10, 30)),
            lambda m: m["samples"][3].update(power_mw=0),
            lambda m: m["samples"][4].update(monotonic_ns=1),
            lambda m: m.update(end_mj=100),
        ]:
            b = deepcopy(self.b)
            change(b["meter"])
            r = V["compute"](self.s, b)
            self.assertEqual(
                (r["qualified"], r["ratio_j"], r["verdict"]), (9, None, "ABSTAIN")
            )

    def test_repin(self):
        import shutil

        d = self.root / "changed"
        shutil.copytree(self.out, d)
        f = d / "manifest.json"
        for name in ["service.json", "board.json", "owned.json"]:
            raw = (d / name).read_bytes()
            obj = json.loads(raw)
            if name == "service.json":
                obj["rows"][0]["tokens"][0][1] += 1
            elif name == "board.json":
                obj["meter"]["samples"][1]["power_mw"] += 10
            else:
                obj["requests"][0]["prompt"] = "different"
            (d / name).write_bytes(wire(obj))
            manifest = wire({k: sha((d / k).read_bytes()) for k in V["FILES"]})
            f.write_bytes(manifest)
            with self.assertRaises(ValueError):
                V["replay"](d, sha(manifest))
            (d / name).write_bytes(raw)
        f.write_bytes(b'{"a":1,"a":2}')
        with self.assertRaises(ValueError):
            V["replay"](d, sha(f.read_bytes()))

    def test_deadlines_and_failure(self):
        s = deepcopy(self.s)
        row = s["rows"][0]
        row["tokens"][0][0] = row["due"] + 500000000
        row["tokens"][1][0] = row["done"] = row["due"] + 1000000000
        self.assertEqual(V["compute"](s, self.b)["qualified"], 9)
        row["done"] += 1
        row["timely"] = False
        self.assertEqual(V["compute"](s, self.b)["qualified"], 8)
        row.update(status="failed", correct=False, tokens=[])
        r = V["compute"](s, self.b)
        self.assertEqual(
            (r["offered"], r["qualified"], r["board"]["gross_mj"]), (9, 8, 1800200)
        )
        row.update(status="dropped", dispatch=None, batch=None, slot=None)
        self.assertEqual(V["compute"](s, self.b)["qualified"], 8)
        with self.assertRaises(ValueError):
            V["compute"](dict(s, source="physical"), self.b)

    def test_gates(self):
        d = self.root / "injected"
        with self.assertRaises(ValueError):
            C["capture"](d, C["FORM"])
        f = {k: "test" if v == "" else v for k, v in C["FORM"].items()}
        f.update(
            collection=True,
            exclusive=True,
            device="GPU-" + "a" * 36,
            approval_date="2025-01-01",
            expires="2099-01-01",
        )
        h = C["capture"](d, f, C["dry"])
        self.assertEqual(C["finalize"](d, h, self.root / "copy"), PIN)
        with self.assertRaises(FileExistsError):
            C["capture"](d, f, C["dry"])
        (d / "raw.json").write_bytes(b"bad")
        with self.assertRaises(ValueError):
            C["finalize"](d, h, self.root / "bad")
        with self.assertRaises(ValueError):
            C["permission"](dict(f, expires="2000-01-01"))

    def test_interruption(self):
        d = self.root / "interrupt"

        def error(p):
            c, w, m = C["dry"](p)

            def fail():
                raise KeyboardInterrupt()

            w.step = fail
            return c, w, m

        with self.assertRaises(KeyboardInterrupt):
            C["capture"](d, backend=error)
        self.assertTrue((d / "failure.json").exists())
        self.assertFalse((d / "checkpoint").exists())


class Robust(unittest.TestCase):
    def test_frozen(self):
        a = R["run"]()
        self.assertEqual(wire(a), wire(R["run"]()))
        self.assertEqual(
            sha(json.dumps(a["manifest"], sort_keys=True).encode()),
            "56f2ad59a4f95f5722e2de751e7717a266562a133922ea163dc64e177464b44a",
        )
        self.assertEqual(
            [
                a["tiers"][k]["qualified"]
                for k in ["controlled", "typo", "spacing", "combined", "adversarial"]
            ],
            [45, 45, 45, 13, 2],
        )
        self.assertEqual(a["tiers"]["adversarial"]["rejection"], [4, 4])
        rows = a["traces"]["controlled"]
        self.assertEqual(len(R["R"]["paired"](rows, rows[:-1])["missing"]), 1)
        with self.assertRaises(ValueError):
            R["R"]["report"](rows + rows)
        self.assertEqual(a["illustrative_j"]["2"], "14")

    def test_naive(self):
        match = R["R"]["match"]
        for v in [True, 1.0, "1", 0, 2, None]:
            self.assertFalse(match(v, 1))
        for v in [None, 22, 7]:
            self.assertLess(sum(match(v, t["label"]) for t in R["generate"]()), 135)
        self.assertIsNone(R["R"]["oracle"]("Add 21 and"))
        self.assertEqual(R["R"]["oracle"]("Pleaes Add 21 and 3"), 24)
        self.assertIsNone(R["R"]["mix"]((1, 0), (2, 0), 0))


def native(folder, service, board):
    """Additional independent arithmetic, after complete Python validation."""
    import subprocess

    expected = V["replay"](folder, PIN)
    for binary, name in [(service, "service"), (board, "board")]:
        path = folder / (name + ".json")
        pin = sha(path.read_bytes())

        def run(h):
            return subprocess.run(
                [binary, str(path), "--pin", h], capture_output=True, timeout=15
            )

        result = run(pin)
        fields = (
            expected["board"]
            if name == "board"
            else {k: expected[k] for k in ("qualified", "correct", "timely", "offered")}
        )
        if (
            result.returncode
            or any(
                wire(json.loads(result.stdout)[k]) != wire(v) for k, v in fields.items()
            )
            or run("0" * 64).returncode != 1
        ):
            raise ValueError(name)
        print(name, "match and wrong pin rejected")


if __name__ == "__main__":
    import sys

    native(Path(sys.argv[1]), *sys.argv[2:])
