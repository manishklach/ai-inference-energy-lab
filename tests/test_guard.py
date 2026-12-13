import copy
import unittest
from energybench.guard import capture, analyze, MS


class ClockMeter:
    uuid = "test"
    t = 2000 * MS

    def sleep(self, s):
        self.t += round(s * 1e9)

    def read(self):
        return self.t, self.t // MS * 100

    def sample(self):
        return point(self.t)


def point(t):
    return dict(entry_ns=t, exit_ns=t, monotonic_ns=t, power_mw=100000, status=0)


class Guard(unittest.TestCase):
    def setUp(self):
        m = ClockMeter()
        self.trace = dict(
            runtime=dict(uuid=m.uuid),
            meter=dict(
                uuid=m.uuid,
                start_ns=0,
                end_ns=m.t,
                start_mj=0,
                end_mj=190000,
                samples=[point(i * MS) for i in range(0, 2001, 20)],
            ),
        )
        self.original = copy.deepcopy(self.trace)
        self.side = capture(m, self.trace, lambda: m.t, m.sleep)

    def test_delayed_counter(self):
        report = analyze(self.trace, self.side)
        self.assertEqual(self.trace, self.original)
        self.assertAlmostEqual(report["scored_residual_j"], 10)
        for row in report["diagnostics"]:
            self.assertAlmostEqual(row["absolute_reduction_j"], 10)

    def test_constant_bias(self):
        for c in self.side["counters"]:
            c["mj"] -= 10000
        self.assertAlmostEqual(
            analyze(self.trace, self.side)["diagnostics"][-1]["absolute_reduction_j"], 0
        )

    def test_invalid(self):
        for mutation in (
            lambda s: s["samples"].pop(),
            lambda s: s["counters"].pop(),
            lambda s: s.update(uuid="other"),
            lambda s: s.update(error="sensor"),
            lambda s: s["samples"][1].update(status=1),
            lambda s: s["counters"][1].update(mj=1),
            lambda s: s["counters"][1].update(exit_ns=5000 * MS),
            lambda s: s.update(trace_sha256="invalid"),
        ):
            side = copy.deepcopy(self.side)
            mutation(side)
            with self.assertRaises(ValueError):
                analyze(self.trace, side)
