"""Public synthetic decision v1, numeric and negative controls."""

import unittest, runpy
from pathlib import Path

mod = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "verification/paired.py")
)
fixture, report = mod["fixture"], mod["report"]


class Matched(unittest.TestCase):
    def test_accounting(self):
        r = report(fixture())
        a, b = r["arms"].values()
        self.assertEqual(
            (a["n"], a["Q"], b["Q"], a["late"], b["late"]), (9, 4, 3, 0, 1)
        )
        self.assertEqual((a["p95"], b["p95"]), (60, 130))
        self.assertEqual((a["JQ"], b["JQ"]), (18.125, None))
        self.assertEqual((a["goodput"], b["goodput"]), (5, 3.75))
        self.assertAlmostEqual(a["usdQ"] * 1e6, 100)
        self.assertAlmostEqual(b["usdQ"] * 1e6, 400 / 3)
        self.assertEqual(b["meter"]["reasons"], ["meter disagreement", "meter gap"])
        self.assertEqual(b["meter"]["residuals"], [0.08, 4 / 62])
        self.assertEqual(
            [q["id"] for q in r["rows"] if "Peer delay" in q["filters"]], ["B", "C"]
        )

    def test_outcomes(self):
        r = report(fixture())["rows"]
        self.assertTrue(r[2]["change"]["Q"])
        self.assertTrue(r[3]["change"]["sign"])
        self.assertFalse(r[3]["change"]["Q"])
        self.assertFalse(r[4]["base"]["valid"])
        for i, k in [(5, "Truncation"), (6, "Cancellation"), (8, "Timeout")]:
            self.assertEqual(r[i]["filters"], [k, "Meter gap"])
        self.assertIsNone(r[-1]["change"]["release"])
        self.assertEqual(r[7]["change"]["visible"] - r[6]["change"]["end"], 30)

    def test_missing(self):
        x = fixture()
        x["base"]["watts"] = []
        r = report(x)
        self.assertIsNone(r["arms"]["base"]["JQ"])
        self.assertIn("missing edge", r["arms"]["base"]["meter"]["reasons"])
        x = fixture()
        for q in x["rows"]:
            q["answer"] = 500
        self.assertIsNone(report(x)["arms"]["base"]["usdQ"])
        self.assertIsNone(report(x)["arms"]["base"]["JQ"])

    def test_invalid(self):
        for fn in (
            lambda x: x["rows"].append(x["rows"][0]),
            lambda x: x["rows"][0].update(untrusted=True),
            lambda x: x["rows"][0]["change"].update(raw=1),
            lambda x: x["rows"][6]["base"].update(release=None),
            lambda x: x["base"]["watts"].reverse(),
            lambda x: x["change"].update(mj=[0, 10, 5]),
        ):
            x = fixture()
            fn(x)
            self.assertRaises(ValueError, report, x)
