"""Independent synthetic open-loop accounting. No installed packages required."""

import argparse
import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path

PROFILE = "ev-open/1"
VERSION = "reference/1"
LIMIT = 1048576
MAX = 10**9


def require(condition, reason="FORMAT"):
    if not condition:
        raise ValueError(reason)


def number(x):
    require(type(x) is int and 0 <= x <= MAX)
    return x


def ident(x):
    require(type(x) is str and re.fullmatch("[A-Za-z0-9_-]{1,32}", x))
    return x


def fields(x, names):
    require(type(x) is dict and set(x) == set(names.split()))


def unique(items):
    require(len(dict(items)) == len(items), "KEY")
    return dict(items)


def invalid(_):
    raise ValueError("FORMAT")


def decode(raw, maximum=MAX):
    def unsigned(s):
        require(len(s) <= len(str(maximum)) and not s.startswith("-"))
        n = int(s)
        require(n <= maximum)
        return n

    require(len(raw) <= LIMIT, "SIZE")
    try:
        return json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=unique,
            parse_constant=invalid,
            parse_float=invalid,
            parse_int=unsigned,
        )
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        raise ValueError("FORMAT") from None


def ratio(mj, q):
    if mj is None or not q:
        return None
    r = Fraction(mj, 1000 * q)
    return [r.numerator, r.denominator]


def contract(c):
    frozen = dict(
        clock="origin-ms", task="plus-one/1", scope="simulation", meter="interval-mJ/1"
    )
    fields(c, "clock task scope meter ttft deadline horizon roster")
    require(all(c[k] == v for k, v in frozen.items()), "CONTRACT")
    require(
        number(c["ttft"]) <= number(c["deadline"]) <= number(c["horizon"])
        and c["horizon"] > 0,
        "TIME",
    )
    roster = {}
    require(type(c["roster"]) is list and 1 <= len(c["roster"]) <= 1024)
    for r in c["roster"]:
        fields(r, "id due input")
        i = ident(r["id"])
        require(i not in roster, "ROSTER")
        require(number(r["due"]) < c["horizon"] and number(r["input"]) < MAX)
        roster[i] = r
    return roster


def meter(intervals, h):
    if intervals is None:
        return None, "MISSING"
    require(type(intervals) is list and 1 <= len(intervals) <= 1024)
    end = total = 0
    for interval in intervals:
        fields(interval, "start stop mj")
        start, stop = number(interval["start"]), number(interval["stop"])
        require(start == end and start < stop <= h, "COVERAGE")
        total += number(interval["mj"])
        end = stop
    require(end == h and total <= MAX, "COVERAGE")
    return total, "ELIGIBLE"


def window(w):
    fields(
        w,
        "config offset contract rows energy"
        + (" summary" if type(w) is dict and "summary" in w else ""),
    )
    ident(w["config"])
    number(w["offset"])
    c = w["contract"]
    roster = contract(c)
    require(type(w["rows"]) is list and len(w["rows"]) <= len(roster), "ROSTER")
    seen = set()
    counts = dict.fromkeys(
        "admitted dispatched correct timely qualified unserved canceled".split(), 0
    )
    for r in w["rows"]:
        require(type(r) is dict)
        i = ident(r.get("id"))
        require(i in roster and i not in seen, "ROSTER")
        seen.add(i)
        task = roster[i]
        due, end = task["due"], number(r.get("end"))
        require(due <= end <= c["horizon"], "TIME")
        status = r.get("status")
        if status in ("unserved", "canceled"):
            fields(r, "id status end")
            counts[status] += 1
            continue
        require(status == "returned")
        fields(r, "id status admit dispatch first end answer")
        a, s, f = (number(r[k]) for k in ("admit", "dispatch", "first"))
        require(due <= a <= s <= f <= end, "TIME")
        counts["admitted"] += 1
        counts["dispatched"] += 1
        correct = number(r["answer"]) == task["input"] + 1
        timely = f - due <= c["ttft"] and end - due <= c["deadline"]
        counts["correct"] += int(correct)
        counts["timely"] += int(timely)
        counts["qualified"] += int(correct and timely)
    q = counts["qualified"]
    missing = len(roster) - len(seen)
    gross, energy = meter(w["energy"], c["horizon"])
    if "summary" in w:
        summary = w["summary"]
        fields(summary, "qualified gross_mj")
        require(
            number(summary["qualified"]) == q and number(summary["gross_mj"]) == gross,
            "SUMMARY",
        )
    reason = (
        "PARTIAL"
        if missing
        else "MISSING" if gross is None else "ZERO" if not q else "OK"
    )
    return dict(
        offered=len(roster),
        unobserved=missing,
        **counts,
        trace="PARTIAL" if missing else "COMPLETE",
        service="FAIL" if q < len(seen) else "UNKNOWN" if missing else "PASS",
        energy=energy,
        gross_mj=gross,
        jqa=ratio(gross, q) if not missing else None,
        reason=reason,
    )


def combine(op, ws, reports):
    if op == "single":
        return "UNASSESSED", None
    if any(w["contract"] != ws[0]["contract"] for w in ws):
        return "MISMATCH", None
    if op == "pool":
        require(len({w["config"] for w in ws}) == 1, "CONTRACT")
        offsets = sorted(w["offset"] for w in ws)
        require(
            all(
                b - a >= ws[0]["contract"]["horizon"]
                for a, b in zip(offsets, offsets[1:])
            ),
            "OVERLAP",
        )
    if any(r["reason"] in ("MISSING", "PARTIAL") for r in reports):
        return "INCOMPLETE", None
    if op == "compare":
        return (
            "MATCHED" if all(r["service"] == "PASS" for r in reports) else "SERVICE"
        ), None
    gross = sum(r["gross_mj"] for r in reports)
    q = sum(r["qualified"] for r in reports)
    return "POOLED", dict(
        gross_mj=gross, qualified=q, jqa=ratio(gross, q), reason="OK" if q else "ZERO"
    )


def evaluate(data):
    fields(data, "profile op windows")
    require(data["profile"] == PROFILE, "PROFILE")
    ws, op = data["windows"], data["op"]
    require(
        type(ws) is list
        and (
            (op == "single" and len(ws) == 1)
            or (op == "compare" and len(ws) == 2)
            or (op == "pool" and 2 <= len(ws) <= 32)
        )
    )
    reports = [window(w) for w in ws]
    decision, pool = combine(op, ws, reports)
    return dict(profile=PROFILE, decision=decision, windows=reports, pool=pool)


def pinned(raw, pin, version, maximum, reader):
    digest = hashlib.sha256(raw).hexdigest()
    base = dict(
        verifier=version,
        expected=pin,
        observed=digest,
        integrity="MATCH" if digest == pin else "FAIL",
    )
    try:
        require(pin == digest, "PIN")
        return dict(**base, **reader(decode(raw, maximum)))
    except ValueError as exc:
        return dict(**base, error=str(exc))


def audit(raw, pin):
    return pinned(raw, pin, VERSION, MAX, evaluate)


def main(reader):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    p.add_argument(
        "--pin",
        required=True,
        type=lambda s: s if re.fullmatch("[0-9a-f]{64}", s) else invalid(s),
    )
    args = p.parse_args()
    try:
        with args.file.open("rb") as f:
            data = f.read(LIMIT + 1)
        require(len(data) <= LIMIT, "SIZE")
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    result = reader(data, args.pin)
    print(json.dumps(result, sort_keys=True))
    raise SystemExit(int("error" in result))


if __name__ == "__main__":
    main(audit)
