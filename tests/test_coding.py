import json
import unittest
from pathlib import Path
from tools.audit_coding import replay, figure

ROOT = Path(__file__).resolve().parents[1] / "examples/coding"


class Coding(unittest.TestCase):
    def setUp(self):
        self.task = json.loads((ROOT / "task.json").read_bytes())

    def test_repair(self):
        self.assertEqual(replay(self.task)["simulated_whole_task_jqt"], 8)
        self.assertEqual(figure(self.task["events"]), (ROOT / "task.svg").read_text(encoding="utf8"))

    def test_attacks(self):
        for change in (lambda e: e.pop(1), lambda e: e[4].update({"pass": True}),
                       lambda e: e[0].update(parents=["terminal"]),
                       lambda e: e[1].update(id="spec"), lambda e: e[9].update(ms=[1, 2])):
            task = json.loads(json.dumps(self.task))
            change(task["events"])
            with self.assertRaises(ValueError):
                replay(task)

    def test_artifact(self):
        self.task["artifacts"][-1]["source"] = "return True"
        with self.assertRaises(ValueError):
            replay(self.task)

    def test_lost_retry_energy(self):
        self.task["gpu"].pop(0)
        with self.assertRaises(ValueError):
            replay(self.task)
