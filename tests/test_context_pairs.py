"""Synthetic context checks. No GPU, model, package or network."""

import runpy
import unittest
from pathlib import Path

module = runpy.run_path(str(Path(__file__).resolve().parents[1] / "verification/context_pairs.py"))
fixture, compare = module["fixture"], module["compare"]


class ContextPairs(unittest.TestCase):
    def setUp(self):
        self.data = fixture()
        self.run_data = self.data["full"]

    def result(self):
        return compare(self.data)["full"]

    def test_paired_moves(self):
        result = compare(self.data)
        a, b = result["full"], result["isolated"]
        self.assertEqual((a["correct"], b["correct"], a["Q"], b["Q"]), (3, 4, 3, 3))
        self.assertEqual(result["qualification_changes"], [0, 1, -1, 0])
        self.assertEqual([r["chosen"] for r in b["rows"]], ["Finch"] * 2 + ["Wren"] * 2)
        for x, y in zip(a["rows"], b["rows"]):
            self.assertEqual(x["prompt"].splitlines()[1:], [y["prompt"]])
        self.assertEqual(a["gpu_JQA"], 40 / 3)
        self.assertEqual(b["meter"]["whole"], b["meter"]["full"])
        self.assertEqual(b["holds"], ["meter gap"])
        self.assertIsNone(b["gpu_JQA"])

    def test_invalid_replies_remain_offered(self):
        for row in self.run_data["responses"]:
            row["reply"] = "A or B"
        r = self.result()
        self.assertEqual((r["offered"], r["Q"], r["gpu_JQA"]), (4, 0, None))

    def test_mismatched_pair(self):
        self.run_data["responses"][1]["order"].reverse()
        with self.assertRaises(ValueError):
            self.result()

    def test_incomplete(self):
        for count in (0, 3, 4):
            self.data = fixture()
            del self.data["full"]["responses"][count:]
            self.data["full"]["closed"] = count != 4
            r = compare(self.data)
            self.assertIsNone(r["qualification_changes"])
            self.assertIsNone(r["full"]["Q"])
            self.assertIsNone(r["full"]["gpu_JQA"])

    def test_load_alone_is_insufficient(self):
        for key in ("gpu_execution", "placement_verified"):
            self.data = fixture()
            self.data["full"][key] = False
            self.assertEqual(self.result()["holds"], ["GPU residency unverified"])
            self.assertEqual(self.result()["Q"], 3)
            self.assertIsNone(self.result()["gpu_JQA"])

    def test_meter_controls(self):
        for key in ("mj", "watts"):
            self.data = fixture()
            self.data["full"]["meter"][key] = None
            self.assertIsNone(self.result()["gpu_JQA"])
            self.assertEqual(self.result()["Q"], 3)
        self.data = fixture()
        self.data["full"]["meter"]["mj"][1] = 26000
        self.assertIn("meter disagreement", self.result()["holds"])
        self.assertIsNone(self.result()["gpu_JQA"])
