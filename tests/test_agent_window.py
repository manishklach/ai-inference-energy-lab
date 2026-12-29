"""Check published arithmetic separately from the synthetic sorter exercise."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PublicRates(unittest.TestCase):
    def test_full_window(self):
        data = json.loads((ROOT / "docs/figures/sustained.json").read_bytes())
        progress = (ROOT / "docs/research-progress.md").read_text(encoding="utf8")
        final = data["team_votes"][-1]
        self.assertEqual(data["total"], 24 * final["n"] + data["unpaired_valid"])
        self.assertEqual(data["total"], sum(m["completed"] for m in data["minutes"]))
        for label, n in [
            ("Valid replies", data["total"]),
            ("Complete team updates", final["n"]),
            ("Feasible final plans", final["exact"] + final["other"]),
            ("Cheapest feasible final plans", final["exact"]),
        ]:
            rate = n * 60 / data["seconds"]
            self.assertIn(f"| {label} | {n} | {rate:.2f} |", progress)


class SyntheticSorter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.exe = Path(folder.name) / ("sorter.exe" if sys.platform == "win32" else "sorter")
        source = str(ROOT / "examples/agent_window.c")
        cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
        if cc:
            command = [cc, "-std=c11", "-Wall", "-Wextra", "-pedantic", source, "-o", cls.exe]
        elif shutil.which("cl"):
            command = ["cl", "/nologo", "/std:c11", "/W4", source, f"/Fe{cls.exe}"]
        else:
            raise unittest.SkipTest("Install a C11 compiler for the sorter exercise")
        subprocess.run(command, cwd=folder.name, check=True)

    def replay(self, *args):
        text = subprocess.check_output([self.exe, *args], text=True)
        self.assertIn("SYNTHETIC", text)
        return " ".join(text.split())

    def test_recovery_without_more_correct_picks(self):
        first = self.replay("60")
        full = self.replay("120")
        self.assertEqual(full, self.replay())
        self.assertIn("Replies 9 Complete 3 Correct 2 Partial 0", first)
        self.assertIn("Per minute Replies 9.00 Complete 3.00 Correct 2.00", first)
        self.assertIn("Replies 14 Complete 3 Correct 2 Partial 3", full)
        self.assertIn("Per minute Replies 7.00 Complete 1.50 Correct 1.00", full)
        self.assertIn("4 N? NE missing evidence at pick", full)
        self.assertIn("5 SW -- awaiting pick", full)
        self.assertIn("6 N? -- awaiting pick", full)
        self.assertIn("Longest gap between replies 52 s", full)
        self.assertIn("Time since last reply 9 s", full)
        self.assertIn("Time since last correct pick 82 s", full)

    def test_exclusive_cutoff_and_wrong_pick(self):
        self.assertIn("Replies 5 Complete 1 Correct 1 Partial 1", self.replay("24"))
        self.assertIn("Replies 6 Complete 2 Correct 1 Partial 0", self.replay("25"))
        self.assertIn("2 SW SE wrong", self.replay("25"))

    def test_sparse_windows(self):
        empty = self.replay("1")
        self.assertIn("Replies 0 Complete 0 Correct 0 Partial 0", empty)
        self.assertNotIn("Time since", empty)
        single = self.replay("5")
        self.assertNotIn("Longest gap", single)
        self.assertIn("Time since last reply 1 s", single)

    def test_invalid_window(self):
        for value in ("0", "-1", "121", "1.5", "10s", ""):
            with self.subTest(value=value):
                result = subprocess.run([self.exe, value], capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b"")
