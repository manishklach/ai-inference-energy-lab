"""Verify the public counts, diagrams and two independent calculators offline."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / "verification/outcome_lab.html").read_text(encoding="utf8")
SOURCE = json.loads((ROOT / "docs/figures/sustained.json").read_bytes())
PAIRS = (("proposal_review", 0, 1), ("review_decision", 1, 2), ("proposal_decision", 0, 2))


def script(tag):
    return PAGE.split(tag, 1)[1].split("</script>", 1)[0]


def views():
    for key, i, j in PAIRS:
        for stages, transitions in (("stages", "transitions"), ("team_votes", "plurality_transitions")):
            before, after = (SOURCE[stages][k]["exact"] for k in (i, j))
            yield before, after, SOURCE[transitions][key]


class OutcomeLab(unittest.TestCase):
    def test_frozen_aggregate(self):
        self.assertIn("default-src 'none'", PAGE)
        for word in ("fetch(", "http:", "https:", "<script src="):
            self.assertNotIn(word, PAGE)
        subset = json.loads(script('<script id="data" type="application/json">'))
        keys = ("stages", "team_votes", "transitions", "plurality_transitions")
        self.assertEqual(subset, {k: SOURCE[k] for k in keys})
        self.assertEqual(SOURCE["update_range"], [2, 2])
        self.assertEqual(SOURCE["seconds"], 1200)
        for a, b, t in views():
            self.assertEqual(a + t["corrected"] - t["regressed"], b)
            self.assertGreaterEqual(t["changed"], t["corrected"] + t["regressed"])

    def test_figures(self):
        def load(name):
            return ET.parse(ROOT / "docs/figures" / name).getroot()

        shape = "{http://www.w3.org/2000/svg}"
        fig = load("decision-shift.svg")
        t = SOURCE["transitions"]["review_decision"]
        group = SOURCE["team_votes"][2]
        self.assertEqual(SOURCE["plurality_transitions"]["review_decision"]["changed"], 0)
        bars = fig.findall("./" + shape + "g/" + shape + "rect")
        for height, counts in (
            ("39", [t["corrected"], t["regressed"], t["changed"] - t["corrected"] - t["regressed"]]),
            ("20", [group["exact"], group["infeasible"], group["other"]]),
        ):
            fills = [r.get("fill") for r in bars if r.get("height") == height]
            self.assertEqual([fills.count(c) for c in ("#64e3cb", "url(#hatch)", "#90a6df")], counts)
            self.assertEqual(len(fills), sum(counts))
        rows = load("outcome-energy.svg").findall(shape + "g")[1:]
        self.assertEqual(len(rows), 6)
        for (a, b, _), row in zip(views(), rows):
            change = 105 * a / b - 100
            self.assertIn(f"{a} → {b}", list(row.itertext()))
            self.assertIn(f"{change:+.2f}%", list(row.itertext()))
            self.assertEqual(row.find(shape + "circle").get("cx"), f"{720 + change * 34:.2f}")

    @unittest.skipUnless(shutil.which("node"), "Node.js needed for browser arithmetic")
    def test_offline_model(self):
        js = script('<script id="model">') + "\nconst data=" + script(
            '<script id="data" type="application/json">') + ";\n" + """
        const rows=[];
        for(let i=0;i<3;i++)for(const unit of ['roles','teams']){
          const c=comparison(data,unit,i);
          rows.push([c,energy(c.a.exact,c.b.exact,500)]);
        }
        if(energy(0,1,0)!==null || energy(8,9,1250).delta!==0)process.exit(2);
        data.transitions.review_decision.corrected++;
        let caught=false;
        try{comparison(data,'roles',1)}catch(e){caught=true}
        if(!caught)process.exit(3);
        console.log(JSON.stringify(rows))
        """
        rows = json.loads(subprocess.check_output(["node", "-"], input=js.encode()))
        self.assertEqual(len(rows), 6)
        for (a, b, t), (r, m) in zip(views(), rows):
            self.assertEqual(r["right"] + r["lost"], a)
            self.assertEqual(r["right"] + r["fixed"], b)
            self.assertEqual(r["right"] + r["fixed"] + r["lost"] + r["wrong"], t["n"])
            self.assertEqual(r["changed"], t["changed"])
            self.assertAlmostEqual(m["delta"], 105 * a / b - 100)
            self.assertAlmostEqual(m["limit"], 100 * (b / a - 1))

    @unittest.skipUnless(shutil.which("cc"), "C11 compiler required")
    def test_c_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "outcome"
            subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror",
                            ROOT / "verification/outcome.c", "-o", exe], check=True)
            for a, b, _ in views():
                for bp in (0, 151, 152, 500, 1249, 1250, 1251, 10000):
                    out = subprocess.check_output([exe, str(a), str(b), str(bp)], text=True)
                    x, y = (10000 + bp) * a, 10000 * b
                    expected = "TIE" if x == y else "HIGHER" if x > y else "LOWER"
                    self.assertEqual(out, f"{expected} break_even_pct={100 * (b - a) / a:.6f} "
                                     f"energy_per_exact_change_pct={100 * (x - y) / y:.6f}\n")
            for args in (("0", "1"), ("1", "0")):
                self.assertTrue(subprocess.check_output([exe, *args, "0"]).startswith(b"UNDEFINED"))
            for arg in ("-1", "1.2", "10001", "nan", "1e3", "", "999999999999999999999999"):
                result = subprocess.run([exe, "8", "9", arg], capture_output=True)
                self.assertEqual(result.returncode, 2)
