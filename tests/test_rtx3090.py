"""Fabricated NVML-shaped boundary controls only. Never export as observations."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from energybench.protocol import freeze, sha, validate
from energybench.traffic import run, Fixture, SyntheticMeter, Virtual
from energybench.verify import evaluate
from tools.capture_rtx3090 import AUDIT, candidate, save, identity


class Replay(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.review = self.root / "review"
        self.review.mkdir()

    def make(self, i, wrong=False, protocol="RTX-PUBLIC-01"):
        schedule = AUDIT["SEQUENCE"][i]
        p = freeze(schedule, protocol)
        clock = Virtual()
        clock.t = 10**9 + i * 24 * 10**9
        t = run(p, Fixture(clock, p), clock, SyntheticMeter(clock))
        t["inputs"] = [AUDIT["prompt"](n, protocol) for n in range(9)]
        t["runtime"] = dict(
            kind="qwen",
            model=p["model"],
            revision=p["revision"],
            name=AUDIT["GPU"],
            uuid="GPU-private",
            device=0,
            torch="2.8.0+cu128",
            transformers="4.57.6",
        )
        if wrong:
            for row in t["requests"]:
                row["tokens"][0][1] = 15
        m = t["meter"]
        m.update(
            uuid="GPU-private",
            seconds=18.0,
            joules=180.0,
            average_watts=10.0,
            counter_resolved=True,
            requested_poll_ms=20,
            start_mj=987,
            end_mj=180987,
        )
        for r in m["samples"]:
            r.update(entry_ns=r["monotonic_ns"] - 2, exit_ns=r["monotonic_ns"] + 2)
        raw = self.root / str(i)
        raw.mkdir()
        pin = save(
            raw / "manifest.json",
            {
                k: save(raw / (k + ".json"), v)
                for k, v in dict(plan=p, trace=t, report=evaluate(p, t)).items()
            },
        )
        public = candidate(
            raw, self.review / str(i), pin, "GPU-private", schedule, 10**9 - 2, protocol
        )
        self.assertIn(b"GPU-private", (raw / "trace.json").read_bytes())
        self.assertNotIn(
            b"GPU-private", (self.review / str(i) / "trace.json").read_bytes()
        )
        return public

    def review_bundle(self, wrong=False):
        from tools.owned_board import PROFILE, PLAN, PROTOCOL, pack

        self.make(1, wrong=wrong, protocol=PROTOCOL)
        raw, out = self.root / "1", self.root / "bundle"
        receipt = self.root / "private.json"
        pin = sha((raw / "manifest.json").read_bytes())
        proof = save(
            receipt,
            dict(
                profile=PROFILE,
                plan=PLAN,
                manifest=pin,
                consent_sha256="c" * 64,
                source_commit="d" * 40,
            ),
        )
        with self.assertRaises(ValueError):
            pack(raw, pin, out, receipt, "a" * 64)
        self.assertFalse(out.exists())
        index = pack(raw, pin, out, receipt, proof)
        self.assertEqual(pin, sha((raw / "manifest.json").read_bytes()))
        with self.assertRaises(ValueError):
            pack(raw, pin, out, receipt, proof)
        return out, index

    def test_owned_replay(self):
        from tools.owned_board import replay, inspect_trace

        out, index = self.review_bundle()
        data = subprocess.check_output(
            [
                sys.executable,
                "-I",
                "tools/owned_board.py",
                "verify",
                str(out),
                "--pin",
                index,
            ],
            cwd=Path(__file__).resolve().parents[1],
        )
        result = json.loads(data)
        self.assertEqual(result["provenance"], "UNATTESTED")
        self.assertEqual(result["disclosure"], "WITHHOLD")
        self.assertEqual(result["observation"]["qualified"], 8)
        self.assertEqual(result["endpoint_excess_ns"], 0)
        self.assertEqual(result["sampled_minus_counter_j"], 0)
        self.assertEqual(result["tail_duration_ns"], 1_600_000_000)
        self.assertTrue(0 < result["max_gap_ns"] <= 250_000_000)
        for path in out.iterdir():
            self.assertNotIn(b"GPU-private", path.read_bytes())
            self.assertNotIn(b"c" * 64, path.read_bytes())
        with self.assertRaises(ValueError):
            replay(out, "0" * 64)
        trace = json.loads((out / "trace.json").read_bytes())
        trace["meter"]["samples"][0]["private"] = "reject"
        with self.assertRaises(ValueError):
            inspect_trace(trace)
        sidecar = out / "operator.log"
        sidecar.touch()
        with self.assertRaises(ValueError):
            replay(out, index)
        sidecar.unlink()
        path = out / "board.json"
        raw = json.loads(path.read_bytes())
        raw["meter"]["end_mj"] += 1
        path.unlink()
        idx = out / "index.json"
        record = json.loads(idx.read_bytes())
        record["board"] = save(path, raw)
        idx.unlink()
        with self.assertRaisesRegex(ValueError, "different board window"):
            replay(out, save(idx, record))

    def test_owned_no_qualified_answer(self):
        from tools.owned_board import replay

        result = replay(*self.review_bundle(wrong=True))["observation"]
        self.assertEqual(result["qualified"], 0)
        self.assertIsNone(result["j_per_qualified"])

    def test_guard_replay(self):
        from energybench.guard import analyze
        from energybench.protocol import MS, encode
        from tools.replay_guard import replay

        version = "RTX-PUBLIC-02"
        pins = [self.make(i, protocol=version) for i in range(9)]
        pin = save(
            self.review / "index.json",
            dict(protocol=version, driver="555.1", source="a" * 40, windows=pins),
        )
        save(self.root / "audit.json", AUDIT["audit"](self.review, pin))
        save(self.root / "environment.json", dict(board=dict(uuid="GPU-private")))
        for i in range(9):
            folder = self.root / str(i)
            raw = folder / "raw"
            raw.mkdir()
            for f in folder.glob("*.json"):
                f.rename(raw / f.name)
            save(
                folder / "receipt.json",
                dict(
                    original=sha((raw / "manifest.json").read_bytes()), review=pins[i]
                ),
            )
            trace = json.loads((raw / "trace.json").read_bytes())
            end = trace["meter"]["end_ns"]
            samples = []
            counters = []
            for ms in range(20, 4001, 20):
                t = end + ms * MS
                samples.append(
                    dict(
                        entry_ns=t, exit_ns=t, monotonic_ns=t, status=0, power_mw=10000
                    )
                )
                if ms in (500, 1000, 2000, 4000):
                    counters.append(
                        dict(offset_ms=ms, entry_ns=t, exit_ns=t, mj=180987 + 10 * ms)
                    )
            guard = dict(
                protocol="RTX-PUBLIC-03",
                samples=samples,
                counters=counters,
                error=None,
                uuid="GPU-private",
                trace_sha256=sha(encode(trace)),
            )
            save(raw / "guard.json", guard)
            save(folder / "diagnostic.json", analyze(trace, guard))
        inventory = save(
            self.root / "inventory.json",
            {
                f.relative_to(self.root).as_posix(): sha(f.read_bytes())
                for f in self.root.rglob("*")
                if f.is_file()
            },
        )
        self.assertAlmostEqual(replay(self.root, inventory)["even"]["median_j"], 0)
        (raw / "guard.json").unlink()
        with self.assertRaises(ValueError):
            replay(self.root, inventory)

    def test_second_protocol(self):
        version = "RTX-PUBLIC-02"
        for schedule in AUDIT["PLANS"]:
            old = freeze(schedule)
            new = freeze(schedule, version)
            self.assertEqual(new.pop("protocol"), version)
            for a, b in zip(old["requests"], new["requests"], strict=True):
                self.assertNotEqual(a.pop("prompt"), b.pop("prompt"))
                b.pop("prefix", None)
            self.assertEqual(old, new)
        pins = [self.make(i, protocol=version) for i in range(9)]
        index = dict(protocol=version, driver="555.1", source="a" * 40, windows=pins)
        pin = save(self.review / "index.json", index)
        result = AUDIT["audit"](self.review, pin)
        self.assertEqual(result["summary"]["bursts"]["median_j_per_qualified"], 60)
        with self.assertRaises(ValueError):
            AUDIT["window"](self.review / "0", pins[0], "back-to-back")
        with self.assertRaises(ValueError):
            freeze("even", "unknown")
        with self.assertRaises(ValueError):
            freeze("burst", version)

    def test_completion_boundary(self):
        plan = freeze("back-to-back", "RTX-PUBLIC-02")
        clock = Virtual()
        trace = run(plan, Fixture(clock, plan), clock, SyntheticMeter(clock))
        r = trace["requests"][0]
        before = r["tokens"][0][0]
        self.assertTrue(evaluate(plan, trace)["requests"][0]["correct"])
        # Returning the equation, a suffix or a wrong digit remains wrong.
        for ids in ([17, 10, 18, 28, 20], [20, 13], [21]):
            r["tokens"] = [[before, k, False] for k in ids] + [
                [r["end_ns"], 151645, True]
            ]
            self.assertFalse(evaluate(plan, trace)["requests"][0]["correct"])
        plan["requests"][0]["prefix"] += "5"
        with self.assertRaises(ValueError):
            validate(plan)

    def test_standalone(self):
        pins = [self.make(i) for i in range(9)]
        index = dict(
            protocol="RTX-PUBLIC-01", driver="555.1", source="a" * 40, windows=pins
        )
        pin = save(self.review / "index.json", index)
        cmd = [
            sys.executable,
            "-I",
            str(Path(__file__).resolve().parents[1] / "tools/audit_rtx3090.py"),
            str(self.review),
            "--pin",
            pin,
        ]
        result = json.loads(subprocess.check_output(cmd, cwd=self.root))
        self.assertEqual(result["summary"]["bursts"]["median_j_per_qualified"], 60)
        self.assertEqual(len(result["windows"]), 9)
        for key in ("trace", "report"):
            path = self.review / "0" / (key + ".json")
            original = path.read_bytes()
            path.write_bytes(original + b" ")
            with self.assertRaises(ValueError):
                AUDIT["audit"](self.review, pin)
            path.write_bytes(original)
        index["windows"][4] = pins[1]
        (self.review / "index.json").unlink()
        bad = save(self.review / "index.json", index)
        with self.assertRaises(ValueError):
            AUDIT["audit"](self.review, bad)
        (self.review / "1" / "trace.json").unlink()
        with self.assertRaises(FileNotFoundError):
            AUDIT["window"](self.review / "1", pins[1], "even")

    def test_rehashed_mutations(self):
        pin = self.make(0)
        folder = self.review / "0"
        replay = AUDIT["window"]
        with self.assertRaises(ValueError):
            replay(folder, pin, "even")
        with self.assertRaises(ValueError):
            replay(folder, "0" * 64, "back-to-back")
        manifest = json.loads((folder / "manifest.json").read_bytes())
        original = (folder / "trace.json").read_bytes()
        for mutate in (
            lambda t: t["inputs"][0].clear(),
            lambda t: t["runtime"].update(name="RTX 4090"),
            lambda t: t["meter"].update(uuid="other"),
            lambda t: t["meter"]["samples"][0].update(status=1),
            lambda t: t["meter"]["samples"].__delitem__(slice(3, 7)),
            lambda t: t["meter"].update(end_mj=90000, average_watts=5.0, joules=90.0),
            lambda t: t["requests"][0].update(tokens=[]),
            lambda t: t["requests"][0]["tokens"][0].__setitem__(1, 16),
            lambda t: t["requests"][0].update(due_ns=33),
            lambda t: t["requests"].pop(),
            lambda t: t.update(end_ns=5),
        ):
            trace = json.loads(original)
            mutate(trace)
            raw = AUDIT["canonical"](trace)
            (folder / "trace.json").write_bytes(raw)
            manifest["trace"] = sha(raw)
            data = AUDIT["canonical"](manifest)
            (folder / "manifest.json").write_bytes(data)
            with self.assertRaises(ValueError):
                replay(folder, sha(data), "back-to-back")

    def test_no_qualified_denominator(self):
        pin = self.make(0, wrong=True)
        row, _, _ = AUDIT["window"](self.review / "0", pin, "back-to-back")
        self.assertEqual(row["qualified"], 0)
        self.assertIsNone(row["j_per_qualified"])

    def test_wrong_device(self):
        with patch("subprocess.check_output", return_value="NVIDIA A100, GPU-xyz, 555"):
            with self.assertRaises(ValueError):
                identity()
