"""Verify the offline illustration against original, pinned ev-open/1 cases."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "verification"
AUDIT = runpy.run_path(str(KIT / "reference.py"))["audit"]
EXPECTED = json.loads((KIT / "expected.json").read_bytes())
PAGE = (KIT / "pool.html").read_text(encoding="utf8")
MODEL = PAGE.split('<script id="model">')[1].split("</script>")[0]
RECORDS = json.loads(MODEL.split("const records = ")[1].split(";")[0])
FIGURE = ROOT / "docs/figures/pooled-answers.svg"


class PoolView(unittest.TestCase):
    def test_compact_records(self):
        self.assertIn("default-src 'none'", PAGE)
        self.assertNotIn("fetch(", PAGE)
        self.assertEqual(set(RECORDS), {"weighted", "keep-zero", "all-zero"})
        for name, record in RECORDS.items():
            with self.subTest(name=name):
                raw = (KIT / "cases" / (name + ".json")).read_bytes()
                self.assertEqual(AUDIT(raw, record["pin"]), EXPECTED[name])
                self.assertIn(f'value="{name}"', PAGE)
                windows = json.loads(raw)["windows"]
                self.assertEqual(len(record["rows"]), len(windows))
                for i, (line, w) in enumerate(zip(record["rows"], windows)):
                    c = w["contract"]
                    self.assertEqual((w["offset"], c["horizon"]), (10 * i, 10))
                    self.assertEqual((c["ttft"], c["deadline"]), (2, 4))
                    self.assertEqual(w["energy"], [dict(start=0, stop=10, mj=1000 * line[0])])
                    answers = {row["id"]: row for row in w["rows"]}
                    self.assertEqual(len(line) - 1, len(c["roster"]))
                    for j, request in enumerate(c["roster"]):
                        reply = answers[request["id"]]
                        self.assertEqual((j, 1), (request["input"], request["due"]))
                        self.assertEqual((3, 5), (reply["first"], reply["end"]))
                        self.assertEqual(line[j + 1], reply["answer"])

    def test_readme_example(self):
        readme = (ROOT / "README.md").read_text(encoding="utf8")
        case = "verification/cases/keep-zero.json --pin " + RECORDS["keep-zero"]["pin"]
        self.assertIn(case, readme)
        self.assertIn(FIGURE.relative_to(ROOT).as_posix(), readme)
        self.assertIn(f"all {len(EXPECTED)} synthetic cases", readme)

    def test_accessible_figure(self):
        svg = ET.parse(FIGURE).getroot()
        self.assertEqual(svg.get("role"), "img")
        for key in svg.attrib["aria-labelledby"].split():
            self.assertTrue(svg.find(f".//*[@id='{key}']").text)

    @unittest.skipUnless(shutil.which("node"), "Node.js needed for the browser calculation")
    def test_rendered_scores(self):
        code = MODEL + """
const views = {};
for (const [key, record] of Object.entries(records)) {
  const scorecard = score(record);
  views[key] = {...scorecard, svg:chart(scorecard)};
}
process.stdout.write(JSON.stringify(views));
"""
        views = json.loads(subprocess.check_output(["node", "-"], input=code.encode()))
        self.assertEqual(views["keep-zero"]["svg"], FIGURE.read_text(encoding="utf8"))
        for name, view in views.items():
            with self.subTest(name=name):
                report = EXPECTED[name]
                ratio = report["pool"]["jqa"]
                self.assertEqual(view["jqa"], ratio[0] / ratio[1] if ratio else None)
                self.assertEqual(view["gross"] * 1000, report["pool"]["gross_mj"])
                self.assertEqual(view["q"], report["pool"]["qualified"])
                self.assertEqual(len(view["windows"]), len(report["windows"]))
                for w, row in zip(view["windows"], report["windows"]):
                    self.assertEqual(w["service"], row["service"])
                    self.assertEqual(w["q"], row["qualified"])
                    self.assertEqual(sum(w["marks"]), row["correct"])
                    self.assertEqual(len(w["marks"]), row["timely"])
                    self.assertEqual(w["joules"] * 1000, row["gross_mj"])
