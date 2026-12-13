import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch, Mock
from board_energy import BoardEnergy
from prefix_cache import PrefixCache
from energybench.protocol import MS, freeze, encode, sha
from energybench.traffic import run, Fixture, Virtual, SyntheticMeter
from energybench.verify import evaluate, verify
from energybench.cli import execute
from harness import measure
from engine_types import Request


class Cases(unittest.TestCase):
    def exercise(self, name="bursts"):
        p = freeze(name)
        c = Virtual()
        return p, run(p, Fixture(c, p), c, SyntheticMeter(c))

    def test_schedules(self):
        for name, q, tail in [
            ("burst", 1, 14400),
            ("even", 8, 1600),
            ("bursts", 3, 4800),
            ("back-to-back", 8, 14400),
        ]:
            p, t = self.exercise(name)
            r = evaluate(p, t)
            self.assertEqual(r["qualified"], q)
            self.assertEqual(r["eligible_j"], 180)
            self.assertEqual(r["tail_ns"], tail * MS)
            self.assertEqual(r["measurement"]["tail_integral_j"], tail / 100)
            self.assertEqual(r["j_per_qualified"], 180 / q)
            self.assertEqual(r["qualified_per_j"], q / 180)
            self.assertFalse(r["calibrated"])
            self.assertFalse(r["requests"][5]["correct"])
        p, t = self.exercise()
        self.assertEqual(evaluate(p, t)["requests"][2]["queue_ns"], 800 * MS)

    def test_overrun(self):
        p = freeze("even")
        c = Virtual()

        class Slow(Fixture):
            def step(self):
                c.t += 1000 * MS
                return super().step()

        t = run(p, Slow(c, p), c, SyntheticMeter(c))
        r = evaluate(p, t)
        self.assertEqual(r["overrun_ns"], 3600 * MS)
        self.assertIsNone(r["eligible_j"])
        self.assertEqual(r["counts"]["complete"], 9)

    def test_partial(self):
        p = freeze("even")
        c = Virtual()

        class Fault(Fixture):
            def step(self):
                if self.req.req_id == 2 and self.pos:
                    raise IOError()
                return super().step()

        t = run(p, Fault(c, p), c, SyntheticMeter(c))
        r = evaluate(p, t)
        self.assertEqual(r["counts"], dict(complete=2, failed=1, cancelled=6))
        self.assertEqual(len(t["requests"][2]["tokens"]), 1)
        self.assertIsNone(r["eligible_j"])

    def test_exact_agreement_boundary(self):
        plan, trace = self.exercise()
        meter = trace["meter"]
        meter["end_mj"] = 162000
        for sample in meter["samples"]:
            sample["power_mw"] = 9900
        # 9.9 W x 18 s = 178.2 J, exactly 110% of 162 J.
        self.assertEqual(evaluate(plan, trace)["eligible_j"], 162)
        meter["end_mj"] -= 1
        self.assertIsNone(evaluate(plan, trace)["eligible_j"])

    def test_energy_controls(self):
        for mutation in [
            lambda m: m.update(end_mj=0),
            lambda m: m.update(end_mj=140000),
            lambda m: m.update(uuid="other"),
            lambda m: m["samples"].pop(),
            lambda m: m["samples"].__delitem__(slice(5, 9)),
            lambda m: m["samples"][1].update(status=4),
        ]:
            p, t = self.exercise()
            mutation(t["meter"])
            result = evaluate(p, t)
            self.assertIsNone(result["j_per_qualified"])
            self.assertEqual(result["qualified"], 3)
        p, t = self.exercise()
        t["meter"] = None
        self.assertIsNone(evaluate(p, t)["qualified_per_j"])

    def test_invalid_trace(self):
        for mutation in [
            lambda r: r.pop(),
            lambda r: r[1].update(id=2),
            lambda r: r[0]["tokens"].pop(),
            lambda r: r[0].update(due_ns=5),
        ]:
            p, t = self.exercise()
            mutation(t["requests"])
            with self.assertRaises(ValueError):
                evaluate(p, t)

    def test_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "bundle"
            pin, result = execute(freeze("even"), d, "fixture")
            self.assertEqual(verify(d, pin), result)
            with self.assertRaises(FileExistsError):
                execute(freeze("even"), d, "fixture")
            (d / "report.json").write_bytes(encode(dict(result, qualified=9)))
            with self.assertRaises(ValueError):
                verify(d, pin)
            m = json.loads((d / "manifest.json").read_bytes())
            m["report"] = sha((d / "report.json").read_bytes())
            (d / "manifest.json").write_bytes(encode(m))
            with self.assertRaisesRegex(ValueError, "report mismatch"):
                verify(d, sha(encode(m)))
            (d / "trace.json").unlink()
            with self.assertRaises(FileNotFoundError):
                verify(d, sha(encode(m)))

    def test_prefix(self):
        c = PrefixCache(length=2, capacity=1)
        self.assertIsNone(c.key([1, 2]))
        key = c.key([1, 2, 3])
        target = Mock()
        target.__getitem__ = Mock(return_value=target)
        c.publish(key, target)
        self.assertEqual(c.restore(key, target, 3), 2)
        c.publish((3, 4), target)
        self.assertEqual(c.restore(key, target, 3), 0)
        self.assertEqual(c.evictions, 1)

    def test_meter_shutdown(self):
        lib = Mock()
        lib.nvmlInit_v2.return_value = lib.nvmlShutdown.return_value = 0
        lib.nvmlDeviceGetHandleByIndex_v2.return_value = 3
        with patch("ctypes.CDLL", return_value=lib):
            with self.assertRaises(RuntimeError):
                BoardEnergy(2)
            self.assertEqual(lib.nvmlDeviceGetHandleByIndex_v2.call_args.args[0], 2)
            lib.nvmlShutdown.assert_called_once()
            lib.nvmlDeviceGetHandleByIndex_v2.return_value = 0
            lib.nvmlDeviceGetUUID.return_value = 0
            lib.nvmlDeviceGetPowerUsage.return_value = 0
            lib.nvmlDeviceGetTotalEnergyConsumption.side_effect = [0, 7]
            with BoardEnergy() as meter:
                with self.assertRaises(RuntimeError):
                    meter.finish(meter.begin())
                self.assertIsNone(meter.thread)
            self.assertEqual(lib.nvmlShutdown.call_count, 2)

    def test_legacy(self):
        class Legacy(Fixture):
            eos = {151645}

        result = measure(
            Legacy(Virtual(), freeze("burst")),
            [Request(0, [1], 4)],
            capture_outputs=True,
        )
        self.assertEqual((result["completed"], result["emitted_tokens"]), (1, 1))
