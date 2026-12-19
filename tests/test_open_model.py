import runpy, unittest
from pathlib import Path

model = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "verification/model.py")
)


class ModelTests(unittest.TestCase):
    def test_bounds(self):
        self.assertEqual(
            model["explore"](),
            dict(
                states=3136,
                legal=4464,
                rejected=127248,
                max_depth=8,
                service=dict(PASS=25, FAIL=2511, UNKNOWN=600),
            ),
        )

    def test_mutant_witnesses(self):
        self.assertEqual(
            model["mutants"](),
            dict(boundary=4, late=5, weighted=15000, **{"lost-id": ["0", "0"]}),
        )

    def test_rejected_edges(self):
        start = ((), ())
        step = model["step"]
        self.assertIsNone(step(start, 0, "dispatch", 0))
        canceled = step(start, 0, "canceled", 1)
        self.assertIsNone(step(canceled, 0, "unserved", 1))
        self.assertIsNone(step(canceled, 1, "admit", 0))
