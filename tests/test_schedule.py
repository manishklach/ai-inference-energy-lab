"""CPU-only adapter controls. Scripted event times do not describe a GPU."""

import unittest
from engine_types import Request, TokenEvent
from energybench.traffic import MS, Virtual
from harness import measure


class Engine:
    eos = {0}

    def __init__(self, c):
        self.clock = c
        self.q = []
        self.log = []

    def add_request(self, r):
        self.log.append((r.req_id, self.clock.now()))
        self.q.append(r.req_id)

    def has_unfinished(self):
        return bool(self.q)

    def step(self):
        i = self.q.pop(0)
        self.clock.t += 200 * MS
        return [TokenEvent(i, i, True)]


class Meter:
    def __init__(self, c):
        self.clock = c
        self.calls = []

    def begin(self):
        self.calls.append("start")
        return self.clock.now()

    def finish(self, start):
        self.calls.append("finish")
        end = self.clock.now()
        return dict(
            start_ns=start,
            end_ns=end,
            uuid="dummy",
            start_mj=0,
            end_mj=end // MS * 10,
            joules=end / 1e8,
            average_watts=10,
            samples=[
                dict(entry_ns=t, exit_ns=t, monotonic_ns=t, power_mw=10000, status=0)
                for t in range(0, end + 1, 100 * MS)
            ],
        )


class Schedule(unittest.TestCase):
    def setUp(self):
        self.clock = Virtual()
        self.engine = Engine(self.clock)
        self.meter = Meter(self.clock)

    def play(self, inputs, **opts):
        opts = dict(
            dict(
                scheduled=True,
                window_ms=2000,
                clock=self.clock,
                device_uuid="dummy",
                oracle=lambda r, t: t == (1,) or t == (2,),
                ttft_ms=250,
                deadline_ms=300,
                meter=self.meter,
            ),
            **opts,
        )
        return measure(self.engine, [Request(i, [1], 1, t) for i, t in inputs], **opts)

    def test_wait_ties_and_lateness(self):
        r = self.play([(4, 1.5), (2, 0.1), (1, 0.1), (0, 0.15)])
        self.assertEqual(
            self.engine.log,
            [(2, 100 * MS), (1, 100 * MS), (0, 300 * MS), (4, 1500 * MS)],
        )
        self.assertEqual(r["requests"][2]["lateness_ns"], 150 * MS)
        self.assertIsNone(r["requests"][2]["first_ns"])
        self.assertIsNone(r["requests"][1]["queue_ns"])
        self.assertEqual(
            [r[k] for k in ("offered", "completed", "correct", "timely", "qualified")],
            [4, 4, 2, 2, 1],
        )
        self.assertEqual(r["tail_ns"], 300 * MS)
        self.assertEqual(r["board_joules_per_answer"], 5)
        self.assertEqual(r["j_per_qualified"], 20)

    def test_conflicting_summary_preserves_work(self):
        from tools.step_demo import Meter, Script

        class WrongSummary(Meter):
            def finish(self, start):
                m = super().finish(start)
                m.update(joules=200, average_watts=100)
                return m

        r = measure(
            Script(self.clock), [Request(0, [3, 4], 2, 0)], WrongSummary(self.clock),
            clock=self.clock, scheduled=True, window_ms=2000,
            ttft_ms=500, deadline_ms=600, oracle=lambda r, t: t == (7, 99),
            device_uuid="fixture", report_errors=True, capture_outputs=True,
        )
        self.assertEqual(r["qualified"], 1)
        self.assertIn("joules", r["measurement"]["reason"])
        self.assertEqual(r["board_observation"]["joules"], 200)
        self.assertIsNone(r["eligible_j"])

    def test_rejected_observation_withholds_group(self):
        from energybench.traffic import aggregate_jqa

        good = self.play([(1, 0)], report_errors=True, capture_outputs=True)
        for change in (
            lambda m: m.update(joules=200),
            lambda m: m.update(average_watts=100),
            lambda m: m.pop("joules"),
            lambda m: m.pop("average_watts"),
            lambda m: m.update(joules=float("nan")),
            lambda m: m.update(average_watts=float("inf")),
            lambda m: m.update(average_watts="10"),
            lambda m: m["samples"][1].update(status=1),
            lambda m: m.pop("uuid"),
            lambda m: m.update(end_mj=0),
            lambda m: m.clear(),
        ):
            with self.subTest(line=change.__code__.co_firstlineno):
                self.setUp()
                finish = self.meter.finish

                def faulty(start):
                    m = finish(start)
                    change(m)
                    return m

                self.meter.finish = faulty
                r = self.play([(1, 0)], report_errors=True, capture_outputs=True)
                self.assertEqual(r["measurement"]["status"], "INELIGIBLE")
                self.assertTrue(r["measurement"]["reason"])
                self.assertEqual(r["scientific"], "ABSTAIN")
                for key in ("completed", "correct", "qualified", "requests", "outputs"):
                    self.assertEqual(r[key], good[key])
                for key in ("eligible_j", "j_per_qualified", "board_joules",
                            "average_board_watts", "board_joules_per_answer"):
                    self.assertIsNone(r[key])
                self.assertIsNone(aggregate_jqa([good, r]))

    def test_counter_interval_and_rounding(self):
        finish = self.meter.finish

        def padded(start):
            m = finish(start)
            end = m["end_ns"] + 10 * MS
            m["samples"].append(dict(entry_ns=end, exit_ns=end, monotonic_ns=end,
                                     power_mw=10000, status=0))
            m.update(end_ns=end, end_mj=20100, joules=20.1000004, average_watts=9.9999996)
            return m

        self.meter.finish = padded
        r = self.play([(1, 0)])
        self.assertEqual(r["board_joules"], 20.1)
        self.assertAlmostEqual(r["average_board_watts"], 10)
        self.assertEqual(r["j_per_qualified"], 20.1)

    def test_burst(self):
        a = self.play([(1, 0), (2, 0)])
        self.setUp()
        self.assertEqual(
            self.play([(1, 0), (2, 0)], scheduled=False)["requests"], a["requests"]
        )

    def test_validation_before_work(self):
        for pairs in (
            [],
            [(0, 0), (0, 0.1)],
            *([(0, x)] for x in (None, True, "1", -0.1, float("nan"), float("inf"), 2)),
        ):
            with self.assertRaises(ValueError):
                self.play(pairs)
        self.assertFalse(self.engine.log or self.meter.calls)

    def test_overrun(self):
        r = self.play([(1, 1.9)])
        self.assertEqual(r["abstention"], "overrun")
        self.assertIsNone(r["j_per_qualified"])
        self.assertEqual(r["overrun_ns"], 100 * MS)

    def test_unknown_quality(self):
        r = self.play([(1, 0)], oracle=None, ttft_ms=None, deadline_ms=None)
        self.assertIsNone(r["qualified"])
        self.assertEqual(r["abstention"], "quality unavailable")

    def test_missing_meter(self):
        r = self.play([(1, 0)], meter=None)
        self.assertEqual(r["qualified"], 1)
        self.assertIsNone(r["eligible_j"])

    def test_no_qualified(self):
        r = self.play([(4, 0)])
        self.assertEqual(r["abstention"], "zero qualified")
        self.assertIsNone(r["j_per_qualified"])

    def test_exception_cleanup(self):
        for exc in (KeyboardInterrupt, TimeoutError, RuntimeError):
            self.setUp()

            def fail():
                raise exc()

            self.engine.step = fail
            with self.assertRaises(exc):
                self.play([(1, 0)])
            self.assertEqual(self.meter.calls, ["start", "finish"])

    def test_missing_response(self):
        self.engine.has_unfinished = lambda: False
        with self.assertRaises(RuntimeError):
            self.play([(1, 0)])
        self.assertEqual(self.meter.calls, ["start", "finish"])

    def test_mismatched_device(self):
        self.assertIsNone(self.play([(1, 0)], device_uuid="other")["eligible_j"])

    def test_gap_generators(self):
        from energybench.traffic import offsets_ms

        self.assertEqual(offsets_ms(3, 10), [0, 10, 20])
        x = offsets_ms(15, 10, 12)
        self.assertEqual(sorted(x), offsets_ms(15, 10, 12))
        self.assertNotEqual(x, offsets_ms(15, 10, 1))

    def test_rejection_preserves_prior_work(self):
        real = self.engine.add_request

        def reject(r):
            if r.req_id == 2:
                raise IOError()
            real(r)

        self.engine.add_request = reject
        result = self.play([(1, 0), (2, 0.4), (3, 1)], report_errors=True)
        self.assertEqual((result["admitted"], result["qualified"]), (1, 1))
        self.assertEqual(
            [x["status"] for x in result["requests"]],
            ["complete", "rejected", "cancelled"],
        )
        self.assertIsNone(result["eligible_j"])
        self.assertEqual(result["end_ns"], 2000 * MS)

    def test_clock_and_duplicate_completion(self):
        self.engine.step = lambda: [TokenEvent(1, 1, True)] * 2
        with self.assertRaisesRegex(RuntimeError, "unexpected event"):
            self.play([(1, 0)])
        self.setUp()
        self.clock.t = -1
        with self.assertRaisesRegex(ValueError, "clock"):
            self.play([(1, 0)])

    def test_pooling_and_failed_retry(self):
        from energybench.traffic import aggregate_jqa

        first = self.play([(1, 0)])
        self.setUp()
        second = self.play([(1, 0), (2, 0.5)])
        self.assertEqual(aggregate_jqa([first, second]), 40 / 3)
        self.setUp()
        self.engine.step = lambda: (_ for _ in ()).throw(TimeoutError())
        retry = self.play([(1, 0)], report_errors=True)
        self.assertEqual(retry["requests"][0]["status"], "timeout")
        self.assertIsNone(aggregate_jqa([first, retry]))

    def test_replay_mutations(self):
        import json
        import tempfile
        from pathlib import Path
        from tools.audit_step import verify, audit
        from tools.step_demo import generate

        data = json.dumps(generate(), sort_keys=True, indent=2) + "\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trial.json"
            path.write_bytes(data.encode())
            self.assertEqual(verify(path), (2, 10))
            path.write_bytes((data + " ").encode())
            with self.assertRaisesRegex(ValueError, "digest"):
                verify(path)
        for mutate in (
            lambda r: r["requests"][1].update(id=0),
            lambda r: r["requests"][0].update(first_ns=-1),
            lambda r: r["requests"][0].update(admission_ns=None),
            lambda r: r["requests"][0].update(due_ns=3),
            lambda r: r["requests"][1].update(terminal_ns=None),
            lambda r: r["requests"][1].update(status="cancelled"),
            lambda r: r["requests"][2].update(qualified=True),
            lambda r: r["outputs"]["1"].pop(),
            lambda r: r["board_observation"]["samples"].clear(),
            lambda r: r["board_observation"]["samples"].pop(9),
            lambda r: r.update(average_board_watts=100),
            lambda r: r["board_observation"].update(average_watts=100),
            lambda r: r.update(j_per_qualified=1),
            lambda r: r.update(qualified=4),
        ):
            obj = json.loads(data)
            mutate(obj)
            with self.assertRaises(ValueError):
                audit(obj)
