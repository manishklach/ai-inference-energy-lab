"""Check published arithmetic separately from the synthetic sorter exercise."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "verification/agent_window.html"


def dashboard(mode):
    """Run the same standalone arithmetic used by the browser for all 120 cutoffs."""
    node = shutil.which("node")
    if not node:
        raise unittest.SkipTest("Node.js required for the dashboard model")
    script = HTML.read_text(encoding="utf8").split('<script id="model">')[1].split("</script>")[0]
    command = script + """
    const runs = Array.from({length:120}, (_, i) => replay(i+1, process.argv[2]));
    process.stdout.write(JSON.stringify(runs));
    """
    return json.loads(subprocess.check_output([node, "-", mode], input=command.encode()))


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
        review, decision = data["stages"][-2:]
        changes = data["transitions"]["review_decision"]
        self.assertEqual(review["exact"] + changes["corrected"] - changes["regressed"],
                         decision["exact"])
        self.assertEqual((review["exact"], decision["exact"], changes["n"]), (66, 67, 256))
        self.assertEqual((changes["changed"], changes["corrected"], changes["regressed"]), (34, 9, 8))
        self.assertEqual(data["plurality_transitions"]["review_decision"]["changed"], 0)


class Dashboard(unittest.TestCase):
    def test_offline(self):
        html = HTML.read_text(encoding="utf8")
        self.assertIn("default-src 'none'", html)
        self.assertNotIn("http:", html)
        self.assertNotIn("https:", html)
        self.assertNotIn("fetch(", html)

    def test_lost_answer_preserves_receipts_and_unknown_grade(self):
        for full, lost in zip(dashboard("all"), dashboard("lost")):
            self.assertEqual(lost["replies"], full["replies"])
            self.assertEqual(lost["joules"], full["joules"])
            self.assertEqual(lost["complete"], full["complete"])
            self.assertEqual(lost["wrong"], full["wrong"])
            if full["end"] <= 38:
                self.assertEqual(lost, full)
            else:
                self.assertEqual((lost["correct"], lost["lost"], lost["wrong"]), (1, 1, 1))
                self.assertEqual(lost["rows"][2]["content"], "?")
                self.assertIsNone(lost["cost"])

    def test_meter_failure_preserves_answers(self):
        full = dashboard("all")
        for i, s in enumerate(full, start=1):
            joules = 2 * i + max(0, i - 60)
            self.assertEqual(s["joules"], joules)
            self.assertEqual(s["cost"], joules / s["correct"] if s["correct"] else None)
        for fault, first in (("gap", 61), ("reset", 90)):
            for clean, broken in zip(full, dashboard(fault)):
                self.assertEqual(clean["rows"], broken["rows"])
                self.assertEqual(clean["replies"], broken["replies"])
                if clean["end"] < first:
                    self.assertEqual(broken, clean)
                else:
                    self.assertIsNone(broken["joules"])
                    self.assertIsNone(broken["cost"])


class CExercise(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.exe = Path(folder.name) / (cls.program + (".exe" if sys.platform == "win32" else ""))
        source = str(ROOT / "examples" / (cls.program + ".c"))
        cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
        if cc:
            command = [cc, "-std=c11", "-Wall", "-Wextra", "-pedantic", source, "-o", cls.exe]
        elif shutil.which("cl"):
            command = ["cl", "/nologo", "/std:c11", "/W4", source, f"/Fe{cls.exe}"]
        else:
            raise unittest.SkipTest("Install a C11 compiler for the synthetic exercises")
        subprocess.run(command, cwd=folder.name, check=True)

class TideMeter(CExercise):
    program = "tide"

    def test_shared_meter(self):
        subprocess.run([self.exe, "--self-test"], check=True)
        figure = (ROOT / "docs/figures/tide-meter.svg").read_text(encoding="utf8")
        output = subprocess.check_output([self.exe, "--meter"], text=True)
        self.assertIn("Serial  TTFT 35.0 ms  KV 128/200  prefill 72  output 8", output)
        self.assertIn("Overlap  TTFT 15.0 ms  KV 128/200  prefill 72  output 8", output)
        self.assertIn("service 60 W  6.00 J  0.750 J/token  3.00 J/request", output)
        self.assertIn("service 120 W  7.20 J  0.900 J/token  3.60 J/request", output)
        for deadline, serial, overlap in [(49, None, None), (50, "6.40", None),
                                          (60, "6.40", "4.20"), (75, "6.40", "4.20"),
                                          (99, "6.40", "4.20"), (100, "3.20", "4.20")]:
            with self.subTest(deadline=deadline):
                text = subprocess.check_output([self.exe, "--meter", str(deadline)], text=True)
                windows = [s for s in text.splitlines() if s.startswith("window")]
                self.assertEqual(len(windows), 2)
                for row, total, expected in zip(windows, ["6.40", "8.40"], [serial, overlap]):
                    self.assertTrue(row.startswith(f"window {total} J"))
                    if expected is None:
                        self.assertTrue(row.endswith("J/qualified unavailable"))
                    else:
                        self.assertTrue(row.endswith(f"{expected} J/qualified"))
                        self.assertIn(f">{expected} J<", figure)


class SyntheticSorter(CExercise):
    program = "agent_window"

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

    def test_dashboard_matches_c_at_every_cutoff(self):
        for s in dashboard("all"):
            with self.subTest(end=s["end"]):
                actual = self.replay(str(s["end"]))
                self.assertIn(f"Replies {len(s['replies'])} Complete {s['complete']} "
                              f"Correct {s['correct']} Partial {s['partial']}", actual)
                if s["gap"] is not None:
                    self.assertIn(f"Longest gap between replies {s['gap']} s", actual)
                if s["since"] is not None:
                    self.assertIn(f"Time since last correct pick {s['since']} s", actual)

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
