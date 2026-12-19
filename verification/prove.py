"""Optional SMT obligations. Print a legal witness before refuting each negation."""

from z3 import (
    And,
    Bools,
    Distinct,
    If,
    Implies,
    Ints,
    Not,
    Or,
    Solver,
    get_version_string,
    sat,
    unsat,
)
from itertools import permutations


def check(name, domain, branch, property):
    s = Solver()
    s.set(timeout=5000)
    s.add(domain, branch)
    outcome = s.check()
    if outcome != sat:
        raise AssertionError((name, "no legal witness", outcome))
    m = s.model()
    print(
        name, "SAT", *(str(k) + "=" + str(m[k]) for k in sorted(m, key=str)), flush=True
    )
    s = Solver()
    s.set(timeout=5000)
    s.add(domain, Not(property))
    result = s.check()
    if result != unsat:
        raise AssertionError(
            (name, result, s.model() if result == sat else s.reason_unknown())
        )
    print(name, "UNSAT")


def obligations():
    i, j = Ints("i j")
    right, other, returned, present = Bools("right other returned present")
    due, d, f, e, t, b, extra = Ints("due dispatch first end ttft limit extra")
    times = And(0 <= due, due <= d, d <= f, f <= e, 0 <= t, t <= b, extra >= 0)

    def qualify(limit):
        return And(returned, right, f <= due + t, e <= due + limit)

    good = qualify(b)
    exact = And(good, f == due + t, e == due + b, t > 0, b > t)
    check(
        "QUAL",
        times,
        exact,
        Implies(good, And(returned, right, d >= due, f - due <= t, e - due <= b)),
    )
    check(
        "EDGE",
        times,
        And(exact, extra == 1),
        Implies(And(returned, right, f - due == t, e - due == b), good),
    )
    check("RELAX", times, And(exact, extra > 0), Implies(good, qualify(b + extra)))
    ids = And(i >= 0, i < 2, j >= 0, j < 2)
    count = If(good, 1, 0) + If(other, 1, 0)
    check(
        "BOUND",
        And(times, ids, Distinct(i, j)),
        And(exact, other),
        And(count >= 0, count <= 2, Or(i == 0, j == 0), Or(i == 1, j == 1)),
    )
    check(
        "COUNT-ONLY",
        And(ids, i == j),
        i == 0,
        Or(And(i != 0, j != 0), And(i != 1, j != 1)),
    )
    state, action, second = Ints("state action second")

    # scheduled, admitted, dispatched, first, complete, canceled, unserved
    def legal(x, a):
        return Or(And(x >= 0, x < 4, a == x + 1), And(x == 0, Or(a == 5, a == 6)))

    check(
        "TERMINAL",
        legal(state, action),
        And(action == 4, second == 4),
        Implies(action >= 4, Not(legal(action, second))),
    )
    energy, qual, tail = Ints("energy qualified tail")
    nonnegative = And(energy >= 0, qual >= 0, tail > 0)
    # denominator sentinel 0 designates unavailable
    denominator = If(present, 1000 * qual, 0)
    check(
        "ZERO",
        nonnegative,
        And(present, qual == 0),
        Implies(qual == 0, denominator == 0),
    )
    check(
        "METER",
        nonnegative,
        And(Not(present), qual > 0),
        Implies(Not(present), denominator == 0),
    )
    service = And(good, other)
    check(
        "SERVICE",
        times,
        And(Not(present), returned, right, e > due + b, other),
        Implies(And(Not(present), e - due > b), Not(service)),
    )
    check(
        "TAIL",
        And(nonnegative, qual > 0),
        energy == 0,
        (energy + tail) * qual > energy * qual,
    )
    a, b, c, x, y, z = Ints("a b c x y z")
    windows = [(a, x), (b, y), (c, z)]

    def plus(l, r):
        return (l[0] + r[0], l[1] + r[1])

    total = plus(plus(*windows[:2]), windows[2])
    check(
        "POOL",
        And(*[v >= 0 for v in [a, b, c, x, y, z]]),
        And(a == 30, b == 20, c == 10, x == 3, y == 1, z == 0),
        And(
            *[
                And(p == total[0], q == total[1])
                for l, m, n in permutations(windows)
                for p, q in [plus(l, plus(m, n))]
            ]
        ),
    )
    start, stop, h = Ints("start stop horizon")
    allowed = Or(start + h <= stop, stop + h <= start)
    check(
        "OVERLAP",
        And(start >= 0, stop >= 0, h > 0),
        start == stop,
        Implies(And(start < stop + h, stop < start + h), Not(allowed)),
    )
    key1, key2, scope1, scope2 = Ints("key1 key2 scope1 scope2")
    score1, score2 = Bools("score1 score2")
    comparable = And(score1, score2, key1 == key2, scope1 == scope2)
    for label, delta in [("WORKLOAD", key1 != key2), ("SCOPE", scope1 != scope2)]:
        check(label, And(score1, score2), delta, Implies(delta, Not(comparable)))


if __name__ == "__main__":
    print("Z3", get_version_string())
    obligations()
