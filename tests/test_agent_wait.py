"""Check the public comparison and figure without requiring a private trace."""
from pathlib import Path
import runpy
import unittest
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
api = runpy.run_path(str(ROOT / "tools/draw_evidence.py"))
read_rows = api["agent_wait_rows"]
study = (ROOT / "docs/research-progress.md").read_text(encoding="utf8")


class TestAgentWait(unittest.TestCase):
    def test_published_comparison(self):
        readme = (ROOT / "README.md").read_text(encoding="utf8")
        svg = dict(api["cpu_figures"]())["figures/agent-wait"]
        self.assertEqual(svg, (ROOT / "docs/figures/agent-wait.svg").read_text(encoding="utf8"))
        root = ET.fromstring(svg)
        self.assertEqual(root.get("role"), "img")
        for name in root.attrib["aria-labelledby"].split():
            self.assertTrue(root.find(f".//*[@id='{name}']").text)
        for run, pairs, total, poll, wait, p, w, wins in read_rows(study):
            change = f"{(poll-wait)/poll:.2%}"
            for document in (svg, readme, study):
                self.assertIn(change, document)
            for count in (p, w):
                self.assertIn(f"{count} ({count/total:.2%})", svg)
            self.assertIn(f"{wins} of {pairs}", svg)
            self.assertIn(f"{wins} of {pairs}", study)
            self.assertIn(f"{p-w} fewer" if p > w else f"{w-p} more", svg)

    def test_reject_invalid_counts_and_claim_reversals(self):
        for old, new in (
            ("| Main | 120 |", "| Repeat | 120 |"),
            ("| 2880 |", "| 2800 |"),
            ("| 135.334 |", "| NaN |"),
            ("| 82.065 |", "| 140 |"),
            ("| 100 | 21 | 111 |", "| 100 | 21 | 121 |"),
            ("| 15 | 19 | 36 |", "| 15 | 961 | 36 |"),
            ("| 15 | 19 | 36 |", "| 19 | 15 | 36 |"),
        ):
            with self.subTest(change=new), self.assertRaises(ValueError):
                read_rows(study.replace(old, new))
        with self.assertRaises(ValueError):
            read_rows(study + study)
