"""RTX-PUBLIC-01 and RTX-PUBLIC-02 independent replay. Python standard library only."""

import argparse
import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path
from statistics import median

PLANS = {
    "back-to-back": "35fe7229c4e8cf7a2e2fa9a5d953d0b45f3329d064f4d633795d0647e3e6f939",
    "even": "603620d6d68cae293cce788bf372d797db7d27e43352d7d3abe8f287fc70d563",
    "bursts": "a12b29784ddfca91c3ce66a6f1c0688926f3b54c82137fea197ab48f6b7735af",
}
PINS = {
    "RTX-PUBLIC-01": PLANS,
    "RTX-PUBLIC-02": {
        "back-to-back": "860aca35f136dd684506d6cb772edb2bf86cbf3932acdb39c14a3abfbba4a7ec",
        "even": "b9f9435abda08c6ad0d817dbdfa483a53ab65bcd9f23ed1f38242c83d631c9cf",
        "bursts": "dc1a8bd25db5ee1b53bc3f5142fc457b3a55b71472c49d6cc39801ab276fb869",
    },
}
ORDER = list(PLANS)
SEQUENCE = [ORDER[(block + i) % 3] for block in range(3) for i in range(3)]
GPU = "NVIDIA GeForce RTX 3090"
ALIAS = "GPU-study-board"
MS = 10**6


def check(ok, field):
    if not ok:
        raise ValueError(field)


def canonical(value):
    return (
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
    ).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path, pin):
    data = path.read_bytes()
    check(digest(data) == pin, "digest " + path.name)
    obj = json.loads(data)
    check(canonical(obj) == data, "encoding")
    return obj


def natural(*args):
    check(all(type(x) is int and x >= 0 for x in args), "nonnegative integers")


def prompt(i, protocol="RTX-PUBLIC-01"):
    a, b = [(17, 18), (19, 19), (16, 21)][i % 3]
    if protocol == "RTX-PUBLIC-02":
        return [
            151644,
            872,
            198,
            47866,
            220,
            a,
            10,
            b,
            13,
            151645,
            198,
            151644,
            77091,
            198,
            151667,
            271,
            151668,
            271,
            a,
            10,
            b,
            28,
        ]
    return [
        151644,
        872,
        198,
        2212,
        220,
        a,
        323,
        220,
        b,
        13,
        17841,
        448,
        279,
        3175,
        12122,
        15723,
        1172,
        13,
        151645,
        198,
        151644,
        77091,
        198,
        151667,
        271,
        151668,
        271,
    ]


def meter(t):
    m = t["meter"]
    check(
        m and t["meter_error"] is None and t["partial_samples"] == [], "meter missing"
    )
    check(
        m["uuid"] == ALIAS
        and m["requested_poll_ms"] == 20
        and m["counter_resolved"] is True,
        "meter identity",
    )
    a, b = m["start_ns"], m["end_ns"]
    natural(a, b, m["start_mj"], m["end_mj"])
    delta = m["end_mj"] - m["start_mj"]
    check(
        delta > 0
        and a <= t["origin_ns"] < t["end_ns"] <= b
        and 50 * (t["origin_ns"] - a + b - t["end_ns"]) <= b - a,
        "counter bounds",
    )
    pts = []
    for row in m["samples"]:
        x, y, p = row["entry_ns"], row["exit_ns"], row["power_mw"]
        natural(x, y, p, row["monotonic_ns"], row["status"])
        check(
            x <= y
            and p > 0
            and row["status"] == 0
            and (x + y) // 2 == row["monotonic_ns"],
            "power call",
        )
        pts.append((row["monotonic_ns"], p))
    check(
        pts
        and pts[0][0] <= a
        and pts[-1][0] >= b
        and sum(a <= x <= b for x, _ in pts) >= 2,
        "coverage",
    )

    def integrate(left, right):
        total = Fraction()
        for (x, p), (y, q) in zip(pts, pts[1:]):
            check(0 < y - x <= 250 * MS, "cadence")
            lo, hi = max(x, left), min(y, right)
            if hi <= lo:
                continue

            def watts(z):
                return Fraction((y - z) * p + (z - x) * q, 1000 * (y - x))

            total += (watts(lo) + watts(hi)) * (hi - lo) / 2_000_000_000
        return total

    j = Fraction(delta, 1000)
    power = integrate(a, b)
    check(10 * abs(power - j) <= j, "counter vs power")
    seconds = (b - a) / 1e9
    check(
        (m["seconds"], m["joules"], m["average_watts"])
        == (seconds, float(j), float(j) / seconds),
        "derived meter",
    )
    tail = integrate(t["requests"][-1]["end_ns"], t["end_ns"])
    return dict(
        status="CONSISTENT",
        joules=float(j),
        integrated_j=round(float(power), 9),
        tail_integral_j=round(float(tail), 9),
    )


def window(folder, pin, schedule, protocol="RTX-PUBLIC-01"):
    files = read(folder / "manifest.json", pin)
    check(
        set(files) == {"plan", "trace", "report"}
        and files["plan"] == PINS[protocol][schedule],
        "schedule",
    )
    plan, t, report = [
        read(folder / (k + ".json"), files[k]) for k in ("plan", "trace", "report")
    ]
    runtime = t["runtime"]
    check(
        runtime
        == dict(
            kind="qwen",
            model=plan["model"],
            revision=plan["revision"],
            device=0,
            uuid=ALIAS,
            name=GPU,
            torch="2.8.0+cu128",
            transformers="4.57.6",
        ),
        "runtime",
    )
    start, end = t["origin_ns"], t["end_ns"]
    natural(start, end)
    check(end - start >= 18_000 * MS, "short")
    check(
        canonical(t["inputs"]) == canonical([prompt(i, protocol) for i in range(9)]),
        "tokenizer",
    )
    previous = arrival = start
    scores = []
    for task, row in zip(plan["requests"], t["requests"], strict=True):
        i = task["id"]
        due = (
            previous if schedule == "back-to-back" else start + task["arrival_ms"] * MS
        )
        a, s, e = row["arrival_ns"], row["start_ns"], row["end_ns"]
        natural(a, s, e, row["id"], row["due_ns"])
        check(
            i == row["id"]
            and row["due_ns"] == due
            and max(arrival, due) <= a <= s <= e <= end
            and previous <= s,
            "arrival",
        )
        events = row["tokens"]
        check(
            row["status"] == "complete"
            and row["error"] is None
            and 1 <= len(events) <= 128,
            "incomplete",
        )
        last = s
        ids = []
        for n, (at, k, done) in enumerate(events, 1):
            natural(at, k)
            eos = k in (151643, 151645)
            check(
                last <= at <= e
                and k < 151936
                and done is (n == len(events))
                and done == (eos or n == 128),
                "token",
            )
            if not eos:
                ids.append(k)
            last = at
        first = events[0][0] - due if ids else None
        correct = ids == [[20, 23, 22][i % 3]] and eos
        timely = first is not None and first <= 500 * MS and e - due <= 1000 * MS
        scores.append(
            dict(
                id=i,
                status="complete",
                correct=correct,
                on_time=timely,
                qualified=correct and timely,
                dispatch_ns=a - due,
                queue_ns=s - a,
                ttft_ns=first,
                latency_ns=e - due,
                service_ns=e - s,
                emitted=len(ids),
            )
        )
        previous, arrival = e, a
    check(previous <= start + 18_000 * MS, "drain overrun")
    measurement = meter(t)
    count = sum(r["qualified"] for r in scores)
    j = measurement["joules"]
    expected = dict(
        schema="qualified/1",
        domain="board_sensor",
        attempted=9,
        counts=dict(complete=9, failed=0, cancelled=0),
        correctness="PASS" if all(r["correct"] for r in scores) else "FAIL",
        service="PASS" if all(r["on_time"] for r in scores) else "FAIL",
        qualified=count,
        measurement=measurement,
        eligible_j=j,
        scientific="BOARD_OBSERVATION_ONLY",
        calibrated=False,
        j_per_qualified=j / count if count else None,
        qualified_per_j=count / j,
        tail_ns=end - previous,
        overrun_ns=0,
        duration_ns=end - start,
        emitted_tokens_per_s=sum(r["emitted"] for r in scores) * 1e9 / (end - start),
        requests=scores,
    )
    # The producer accumulates the tail in binary float, rounded to 9 decimals.
    # Keep gate arithmetic exact. Allow only last-place display roundoff here.
    shown = report["measurement"]["tail_integral_j"]
    check(
        type(shown) in (int, float)
        and abs(shown - measurement["tail_integral_j"]) <= 2e-9,
        "tail integration",
    )
    report["measurement"]["tail_integral_j"] = measurement["tail_integral_j"]
    check(canonical(expected) == canonical(report), "reported result")
    return (
        dict(
            schedule=schedule,
            qualified=count,
            board_j=j,
            integrated_j=measurement["integrated_j"],
            tail_j=measurement["tail_integral_j"],
            j_per_qualified=expected["j_per_qualified"],
            correct=sum(r["correct"] for r in scores),
            ttft_ms=[
                r["ttft_ns"] / MS if r["ttft_ns"] is not None else None for r in scores
            ],
        ),
        start,
        end,
    )


def audit(root, pin):
    index = read(root / "index.json", pin)
    check(
        index["protocol"] in PINS
        and re.fullmatch("[0-9a-f]{40}", index["source"])
        and re.fullmatch(r"[0-9.]+", index["driver"]),
        "provenance",
    )
    rows = []
    last = -1
    for i, (schedule, h) in enumerate(zip(SEQUENCE, index["windows"], strict=True)):
        row, start, end = window(root / str(i), h, schedule, index["protocol"])
        check(last < start, "duplicate or overlapping windows")
        last = end
        rows.append(row)
    by = {}
    for name in ORDER:
        group = [r for r in rows if r["schedule"] == name]
        costs = [r["j_per_qualified"] for r in group]
        by[name] = dict(
            qualified=sum(r["qualified"] for r in group),
            median_board_j=median(r["board_j"] for r in group),
            median_j_per_qualified=None if None in costs else median(costs),
        )
    return dict(
        scope="reported board sensor data",
        authenticated=False,
        calibrated=False,
        source=index["source"],
        driver=index["driver"],
        windows=rows,
        summary=by,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--pin", required=True)
    args = p.parse_args()
    print(json.dumps(audit(args.root, args.pin), allow_nan=False, indent=2))
