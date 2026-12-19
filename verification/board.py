"""Audit one pinned ev-board/1 envelope offline. No device or package imports."""

from fractions import Fraction
from pathlib import Path
import re
import runpy

base = runpy.run_path(str(Path(__file__).with_name("reference.py")))
require, fields = base["require"], base["fields"]
LIMIT = 2**63 - 1
PROFILE = "ev-board/1"


def integer(n):
    require(type(n) is int and 0 <= n <= LIMIT)
    return n


def device(s):
    require(type(s) is str and re.fullmatch("[A-Za-z0-9_-]{1,128}", s))
    return s


def rational(x):
    return [str(x.numerator), str(x.denominator)]


def integrate(points, start, end):
    # Integrate the linear polynomial between successive midpoint samples.
    area = Fraction()
    for (t, p), (u, q) in zip(points, points[1:]):
        a, b = max(t, start), min(u, end)
        if a < b:
            slope = Fraction(q - p, u - t)
            area += p * (b - a) + slope * ((b - t) ** 2 - (a - t) ** 2) / 2
    return area / 10**12


def evaluate(data):
    fields(data, "profile source scope clock device origin_ns stop_ns tail_ns meter")
    require(data["profile"] == PROFILE, "PROFILE")
    require(
        data["source"] in ("synthetic", "physical")
        and data["scope"] == "board"
        and data["clock"] == "monotonic_ns",
        "CONTRACT",
    )
    identity = device(data["device"])
    origin, stop, tail = (integer(data[k]) for k in ("origin_ns", "stop_ns", "tail_ns"))
    require(origin < stop and origin <= tail <= stop, "TIME")
    result = dict(
        profile=PROFILE, source=data["source"], calibration="UNASSESSED", gross_mj=None
    )

    def fail(reason):
        return dict(
            **result,
            status="UNAVAILABLE" if reason == "MISSING" else "INELIGIBLE",
            reason=reason,
        )

    m = data["meter"]
    if m is None:
        return fail("MISSING")
    fields(m, "uuid start_ns end_ns start_mj end_mj samples")
    if device(m["uuid"]) != identity:
        return fail("IDENTITY")
    start, end, a, b = (
        integer(m[k]) for k in ("start_ns", "end_ns", "start_mj", "end_mj")
    )
    if b <= a:
        return fail("COUNTER")
    if (
        not start <= origin < stop <= end
        or 50 * (origin - start + end - stop) > end - start
    ):
        return fail("BOUNDARY")
    require(type(m["samples"]) is list)
    points = []
    for s in m["samples"]:
        fields(s, "entry_ns monotonic_ns exit_ns status power_mw")
        if integer(s["status"]) or s["power_mw"] is None or not integer(s["power_mw"]):
            return fail("SAMPLE")
        left, t, right = (
            integer(s[k]) for k in ("entry_ns", "monotonic_ns", "exit_ns")
        )
        if left > right or (left + right) // 2 != t:
            return fail("READ_BOUNDS")
        points.append((t, s["power_mw"]))
    if (
        not points
        or points[0][0] > start
        or points[-1][0] < end
        or sum(start <= t <= end for t, _ in points) < 2
    ):
        return fail("COVERAGE")
    if any(not 0 < u - t <= 250_000_000 for (t, _), (u, _) in zip(points, points[1:])):
        return fail("CADENCE")
    sample = integrate(points, start, end)
    counter = Fraction(b - a, 1000)
    delta = abs(sample - counter)
    result.update(
        counter_mj=b - a,
        sampled_j=rational(sample),
        tail_j=rational(integrate(points, tail, stop)),
        absolute_relative_error=rational(delta / counter),
    )
    if 10 * delta > counter:
        return fail("DISAGREEMENT")
    result.update(gross_mj=b - a, status="CONSISTENT", reason="OK")
    return result


def audit(raw, pin):
    return base["pinned"](raw, pin, "board-reader/1", LIMIT, evaluate)


if __name__ == "__main__":
    base["main"](audit)
