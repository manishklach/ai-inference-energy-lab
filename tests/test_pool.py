import unittest

from energybench.traffic import aggregate_jqa


class Pool(unittest.TestCase):
    row = dict(domain="simulation", eligible_j=10, qualified=2)

    def test_disjoint(self):
        a = self.row
        self.assertEqual(aggregate_jqa([a, dict(a, qualified=0)]), 10)
        self.assertEqual(aggregate_jqa([dict(a, eligible_j=0)]), 0)
        for field in ("eligible_j", "qualified"):
            self.assertIsNone(aggregate_jqa([dict(a, **{field: None}), a]))
        self.assertIsNone(aggregate_jqa([dict(a, qualified=0, offered=0)]))

    def test_invalid_even_after_unknown(self):
        for field, values in (
            ("eligible_j", [-1, float("nan"), float("inf"), True, "0"]),
            ("qualified", [True, 0.5, -1, float("inf"), "2"]),
            ("offered", [True, -1, 1, 2.5, None]),
            ("domain", ["", None, []]),
        ):
            for val in values:
                row = dict(self.row, **{field: val})
                for prefix in ([], [dict(self.row, qualified=None)]):
                    with (
                        self.subTest(row=row, prefix=prefix),
                        self.assertRaises(ValueError),
                    ):
                        aggregate_jqa(prefix + [row])

    def test_malformed_and_overflow(self):
        a = dict(self.row, eligible_j=1e308)
        for rows in (
            [],
            [{}],
            [None],
            [a, dict(a, domain="board")],
            [a, a],
            [a, dict(a, qualified=None)],
            [dict(a, eligible_j=10**500)],
        ):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                aggregate_jqa(rows)
