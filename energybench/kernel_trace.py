"""Offline Kineto complete-event subset. No device or profiler imports."""

import hashlib
import json
from decimal import Decimal
from pathlib import Path


def ns(value):
    if type(value) not in (int, Decimal):
        raise ValueError("numeric microseconds required")
    x = Decimal(value) * 1000
    if not 0 <= x < 2**63 or x != int(x):
        raise ValueError("nanosecond resolution required")
    return int(x)


def parse(raw, expected):
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("source digest")
    trace = json.loads(raw, parse_float=Decimal)
    rows = []
    for i, event in enumerate(trace["traceEvents"]):
        if event.get("cat") != "kernel":
            continue
        args = event["args"]
        start, duration = ns(event["ts"]), ns(event["dur"])
        if (
            event["ph"] != "X"
            or duration <= 0
            or not isinstance(event["name"], str)
            or not event["name"].strip()
            or any(
                type(args[k]) is not int or args[k] < 0 for k in ("device", "stream")
            )
        ):
            raise ValueError("invalid kernel")
        rows.append(
            dict(
                schema="KernelExecutionEvidenceV1",
                source_sha256=expected,
                index=i,
                name=event["name"],
                start_ns=start,
                duration_ns=duration,
                clock="trace_relative",
                device=args["device"],
                stream=args["stream"],
                correlation=args.get("correlation"),
                launch_ns=None,
                launch_sequence=None,
                synchronization=None,
                graph_replay=None,
                fusion=None,
                occupancy=None,
                memory_bytes=None,
                phase=None,
                energy_j=None,
            )
        )
    if not rows:
        raise ValueError("no GPU kernel events")
    return rows


def census(rows):
    result = {}
    for dev in sorted({r["device"] for r in rows}):
        events = sorted(
            (r for r in rows if r["device"] == dev), key=lambda r: r["start_ns"]
        )
        end = busy = total = 0
        for r in events:
            start, duration = r["start_ns"], r["duration_ns"]
            total += duration
            busy += max(0, start + duration - max(start, end))
            end = max(end, start + duration)
        result[str(dev)] = dict(
            events=len(events),
            sum_ns=total,
            union_ns=busy,
            span_ns=end - events[0]["start_ns"],
            energy_j=None,
        )
    return result


if __name__ == "__main__":
    import sys

    path, pin = sys.argv[1:]
    print(json.dumps(census(parse(Path(path).read_bytes(), pin)), sort_keys=True))
