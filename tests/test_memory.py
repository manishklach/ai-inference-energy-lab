import json
import tempfile
import unittest
from itertools import product
from pathlib import Path
from xml.etree import ElementTree

from energybench.memory import compare, DEADLINES, PAUSES, grid_summary
from energybench.memory_view import export


class MemoryLab(unittest.TestCase):
    def test_crossover(self):
        keep, rebuild = compare()["rows"]
        self.assertEqual([r["end"] for r in keep["requests"]], [100,100,200,440])
        self.assertEqual([r["end"] for r in rebuild["requests"]], [100,100,100,520])
        self.assertEqual((keep["qualified"], rebuild["qualified"]), (3,4))
        self.assertAlmostEqual(keep["simulated_j_per_qualified"], 22/3)
        self.assertEqual(rebuild["simulated_j_per_qualified"], 6.5)
        for report in (compare(deadline=200),compare(slots=4)):
            self.assertEqual([r["simulated_j_per_qualified"] for r in report["rows"]], [5.5,6.5])

    def test_zero_and_invalid(self):
        row = compare(6,2,80,50)["rows"][1]
        self.assertIsNone(row["simulated_j_per_qualified"])
        self.assertGreater(row["simulated_j"],0)
        for args in [(True,), (0,), (1,1), (1,3,101), (1,3,100,0)]:
            with self.assertRaises(ValueError):
                compare(*args)

    def test_sweep(self):
        self.assertEqual(grid_summary(), dict(retain_lower=448, rebuild_lower=76,
                                              equal=0, undefined=16))

    def test_all_scenarios(self):
        for n,s,d,p in product(range(1,7), range(2,7), DEADLINES, PAUSES):
            report = compare(n,s,d,p)
            self.assertFalse(report["physical_energy_eligible"])
            for row in report["rows"]:
                tasks = row["requests"]
                self.assertEqual(len({r["task"] for r in tasks}), n+1)
                self.assertEqual(row["qualified"],sum(r["end"] <= r["due"]+r["deadline"] for r in tasks))
                self.assertEqual(row["simulated_j"],16+2*n+4*(row["policy"]=="Rebuild"))
                for slot in range(s):
                    intervals = [(0 if r["task"]=="parent" and row["policy"]=="Retain" else r["start"],
                                  r["end"]) for r in tasks if r["slot"]==slot]
                    intervals.sort()
                    for (_,a),(b,_) in zip(intervals,intervals[1:]):
                        self.assertLessEqual(a,b)

    def test_frozen_figures(self):
        docs = Path(__file__).resolve().parents[1]/"docs"
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)/"study"
            export(compare(),directory)
            for name in ("comparison","capacity"):
                chart = (directory/f"{name}.svg").read_text(encoding="utf-8")
                self.assertEqual(chart,(docs/f"memory-{name}.svg").read_text(encoding="utf-8"))
                self.assertIn("Synthetic",ElementTree.fromstring(chart).get("aria-label"))
            self.assertEqual(json.loads((directory/"result.json").read_bytes()),compare())
            with self.assertRaises(FileExistsError):
                export(compare(),directory)
