"""Check the public CPU tables, their charts and the directions of the claims."""

from pathlib import Path
import runpy
import unittest
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
api = runpy.run_path(str(ROOT / "tools/draw_evidence.py"))
read_tables = api["edge_tables"]
study = (ROOT / "docs/research-progress.md").read_text(encoding="utf8")


class FirstToken(unittest.TestCase):
    def test_paired_admissions(self):
        svg = dict(api["cpu_figures"]())["figures/admission-tradeoff"]
        for marker in ("+138", "-95", "514 gained a place. 471 lost one. Net gain of 43."):
            self.assertIn(marker, svg)
        self.assertIn("43 more requests", study)
        self.assertIn("471 previously admitted", (ROOT / "README.md").read_text(encoding="utf8"))
        from unittest.mock import patch
        changed = study.replace("| 166 | 28 |", "| 167 | 28 |")
        self.assertNotEqual(study, changed)
        with patch.object(Path, "read_text", return_value=changed):
            with self.assertRaisesRegex(ValueError, "Inconsistent admissions"):
                next(api["cpu_figures"]())

    def test_shared_model(self):
        from unittest.mock import patch
        for original, changed, message in [
            ("| Cache key repair | 5 | 0 | 1 |", "| Cache key repair | 5 | 0 | 2 |", "Inconsistent review totals"),
            ("| 120 | 30 | 37.7 | 0 |", "| 120 | 30 | 37.7 | 1 |", "Invalid time bin"),
        ]:
            self.assertIn(original, study)
            with patch.object(Path, "read_text", return_value=study.replace(original, changed)):
                with self.assertRaisesRegex(ValueError, message):
                    list(api["cpu_figures"]())

    def test_meter_uncertainty(self):
        from unittest.mock import patch
        for new in ("| 4978 | 194 | 614 |", "| 4978 | 193 | 613 |"):
            broken = study.replace("| 4978 | 193 | 614 |", new)
            self.assertNotEqual(broken, study)
            with patch.object(Path, "read_text", return_value=broken):
                with self.assertRaisesRegex(ValueError, "Invalid switch counts"):
                    list(api["cpu_figures"]())

    def test_fireworks(self):
        from unittest.mock import patch
        for old, new in (("0.0013345 |", "0.8 |"), ("3,184 | 3,184", "3,184 | 3,180"),
                         ("including 48 abstentions.", "including 47 abstentions.")):
            broken = study.replace(old, new)
            self.assertNotEqual(study, broken)
            with patch.object(Path, "read_text", return_value=broken):
                with self.assertRaisesRegex(ValueError, "Invalid Fireworks"):
                    list(api["cpu_figures"]())

    def test_review_priority(self):
        from unittest.mock import patch
        for replacement in ("| 65 | 143 | 134 |", "| 64 | 143 | 144 |"):
            broken = study.replace("| 64 | 143 | 134 |", replacement)
            self.assertNotEqual(study, broken)
            with patch.object(Path, "read_text", return_value=broken):
                with self.assertRaisesRegex(ValueError, "Invalid priority"):
                    list(api["cpu_figures"]())

    def test_early_review(self):
        from unittest.mock import patch
        broken = study.replace("| 70 | 48 |", "| 70 | 71 |")
        self.assertNotEqual(study, broken)
        with patch.object(Path, "read_text", return_value=broken):
            with self.assertRaisesRegex(ValueError, "Invalid early review"):
                list(api["cpu_figures"]())

    def test_route_totals(self):
        from unittest.mock import patch
        prefix = "| Run | Pairs | Right twice |"
        row = study.split(prefix)[1].splitlines()[2]
        fields = row.split("|")
        fields[3] = " 999 "
        with patch.object(Path, "read_text", return_value=study.replace(row, "|".join(fields))):
            with self.assertRaisesRegex(ValueError, "Invalid routing pairs"):
                list(api["cpu_figures"]())

    def test_figures(self):
        receipt, cache, pressure = read_tables(study)
        charts = dict(api["cpu_figures"]())
        for name in ("meter-uncertainty", "fireworks-pilot", "review-priority", "early-review", "route-revision", "team-review", "arm-timeline", "admission-tradeoff", "first-token-receipt", "prompt-reuse", "context-limit"):
            svg = charts["figures/" + name]
            self.assertEqual(svg, (ROOT / "docs/figures" / (name + ".svg")).read_text(encoding="utf8"))
            root = ET.fromstring(svg)
            self.assertEqual(root.get("role"), "img")
            for key in root.attrib["aria-labelledby"].split():
                self.assertTrue(root.find(f".//*[@id='{key}']").text)
            _, _, width, height = map(float, root.get("viewBox").split())
            for node in root.iter():
                if node.tag.endswith("}rect"):
                    self.assertLessEqual(float(node.get("x")) + float(node.get("width")), width)
                    self.assertLessEqual(float(node.get("y")) + float(node.get("height")), height)
                if node.tag.endswith("}text"):
                    self.assertTrue(0 <= float(node.get("x")) < width)
                    self.assertTrue(0 < float(node.get("y")) < height)

        svg = charts["figures/first-token-receipt"]
        readme = (ROOT / "README.md").read_text(encoding="utf8")
        for name, n, early, late, *_ in receipt[:-1]:
            self.assertIn(f"{int(name):,} tokens, {early:,} earlier and {late:,} later.", svg)
            self.assertIn(f">{late/n:.1%}<", svg)
        for value in (*receipt[-1][4:6], *receipt[-2][6:8]):
            self.assertIn(f"{value:,.2f}", svg)
            self.assertIn(f"{value:,.2f}", readme)
        for text in (readme, study, svg):
            self.assertIn(f"{receipt[-2][3]} of {receipt[-2][1]}", text)

        svg = charts["figures/prompt-reuse"]
        for name, n, hits, tokens, detailed, light, correct in cache:
            self.assertIn(f"{tokens:,} prompt tokens processed, {hits} hits", svg)
            for ms in (detailed, light):
                self.assertIn(f">{ms:.2f} ms<", svg)
        saved = cache[0][3] - cache[-1][3]
        self.assertIn(f"{saved:,} of {cache[0][3]:,}", study)
        self.assertIn(f"{saved/cache[0][3]:.1%}", svg)

        svg = charts["figures/context-limit"]
        for length, size, n, ram, file, a, b, correct in pressure:
            self.assertIn(f"{length:,} tokens, {size} MiB prompt KV.", svg)
            self.assertIn(f"{ram} of {n} finished in RAM and {file} of {n} with a file", svg)
            for value in (a, b):
                self.assertIn(f">{value:,} ms<", svg)
        for value in pressure[-1][5:7]:
            self.assertIn(f"{value:,} ms", readme)

    def test_bad_aggregates_and_reversed_claims(self):
        for before, after in (
            ("| 128 | 1152 |", "| 128 | 1151 |"),
            ("| 27 | 69 |", "| 69 | 27 |"),
            ("| 2095 | 977 |", "| 2094 | 978 |"),
            ("| 99.58 |", "| NaN |"),
            ("| 1765.87 |", "| inf |"),
            ("| 1765.87 |", "| 1265.87 |"),
            ("| 512 KiB |", "| 12 MiB |"),
            ("| 611 |", "| 769 |"),
            ("| 946176 |", "| 946175 |"),
            ("| 0.59 |", "| 0.00 |"),
            ("| 0.70 | 766 |", "| 0.70 | 768 |"),
            ("| 32768 | 8 |", "| 32768 | 16 |"),
            ("| 65536 | 16 | 2 | 0 |", "| 65536 | 16 | 2 | 2 |"),
            ("| 237 | 1654 | 0 |", "| 1654 | 237 | 0 |"),
            ("| 237 | 1654 | 0 |", "| 237 | 1654 | 2 |"),
            ("| 11755 | −111 |", "| 11755 | +111 |"),
            ("| 11592 | +21 |", "| 11550 | −21 |"),
        ):
            self.assertEqual(study.count(before), 1)
            with self.subTest(value=after), self.assertRaises(ValueError):
                read_tables(study.replace(before, after))
        with self.assertRaises(ValueError):
            read_tables(study + study)
