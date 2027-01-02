"""Offline agreement checks for the synthetic stream illustration."""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "verification"
PAGE = (KIT / "stream.html").read_text(encoding="utf8")


def expected():
    for repair in (0, 1):
        for first in range(10, 41, 5):
            for end in range(40, 101, 5):
                for sku, cost, offsets in (
                    ("A", 12, [(20, 60), (25, 75), (30, 90)]),
                    ("B", 10, [(15, 50), (20, 60), (25, 70)]),
                ):
                    n = sum(a <= first and b <= end and
                            (sku == "A" or i != 2 or repair == 1)
                            for i, (a, b) in enumerate(offsets))
                    yield [repair, first, end, sku, cost, n]


class Inspector(unittest.TestCase):
    def test_figure(self):
        path = "docs/figures/qualified-stream.svg"
        svg = ElementTree.parse(ROOT / path).getroot()
        self.assertIn(path, (ROOT / "README.md").read_text(encoding="utf8"))
        self.assertEqual(svg.get("role"), "img")
        for key in svg.attrib["aria-labelledby"].split():
            self.assertTrue(svg.find(f".//*[@id='{key}']").text)
        self.assertIn("default-src 'none'", PAGE)
        self.assertNotIn("fetch(", PAGE)
        self.assertEqual(len(list(expected())), 364)

    @unittest.skipUnless(shutil.which("cc"), "C compiler unavailable")
    def test_c_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = str(Path(tmp) / "check")
            subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror",
                            str(KIT / "stream_check.c"), "-o", exe], check=True)
            table = subprocess.check_output([exe], text=True)
        rows = list(csv.reader(table.splitlines()))[1:]
        self.assertEqual([[v if j == 3 else int(v) for j, v in enumerate(r)]
                          for r in rows], list(expected()))

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_browser_math(self):
        js = PAGE.split('<script id="model">')[1].split("</script>")[0]
        js += """
const rows=[];
for (let p=0;p<2;p++) for(let a=10;a<=40;a+=5) for(let b=40;b<=100;b+=5)
  for(const x of evaluate(a,b,p)) rows.push([p,a,b,x.name,x.j,x.n,x.price]);
console.log(JSON.stringify(rows));
"""
        rows = json.loads(subprocess.check_output(["node", "-e", js]))
        self.assertEqual(rows, [r+[r[4]/r[5] if r[5] else None] for r in expected()])
