from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from tools.audit_useful_work import audit, replay, score, verify
from tools.useful_work_demo import generate


class UsefulWork(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(json.dumps(generate()))

    def test_deadline(self):
        b = self.record["services"]["B"]
        q = b["requests"][9]
        tokens = b["outputs"]["10"]
        self.assertTrue(score(q, tokens, 550)[2])
        self.assertFalse(
            score(dict(q, completion_ns=q["completion_ns"] + 1), tokens, 550)[2]
        )
        self.assertFalse(score(q, [[42, False], [99, True]], 550)[2])
        for delta in (0, 1):
            row = dict(q, first_ns=q["due_ns"] + 200_000_000 + delta)
            self.assertEqual(score(row, tokens, 550)[2], delta == 0)

    def test_replay(self):
        original = deepcopy(self.record)
        a, b = replay(audit(self.record), 500).values()
        self.assertEqual((a["jqa"], b["jqa"]), (10, 96 / 9))
        alt = replay(self.record, 550)
        self.assertEqual(alt["A"]["changed"], [])
        self.assertEqual(alt["B"]["changed"], [10])
        self.assertEqual(alt["B"]["jqa"], 9.6)
        self.assertIsNone(replay(self.record, 399)["A"]["jqa"])
        self.assertEqual(self.record, original)

    def test_semantic_mutations_without_pin(self):
        for mutate in (
            lambda r: r["requests"].pop(),
            lambda r: r["requests"][2].update(id=2),
            lambda r: r["requests"][0].update(due_ns=1),
            lambda r: r.update(deadline_ms=550),
            lambda r: r.update(eligible_j=90),
            lambda r: r["board_observation"].update(end_mj=99000),
            lambda r: r["board_observation"]["samples"][1].update(power_mw=0),
            lambda r: r["outputs"]["1"][0].__setitem__(0, 3),
            lambda r: r.update(qualified=12),
        ):
            d = deepcopy(self.record)
            mutate(d["services"]["B"])
            with self.assertRaises(ValueError):
                audit(d)

    def test_command(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "record.json"
            cmd = [sys.executable, "-I", "tools/useful_work_demo.py", "--out"]
            for file in (path, path.with_suffix(".copy")):
                subprocess.run(cmd + [file], check=True, capture_output=True)
                self.assertEqual(verify(file), self.record)
            self.assertNotEqual(
                subprocess.run(cmd + [path], capture_output=True).returncode, 0
            )
            verify(path)
            subprocess.run(
                [sys.executable, "-I", "tools/draw_useful_work.py", path, "--check"],
                check=True,
            )
            path.write_bytes(path.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "digest"):
                verify(path)
