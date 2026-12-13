"""Independent check of the published traffic/1 fixture. No package imports."""

import hashlib, json, sys
from fractions import Fraction
from pathlib import Path

PIN = "f64f0549d052f1355d1f03ddafc7af7a60beaccb9fbb4af9def6ba695c6ecd83"


def check(condition):
    if not condition:
        raise ValueError("fixture mismatch")


def audit(root):
    def read(name, expected):
        raw = (root / (name + ".json")).read_bytes()
        check(hashlib.sha256(raw).hexdigest() == expected)
        return json.loads(raw)

    manifest = read("manifest", PIN)
    plan, trace, report = [read(k, manifest[k]) for k in ("plan", "trace", "report")]
    check(
        trace["runtime"]["kind"] == "synthetic"
        and trace["origin_ns"] == 0
        and trace["end_ns"] == 18_000_000_000
    )
    check(
        plan["ttft_ms"] == 500
        and plan["deadline_ms"] == 1000
        and len(plan["requests"]) == 9
    )
    qualified = 0
    previous = 0
    for i, (task, row, score) in enumerate(
        zip(plan["requests"], trace["requests"], report["requests"], strict=True)
    ):
        due = i // 3 * 6_000_000_000
        check(
            task["id"] == row["id"] == i
            and task["arrival_ms"] * 1_000_000 == row["arrival_ns"] == due
        )
        check(row["start_ns"] == max(previous, due) and row["status"] == "complete")
        digit, eos = row["tokens"]
        check(
            eos[1:] == [151645, True]
            and eos[0] == row["end_ns"]
            and digit[0] >= row["start_ns"]
        )
        correct = digit[1] == 15 + (5, 8, 7)[i % 3]
        timely = digit[0] - due <= 500_000_000 and eos[0] - due <= 1_000_000_000
        check(score["correct"] == correct and score["on_time"] == timely)
        qualified += int(correct and timely)
        previous = eos[0]
    m = trace["meter"]
    samples = m["samples"]
    check(
        [r["monotonic_ns"] for r in samples]
        == list(range(0, 18_000_000_001, 100_000_000))
    )
    check(all(r["status"] == 0 for r in samples))
    total = sum(
        Fraction(a["power_mw"] + b["power_mw"], 20000)
        for a, b in zip(samples, samples[1:])
    )
    check(total == Fraction(m["end_mj"] - m["start_mj"], 1000) == report["eligible_j"])
    check(
        qualified == report["qualified"]
        and float(total / qualified) == report["j_per_qualified"]
    )
    check(
        float(qualified / total) == report["qualified_per_j"]
        and report["tail_ns"] == 18_000_000_000 - previous
    )
    return dict(
        synthetic=True,
        qualified=qualified,
        j_per_qualified=float(total / qualified),
        verified=True,
    )


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1]))))
