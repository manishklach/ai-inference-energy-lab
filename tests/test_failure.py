import json
from pathlib import Path
import unittest

from tools.audit_failure import replay, verify


class FailureReplay(unittest.TestCase):
    def test_accounting(self):
        raw = Path("examples/failure.json").read_bytes()
        self.assertIsNone(verify(raw)["failed_board_j"])
        with self.assertRaises(ValueError):
            verify(raw + b" ")
        rows = json.loads(raw)
        for bad in [rows * 2, rows[1:], [dict(rows[0], seconds=-1)],
                    [dict(rows[0], coverage=True)], [dict(rows[0], board_j=float("nan"))]]:
            with self.assertRaises(ValueError):
                replay(bad)
        rows[0].update(coverage=True, board_j=100)
        self.assertEqual(replay(rows)["failed_board_j"], 500)
