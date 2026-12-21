"""Synthetic operator case v1. Milliseconds on one clock. No user data."""

import json, math, re, sys
from pathlib import Path


def fixture():
    rows = []

    def offer(key, at, due, answer, base, change=None):
        def event(start, end, value, stop="stop", release=None):
            return dict(
                start=start,
                end=end,
                value=value,
                stop=stop,
                release=end if stop == "stop" else release,
                prefill=5,
                first=start + 7,
                visible=start + 10 if value else None,
                generated=(end - start) // 5 if value else None,
                visible_tokens=1 if value else None,
            )

        rows.append(
            dict(
                id=key,
                at=at,
                due=due,
                answer=answer,
                base=event(*base),
                change=event(*(change or base)),
            )
        )

    offer("A", 0, 180, 9, (0, 50, "8"), (0, 130, "9"))
    offer("B", 40, 120, 0, (50, 80, "0"), (130, 160, "0"))
    offer("C", 60, 210, -2, (80, 110, "-2"), (160, 190, "-2"))
    offer("D", 220, 260, 6, (220, 250, "6"), (220, 250, "-6"))
    offer("E", 260, 310, 4, (260, 290, "4."))
    offer("F", 300, 350, 7, (300, 330, "7", "limit", 330))
    offer("G", 360, 445, 1, (360, 390, None, "cancel", 410))
    offer("H", 390, 480, 3, (410, 450, "3"))
    offer("I", 480, 530, 5, (480, 530, None, "timeout"))
    return dict(
        rows=rows,
        base=dict(
            mj=[700, 60700, 73200],
            watts=[[t, 100 if t <= 600 else 50] for t in range(0, 801, 100)],
        ),
        change=dict(
            mj=[900, 50900, 62900],
            watts=[[t, 90 if t <= 600 else 50] for t in range(0, 801, 100) if t != 500],
        ),
    )


def meter(m):
    if set(m) != {"mj", "watts"}:
        raise ValueError("meter schema")
    pts = m["watts"]
    a, b, c = m["mj"]
    if not all(type(x) is int and x >= 0 for x in (a, b, c)) or not a < b < c:
        raise ValueError("counter")
    if not all(type(x) is int and x >= 0 for pt in pts for x in pt):
        raise ValueError("sample")
    gaps = [u - t for (t, p), (u, q) in zip(pts, pts[1:])]
    if any(d <= 0 for d in gaps):
        raise ValueError("clock")

    def integrate(end):
        if not pts or pts[0][0] > 0 or pts[-1][0] < end:
            return None
        total = 0
        for (t, p), (u, q) in zip(pts, pts[1:]):
            if t >= end:
                break
            d = min(u, end) - t
            total += d * (2 * p + (q - p) * d / (u - t)) / 2000
        return total

    service, whole = (b - a) / 1000, (c - a) / 1000
    sample, full = integrate(600), integrate(800)
    gap = max(gaps, default=None)
    reasons = []
    if gap is None or gap > 125:
        reasons.append("meter gap")
    residuals = []
    for value, ref in [(sample, service), (full, whole)]:
        if value is None:
            reasons.append("missing edge")
        else:
            residuals.append(abs(value - ref) / ref)
            if abs(value - ref) > ref * 0.05:
                reasons.append("meter disagreement")
    return dict(
        service=service,
        whole=whole,
        tail=whole - service,
        sample=sample,
        full=full,
        gap=gap,
        residuals=residuals,
        reasons=sorted(set(reasons)),
    )


def report(data):
    import copy

    data = copy.deepcopy(data)
    schema = fixture()
    if set(data) != set(schema) or not data["rows"]:
        raise ValueError("shape")
    example = schema["rows"][0]
    cases = data["rows"]
    seen = set()
    arms = {}
    for arm in ["base", "change"]:
        prev = 0
        qualified = late = 0
        lat = []
        for i, r in enumerate(cases):
            if set(r) != set(example) or not re.fullmatch("[A-Z]", r["id"]):
                raise ValueError("case")
            e = r[arm]
            if set(e) != set(example[arm]) or (arm, r["id"]) in seen:
                raise ValueError("event")
            seen.add((arm, r["id"]))
            if e["stop"] not in ("stop", "limit", "cancel", "timeout"):
                raise ValueError("status")
            if prev is None or not (
                0 <= r["at"] < r["due"] <= 600
                and max(prev, r["at"])
                <= e["start"]
                < e["start"] + e["prefill"]
                <= e["first"]
                <= e["end"]
                <= 600
            ):
                raise ValueError("clock")
            prev = e["release"]
            if prev is not None and not e["end"] <= prev <= 600:
                raise ValueError("release")
            if e["visible"] is not None and not e["first"] <= e["visible"] <= e["end"]:
                raise ValueError("visible")
            if e["stop"] == "cancel" and prev is None:
                raise ValueError("unverified release")
            value = e["value"]
            valid = bool(re.fullmatch(r"0|-?[1-9][0-9]{0,5}", value or ""))
            hit = valid and int(value) == r["answer"]
            e.update(
                wait=e["start"] - r["at"],
                service=e["end"] - e["start"],
                decode=e["end"] - e["start"] - e["prefill"],
                headroom=r["due"] - e["end"],
                valid=valid,
                hit=hit,
                sign=valid and not hit and int(value) == -r["answer"],
                Q=hit and e["stop"] == "stop" and e["end"] <= r["due"],
            )
            qualified += e["Q"]
            late += int(e["end"] > r["due"] and i > 0 and e["wait"] > 0)
            lat.append(e["end"] - r["at"])
        m = meter(data[arm])
        cost = 0.8 * 1.8 / 3600
        arms[arm] = dict(
            Q=qualified,
            n=len(cases),
            late=late,
            p95=sorted(lat)[math.ceil(0.95 * len(lat)) - 1],
            cost=cost,
            usdQ=cost / qualified if qualified else None,
            JQ=m["whole"] / qualified if qualified and not m["reasons"] else None,
            goodput=qualified / 0.8,
            meter=m,
        )
    for i, r in enumerate(cases):
        x, y = r["base"], r["change"]
        r["filters"] = [
            name
            for name, test in [
                ("Regressions", x["Q"] and not y["Q"]),
                ("Signs", y["sign"]),
                ("Invalid format", not y["valid"] and y["stop"] == "stop"),
                ("Truncation", y["stop"] == "limit"),
                ("Cancellation", y["stop"] == "cancel"),
                ("Peer delay", y["wait"] > x["wait"]),
                ("Timeout", y["stop"] == "timeout"),
                ("Meter gap", "meter gap" in arms["change"]["meter"]["reasons"]),
            ]
            if test
        ]
    return dict(arms=arms, rows=cases)


if __name__ == "__main__":
    print(json.dumps(report(fixture()), indent=2, sort_keys=True))
