import unittest, runpy, copy
from pathlib import Path

m = runpy.run_path(str(Path(__file__).resolve().parents[1] / "verification/routing.py"))


class Routing(unittest.TestCase):
    def test_examples(self):
        d = m["verify"]()
        self.assertEqual(d["verdict"], "WITHHOLD")
        self.assertEqual(d["routing"]["reuse"], "1/3")
        self.assertEqual(d["routing"]["pairs"], 36)
        self.assertEqual(m["overlap"]([], []), None)
        self.assertIsNone(m["counts"]([0, 0])["top"])
        self.assertIsNone(m["counts"]([1])["entropy"])
        self.assertEqual(m["counts"]([1, 1, 1, 1])["effective"], 4)
        self.assertEqual(m["counts"]([9, 0, 0])["load"], 3)
        for row in ([True], [0, -1], [2**63], ["1"]):
            with self.assertRaises(ValueError):
                m["counts"](row)
        for args in [(9, 10, 90, 1, 2), (1, 0, 0, 1, 2), (1, 1, 10, 0, 2)]:
            with self.assertRaises(ValueError):
                m["service"](*args)

    def test_routes(self):
        d = m["demo"]()["events"]
        expected = [(x["task"], x["token"], x["layer"]) for x in d]

        def run(events):
            return m["routes"](events, 2, 4, 2, expected)

        for patch in [
            dict(ids=[0, 0]),
            dict(ids=[4, 1]),
            dict(ids=[1]),
            dict(mask=False),
            dict(ns=-1),
            dict(ns=2**63),
            dict(ns=900000000),
            dict(status=None),
            dict(layer=1),
            dict(token=2),
        ]:
            with self.assertRaises(ValueError):
                run([dict(d[0], **patch)] + d[1:])
        for events in (d[:-1], d + d[:1]):
            with self.assertRaises(ValueError):
                run(events)
        self.assertEqual(run(d), run(d + [dict(d[0], mask=False, status="padding")]))
        self.assertEqual(run(d)["layers"][0]["total"], 72)

    def test_cache(self):
        for size, miss in [(0, 6), (1, 6), (2, 6), (3, 3)]:
            self.assertEqual(m["lru"]([1, 2, 3] * 2, size)["misses"], miss)
        self.assertEqual(m["lru"]([2] * 5, 1)["misses"], 1)
        with self.assertRaises(ValueError):
            m["lru"]([2], -1)


class DeadlineExample(unittest.TestCase):
    def test_public_numbers(self):
        data = m["deadline_example"]()
        self.assertEqual(data["useful_per_second"], [0.2, 0.3])
        self.assertEqual(data["J_per_Q"], [50, 40])
        doc = (
            Path(__file__).resolve().parents[1] / "docs/evaluation-methodology.md"
        ).read_text("utf8")
        for label in (
            "100 J",
            "120 J",
            "50 to 40",
            "0.2 to 0.3",
            "20%",
            "flowchart LR",
        ):
            self.assertIn(label, doc)
