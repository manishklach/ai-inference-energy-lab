"""RTX-PUBLIC-03 diagnostic. Never extends or replaces the scored window."""

import time
from .protocol import MS, require, encode, sha

OFFSETS = (500, 1000, 2000, 4000)


def capture(meter, trace, now=time.monotonic_ns, sleep=time.sleep):
    samples, counters = [], []
    data = dict(
        protocol="RTX-PUBLIC-03", samples=samples, counters=counters, error=None
    )
    try:
        end = trace["meter"]["end_ns"]
        data["uuid"] = meter.uuid
        for ms in range(20, 4001, 20):
            wait = end + ms * MS - now()
            if wait > 0:
                sleep(wait / 1e9)
            if ms in OFFSETS:
                entry = now()
                t, value = meter.read()
                counters.append(dict(offset_ms=ms, entry_ns=entry, exit_ns=t, mj=value))
            samples.append(meter.sample())
    except Exception as exc:
        data["error"] = str(exc) or type(exc).__name__
    data["trace_sha256"] = sha(encode(trace))
    return data


def analyze(trace, guard):
    m = trace["meter"]
    require(
        guard["protocol"] == "RTX-PUBLIC-03"
        and guard["error"] is None
        and guard["trace_sha256"] == sha(encode(trace))
        and guard["uuid"] == m["uuid"] == trace["runtime"]["uuid"],
        "guard binding",
    )
    start, end = m["start_ns"], m["end_ns"]
    counters = guard["counters"]
    require(tuple(c["offset_ms"] for c in counters) == OFFSETS, "missing offset")
    require(len(guard["samples"]) == 200, "incomplete guard")
    for i, sample in enumerate(guard["samples"], 1):
        target = end + i * 20 * MS
        require(
            target <= sample["entry_ns"] <= sample["exit_ns"] <= target + 50 * MS,
            "poll offset",
        )
    points = []
    for row in m["samples"] + guard["samples"]:
        x, t, y, p = (
            row[k] for k in ("entry_ns", "monotonic_ns", "exit_ns", "power_mw")
        )
        require(
            all(type(v) is int for v in (x, t, y, p, row["status"]))
            and row["status"] == 0
            and p > 0
            and x <= t <= y
            and (x + y) // 2 == t,
            "invalid power",
        )
        if points:
            require(0 < t - points[-1][0] <= 250 * MS, "power gap")
        points.append((t, p))
    require(points[0][0] <= start < end, "start coverage")

    def residual(t, value):
        require(t <= points[-1][0], "end coverage")
        integral = 0
        for (x, p), (y, q) in zip(points, points[1:]):
            a, b = max(x, start), min(y, t)
            if b > a:
                integral += (
                    (b - a) * (2 * p + (q - p) * ((a - x) + (b - x)) / (y - x)) / 2e12
                )
        return integral - (value - m["start_mj"]) / 1000

    before = residual(end, m["end_mj"])
    previous = m["end_mj"]
    results = []
    for c in counters:
        t, value = c["exit_ns"], c["mj"]
        target = end + c["offset_ms"] * MS
        require(
            all(type(v) is int for v in c.values())
            and target <= c["entry_ns"] <= t <= target + 50 * MS
            and value > previous,
            "endpoint",
        )
        idx = c["offset_ms"] // 20 - 1
        require(
            guard["samples"][idx - 1]["exit_ns"]
            <= c["entry_ns"]
            <= t
            <= guard["samples"][idx]["entry_ns"],
            "counter order",
        )
        previous = value
        after = residual(t, value)
        results.append(
            dict(
                offset_ms=c["offset_ms"],
                residual_j=after,
                absolute_reduction_j=abs(before) - abs(after),
            )
        )
    return dict(scored_residual_j=before, diagnostics=results)
