"""Check the four invented cinema calls and every view of the same log."""
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / "verification/reply_order.html").read_text(encoding="utf8")


class CinemaLog(unittest.TestCase):
    def test_self_contained(self):
        self.assertIn("default-src 'none'", PAGE)
        for external in ("http:", "https:", "fetch(", " src="):
            self.assertNotIn(external, PAGE)

    @unittest.skipUnless(shutil.which("node"), "Node.js required for the timeline calculations")
    def test_order_and_missing_evidence(self):
        # Run the browser's own calculation. Expected rows below are in dispatch order.
        cases = list(product((True, False), (True, False), ("sent", "arrival")))
        script = PAGE.split('<script id="model">')[1].split("</script>")[0]
        script += f"console.log(JSON.stringify({json.dumps(cases)}.map(args => readLog(...args))));"
        views = json.loads(subprocess.check_output(["node", "-"], input=script.encode()))
        self.assertEqual(len(views), 8)

        for (text, receipt, order), view in zip(cases, views):
            with self.subTest(text=text, receipt=receipt, order=order):
                expected = [
                    ("Box office", 0, 90, 90, 2, "wrong"),
                    ("Usher", 10, 40, 30, 2 if text else None, "wrong" if text else "unknown"),
                    ("Projection", 20, 30, 10, 1, "right"),
                    ("Sign", 50, 80, 30, 2, "wrong"),
                ]
                keys = ("agent", "sent", "arrival", "elapsed", "hall", "grade")
                rows = [dict(zip(keys, values)) for values in expected]
                sequence = [0, 1, 2, 3] if order == "sent" else [2, 1, 3, 0]
                self.assertEqual(view["rows"], [rows[i] for i in sequence])
                self.assertEqual(view["first"], rows[1 if text else 3])
                handoff = {"from": "Usher", "to": "Sign", "at": 50}
                self.assertEqual(view["receipt"], handoff if receipt else None)
