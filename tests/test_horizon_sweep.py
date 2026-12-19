import runpy
import unittest
from fractions import Fraction
from pathlib import Path

sweep = runpy.run_path(str(Path(__file__).resolve().parents[1] / "tools/horizon_sweep.py"))
compare = sweep["compare"]


class HorizonTest(unittest.TestCase):
    def test_change_of_order(self):
        self.assertEqual(compare(2), (12, 18, "A"))
        self.assertEqual(compare(4), (24, 29, "A"))
        self.assertEqual(compare(Fraction(21, 4)), (Fraction(63, 2), Fraction(63, 2), "tie"))
        self.assertEqual(compare(10), (48, 41, "B"))

    def test_clip_on_slope(self):
        self.assertEqual(compare(3)[1], Fraction(101, 4))

    def test_common_support(self):
        for cutoff in (1, 11):
            with self.assertRaises(ValueError):
                compare(cutoff)


if __name__ == "__main__":
    unittest.main()
