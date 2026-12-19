"""Explore the effect of a shared cutoff on two invented power traces."""

import argparse
from fractions import Fraction

# Each pair is (elapsed seconds, watts). Power is linear between knots.
TRACES = {
    "A": ((0, 6), (2, 6), (6, 6), (8, 2), (10, 2)),
    "B": ((0, 9), (2, 9), (4, 2), (10, 2)),
}
LAST_REPLY = 2
QUALIFIED = 2


def joules(trace, stop):
    """Integrate a clipped piecewise-linear trace with exact rational arithmetic."""
    if not trace[0][0] == 0 <= stop <= trace[-1][0]:
        raise ValueError("cutoff outside trace support")
    total = Fraction(0)
    for (left, a), (right, b) in zip(trace, trace[1:]):
        if left >= right:
            raise ValueError("time must increase")
        width = min(stop, right) - left
        if width > 0:
            endpoint = a + Fraction((b - a) * width, right - left)
            total += (a + endpoint) * width / 2
    return total


def compare(stop):
    if stop < LAST_REPLY:
        raise ValueError("both services must finish")
    a, b = (joules(TRACES[key], stop) for key in ("A", "B"))
    return a, b, "tie" if a == b else ("A" if a < b else "B")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seconds", type=Fraction, nargs="*", help="shared cutoff in [2, 10]")
    args = parser.parse_args()
    try:
        rows = [(t, *compare(t)) for t in args.seconds or (2, 4, Fraction(21, 4), 6, 8, 10)]
    except ValueError as exc:
        parser.error(str(exc))
    print("Synthetic only | two qualified answers per service | linear interpolation")
    print("seconds  A(J)  B(J)  A(J/answer)  B(J/answer)  lower gross")
    for t, a, b, lower in rows:
        print(f"{str(t):>7} {str(a):>5} {str(b):>5} {str(a/QUALIFIED):>12} "
              f"{str(b/QUALIFIED):>12}  {lower}")


if __name__ == "__main__":
    main()
