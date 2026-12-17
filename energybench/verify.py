"""Offline reconstruction from event evidence. No inference or device imports."""

import argparse, json
from fractions import Fraction
from pathlib import Path
from .protocol import MS, EOS, require, encode, sha, validate


def integer(x):
    return type(x) is int and x >= 0


def measurement(trace):
    if not trace["meter"] or trace["meter_error"] is not None:
        return dict(status="UNAVAILABLE", joules=None)
    return screen_window(
        trace["meter"],
        trace["runtime"]["uuid"],
        trace["origin_ns"],
        trace["end_ns"],
        trace["requests"][-1]["end_ns"],
        hardware=trace["runtime"]["kind"] == "qwen",
    )


def screen_window(m, device_uuid, origin, stop, tail_start, *, hardware=True, stepped=False):
    """Common energy screen for serial evidence and concurrent service windows."""

    if m is None:
        return dict(status="UNAVAILABLE", joules=None)
    try:
        start, end = m["start_ns"], m["end_ns"]
        a, b = m["start_mj"], m["end_mj"]
        require(all(map(integer, [start, end, a, b])) and b > a, "counter")
        require(m["uuid"] and m["uuid"] == device_uuid, "identity")
        require(
            start <= origin < stop <= end
            and 50 * (origin - start + end - stop) <= end - start,
            "boundary",
        )
        points = []
        for row in m["samples"]:
            t, w = row["monotonic_ns"], row["power_mw"]
            require(
                integer(t)
                and integer(w)
                and w > 0
                and integer(row["status"])
                and row["status"] == 0,
                "sample",
            )
            if hardware:
                require(
                    integer(row["entry_ns"])
                    and integer(row["exit_ns"])
                    and row["entry_ns"] <= t <= row["exit_ns"]
                    and (row["entry_ns"] + row["exit_ns"]) // 2 == t,
                    "read bounds",
                )
            points.append((t, w))
        require(
            points
            and points[0][0] <= start
            and points[-1][0] >= end
            and sum(start <= t <= end for t, _ in points) >= 2,
            "coverage",
        )
        tail_end = stop
        tail = 0
        integral = 0
        for (s, p), (t, q) in zip(points, points[1:]):
            require(0 < t - s <= 250 * MS, "cadence")
            lo, hi = max(start, s), min(end, t)
            if lo < hi:
                avg = p + Fraction((q - p) * (lo + hi - 2 * s), 2 * (t - s))
                integral += avg * (hi - lo) / 10**12
                left, right = max(lo, tail_start), min(hi, tail_end)
                if left < right:
                    avg = p + (q - p) * ((left - s) + (right - s)) / (2 * (t - s))
                    tail += avg * (right - left) / 1e12
        counter = Fraction(b - a, 1000)
        require(10 * abs(integral - counter) <= counter, "disagreement")
        if stepped:
            # Only stepping/1 requires adapter display summaries. Serial
            # evidence can consist solely of counters and samples.
            for key, expected in (
                ("joules", counter),
                ("average_watts", counter * 10**9 / (end - start)),
            ):
                value = m[key]
                require(
                    type(value) in (int, float)
                    and value > 0
                    and abs(value - float(expected)) <= 0.0000005,
                    f"invalid or inconsistent summary {key}",
                )
        return dict(
            status="CONSISTENT",
            joules=float(counter),
            integrated_j=round(float(integral), 9),
            tail_integral_j=round(tail, 9),
        )
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        return dict(status="INELIGIBLE", reason=str(exc), joules=None)


def evaluate(plan, trace):
    validate(plan)
    runtime = trace["runtime"]
    sim = runtime["kind"] == "synthetic"
    if sim:
        require(
            runtime == dict(kind="synthetic", version=1, uuid="fixture"),
            "fixture identity",
        )
    else:
        require(
            runtime["kind"] == "qwen"
            and runtime["revision"] == plan["revision"]
            and runtime["model"] == plan["model"]
            and runtime["uuid"].startswith("GPU-"),
            "runtime",
        )
    origin, end = trace["origin_ns"], trace["end_ns"]
    horizon = origin + plan["window_ms"] * MS
    require(integer(origin) and integer(end) and end >= horizon, "short window")
    prior = arrival = origin
    failed = False
    scores = []
    for task, r, ids in zip(
        plan["requests"], trace["requests"], trace["inputs"], strict=True
    ):
        require(type(ids) is list and ids and all(map(integer, ids)), "input")
        if sim:
            require(ids == list(task["prompt"].encode()), "fixture prompt")
        due = prior if task["arrival_ms"] is None else origin + task["arrival_ms"] * MS
        a, s, e = r["arrival_ns"], r["start_ns"], r["end_ns"]
        require(
            integer(r["id"])
            and r["id"] == task["id"]
            and integer(r["due_ns"])
            and r["due_ns"] == due,
            "request",
        )
        require(
            all(map(integer, (a, s, e)))
            and max(arrival, due) <= a <= s <= e <= end
            and prior <= s,
            "clock",
        )
        tokens = r["tokens"]
        status = r["status"]
        require(
            type(tokens) is list and len(tokens) <= plan["max_tokens"], "token count"
        )
        require(
            status in ("complete", "failed", "cancelled")
            and (status == "cancelled") == failed,
            "drain",
        )
        require(
            (status == "failed" and bool(r["error"]))
            or (status != "failed" and r["error"] is None),
            "error",
        )
        require(status != "cancelled" or not tokens, "cancelled output")
        prev = s
        for i, (t, k, done) in enumerate(tokens):
            require(
                integer(t) and prev <= t <= e and integer(k) and type(done) is bool,
                "token",
            )
            require(not done or i == len(tokens) - 1, "early terminal")
            require(done == (k in EOS or i + 1 == plan["max_tokens"]), "finish")
            prev = t
        complete = status == "complete"
        if complete:
            require(tokens and tokens[-1][2], "missing finish")
        failed |= not complete
        answer = [k for _, k, _ in tokens if k not in EOS]
        correct = (
            complete and answer == [15 + task["expected"]] and tokens[-1][1] in EOS
        )
        first = tokens[0][0] - due if answer else None
        on_time = (
            complete
            and first is not None
            and first <= plan["ttft_ms"] * MS
            and e - due <= plan["deadline_ms"] * MS
        )
        scores.append(
            dict(
                id=r["id"],
                status=status,
                correct=correct,
                on_time=on_time,
                qualified=correct and on_time,
                dispatch_ns=a - due,
                queue_ns=s - a,
                ttft_ns=first,
                latency_ns=e - due,
                service_ns=e - s,
                emitted=len(answer),
            )
        )
        prior, arrival = e, a
    n = len(scores)
    q = sum(x["qualified"] for x in scores)
    meter = measurement(trace)
    over = max(0, prior - horizon)
    usable = meter["joules"] is not None and not failed and not over
    j = meter["joules"] if usable else None
    return dict(
        schema="qualified/1",
        domain="simulation" if sim else "board_sensor",
        attempted=n,
        counts={
            k: sum(x["status"] == k for x in scores)
            for k in ("complete", "failed", "cancelled")
        },
        correctness="PASS" if all(x["correct"] for x in scores) else "FAIL",
        service="PASS" if all(x["on_time"] for x in scores) else "FAIL",
        qualified=q,
        measurement=meter,
        eligible_j=j,
        scientific=(
            "SYNTHETIC" if sim else ("BOARD_OBSERVATION_ONLY" if usable else "ABSTAIN")
        ),
        calibrated=False,
        j_per_qualified=j / q if j and q else None,
        qualified_per_j=q / j if j else None,
        tail_ns=end - prior,
        overrun_ns=over,
        duration_ns=end - origin,
        emitted_tokens_per_s=sum(x["emitted"] for x in scores) * 1e9 / (end - origin),
        requests=scores,
    )


def verify(folder, pin):
    raw = (folder / "manifest.json").read_bytes()
    require(sha(raw) == pin, "manifest pin")
    files = json.loads(raw)
    require(set(files) == {"plan", "trace", "report"}, "manifest")
    objects = {}
    for key, h in files.items():
        data = (folder / (key + ".json")).read_bytes()
        require(sha(data) == h, "hash " + key)
        objects[key] = json.loads(data)
        require(encode(objects[key]) == data, "noncanonical " + key)
    result = evaluate(objects["plan"], objects["trace"])
    require(encode(result) == encode(objects["report"]), "report mismatch")
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--pin", required=True)
    args = p.parse_args()
    print(encode(verify(args.folder, args.pin)).decode().strip())


if __name__ == "__main__":
    main()
