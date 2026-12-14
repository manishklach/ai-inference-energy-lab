import unittest
from tools import board_reference as ref


class BoardReference(unittest.TestCase):
    def setUp(self):
        self.rows = [
            ref.synthetic(i, arm) for i, order in enumerate(ref.ORDER) for arm in order
        ]

    def test_known_integral_and_clock(self):
        a = ref.window(self.rows[0])
        for value in a["joules"].values():
            self.assertAlmostEqual(value, 1800)
        self.assertAlmostEqual(a["reference_bound_j"], 18.3)
        self.assertAlmostEqual(a["j_per_qualified"]["reference"], 200)
        b = ref.window(self.rows[1])
        self.assertAlmostEqual(b["joules"]["reference"], 97 * 18)
        self.assertAlmostEqual(b["joules"]["sampled"], 101 * 18)
        self.assertAlmostEqual(b["joules"]["counter"], 94 * 18)

    def test_opposite_signs(self):
        result = ref.compare(self.rows)
        self.assertEqual(result["decision"], "IMPROVEMENT_NOT_ESTABLISHED")
        self.assertLess(result["median_change_pct"]["counter"], -3)
        self.assertGreater(result["median_change_pct"]["sampled"], 0)
        lo, hi = result["reference_interval_pct"]
        self.assertLess(lo, -3)
        self.assertGreater(hi, 0)

    def test_clear_synthetic_improvement(self):
        for r in self.rows:
            if r["arm"] == "B":
                for _, rails in r["external"]:
                    for channel in rails.values():
                        channel[1] *= 0.9
                m = r["meter"]
                m["end_mj"] = 1000 + round(0.9 * (m["end_mj"] - 1000))
                for point in m["samples"]:
                    point["power_mw"] = round(0.9 * point["power_mw"])
        self.assertEqual(ref.compare(self.rows)["decision"], "IMPROVEMENT_SUPPORTED")

    def test_reject_invalid(self):

        for change in (
            lambda r: r["external"][1][1].pop("slot3"),
            lambda r: r["external"][1][1].pop("auxB"),
            lambda r: r["external"].pop(50),
            lambda r: r["external"][3][1].update(auxA=[12, float("nan")]),
            lambda r: r["markers"][1].__setitem__(0, 14092),
            lambda r: r["qualified"].__setitem__(0, False),
            lambda r: r["meter"].update(end_mj=1100),
            lambda r: r["meter"].update(end_ns=ref.END - 1),
            lambda r: r["meter"]["samples"].pop(),
            lambda r: r.update(label="measured"),
            lambda r: r.update(block=1),
        ):
            row = ref.synthetic(0, "A")
            change(row)
            self.assertEqual(
                ref.compare([row] + self.rows[1:])["decision"],
                "INSUFFICIENT_OR_INVALID",
            )
        self.assertEqual(
            ref.compare(self.rows[:-1])["decision"], "INSUFFICIENT_OR_INVALID"
        )
