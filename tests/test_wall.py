"""Optional real scheduler exercise. Set TRAFFIC_WALL=1. No hardware backend."""

import os, time, unittest
from energybench.traffic import run, Clock
from energybench.protocol import freeze
from engine_types import TokenEvent


class StandIn:
    runtime = {"kind": "cpu-clock-control"}
    inputs = [[1]] * 9

    def add_request(self, r):
        self.r = r

    def step(self):
        time.sleep(0.03)
        return [TokenEvent(self.r.req_id, 151645, True)]

    def has_unfinished(self):
        return False


@unittest.skipUnless(os.getenv("TRAFFIC_WALL") == "1", "54 s clock integration")
class Wall(unittest.TestCase):
    def test_wall(self):
        for mode in ("bursts", "even", "back-to-back"):
            t = run(freeze(mode), StandIn(), Clock())
            rows = t["requests"]
            self.assertEqual(len(rows), 9)
            self.assertTrue(
                all(
                    r["status"] == "complete" and r["arrival_ns"] >= r["due_ns"]
                    for r in rows
                )
            )
            self.assertGreaterEqual(t["end_ns"] - t["origin_ns"], 18_000_000_000)
            if mode == "bursts":
                self.assertLess(rows[2]["arrival_ns"], rows[0]["end_ns"])
            if mode == "back-to-back":
                self.assertTrue(
                    all(y["arrival_ns"] >= x["end_ns"] for x, y in zip(rows, rows[1:]))
                )
