"""Cross-check the offline teaching chart and its exports against ev-open/1."""
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "verification"
REF = runpy.run_path(str(KIT / "reference.py"))
PAGE = (KIT / "deadlines.html").read_text(encoding="utf8")


def render(script):
    node = shutil.which("node")
    if not node:
        raise unittest.SkipTest("Node.js required to run the page arithmetic")
    model = PAGE.split('<script id="model">')[1].split("</script>")[0]
    return subprocess.check_output([node, "-"], input=(model + script).encode()).decode()


class StreamingDeadlines(unittest.TestCase):
    def test_offline_preview(self):
        self.assertIn("default-src 'none'", PAGE)
        self.assertNotIn("fetch(", PAGE)
        svg = render("process.stdout.write(chart(score(example(30,90))))")
        preview = ROOT / "docs/figures/streaming-deadlines.svg"
        self.assertEqual(svg, preview.read_text(encoding="utf8"))

    def test_exported_presets(self):
        guide = (KIT / "README.md").read_text(encoding="utf8")
        for start, finish, q, ratio in [(30, 90, 1, [36, 5]), (31, 91, 3, [12, 5])]:
            raw = render(f"process.stdout.write(JSON.stringify(example({start},{finish})))").encode()
            pin = hashlib.sha256(raw).hexdigest()
            self.assertIn(f"replies-{start}-{finish}.json --pin {pin}", guide)
            window = REF["audit"](raw, pin)["windows"][0]
            self.assertEqual((window["qualified"], window["jqa"]), (q, ratio))
            self.assertEqual(window["service"], "FAIL")
            self.assertEqual((window["gross_mj"], window["correct"]), (7200, 3))

    def test_every_slider_pair(self):
        # Keep one copy of the fixed window. Only the two scoring limits vary.
        data = json.loads(render("""
          const scores = [];
          for (let a = 0; a <= 60; a++) for (let b = 60; b <= 120; b++) {
            const {count, jqa} = score(example(a, b));
            scores.push([a, b, count, jqa]);
          }
          process.stdout.write(JSON.stringify([example(30, 90), scores]));
        """))
        envelope, scores = data
        self.assertEqual(len(scores), 61 * 61)
        w = envelope["windows"][0]
        for a, b, count, jqa in scores:
            w["contract"].update(ttft=a, deadline=b)
            expected = REF["window"](w)
            ratio = expected["jqa"]
            self.assertEqual(count, expected["qualified"], (a, b))
            self.assertEqual(jqa, ratio[0] / ratio[1] if ratio else None, (a, b))
