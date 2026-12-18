"""Standard-library independent replay of the frozen synthetic example."""

import argparse
import hashlib
import json
from pathlib import Path

PIN = "c07fcace8aef4e1c183fd0b1e3fc0513cf008f47d332ea22b4067e5a9cfd5818"
MS = 1_000_000


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def score(row, tokens, deadline_ms):
    i = row["id"]
    due = (i - 1) * 1000 * MS
    correct = tokens == [[i + 1, False], [99, True]]
    timely = (
        row["first_ns"] - due <= 200 * MS
        and row["completion_ns"] - due <= deadline_ms * MS
    )
    return correct, timely, correct and timely


def audit(data):
    check(
        data["schema"] == "useful-work/1" and data["task"] == "i + 1 then EOS 99",
        "task",
    )
    check(set(data["services"]) == {"A", "B"}, "pair")
    for name, watts in (("A", 10), ("B", 8)):
        r = data["services"][name]
        check(
            r["schema"] == "stepping/1"
            and r["domain"] == "simulation"
            and r["scientific"] == "SYNTHETIC"
            and r["error"] is r["meter_error"] is None,
            "scope",
        )
        check(
            (r["ttft_ms"], r["deadline_ms"], r["window_ms"]) == (200, 500, 12000),
            "contract",
        )
        check(r["start_ns"] == 0 and r["end_ns"] == 12000 * MS, "boundary")
        rows = r["requests"]
        check(
            [q["id"] for q in rows] == list(range(1, 13))
            and set(r["outputs"]) == {str(i) for i in range(1, 13)},
            "accounting",
        )
        count = 0
        for i, row in enumerate(rows, 1):
            due = (i - 1) * 1000 * MS
            latency = 400 if name == "A" or i < 10 else 550 + (i - 10) * 100
            first, end = due + 100 * MS, due + latency * MS
            check(
                row["due_ns"] == row["enqueue_ns"] == row["admission_ns"] == due,
                "arrival",
            )
            check(
                row["status"] == "complete"
                and row["reason"] == "eos"
                and row["first_ns"] == first
                and row["completion_ns"] == row["terminal_ns"] == end
                and row["token_ns"] == [first, end],
                "events",
            )
            correct, timely, qualified = score(row, r["outputs"][str(i)], 500)
            check(
                correct
                and row["correct"] is correct
                and row["timely"] is timely
                and row["qualified"] is qualified,
                "oracle",
            )
            count += qualified
        check(
            r["offered"] == r["admitted"] == r["correct"] == r["completed"] == 12
            and r["qualified"] == r["timely"] == count,
            "counts",
        )
        meter = r["board_observation"]
        points = meter["samples"]
        check(
            len(points) == 121
            and all(
                s["status"] == 0
                and s["entry_ns"] == s["monotonic_ns"] == s["exit_ns"] == i * 100 * MS
                and s["power_mw"] == 1000 * watts
                for i, s in enumerate(points)
            ),
            "samples",
        )
        joules = (
            sum(
                (b["monotonic_ns"] - a["monotonic_ns"]) * a["power_mw"]
                for a, b in zip(points, points[1:])
            )
            / 10**12
        )
        check(
            meter["start_ns"] == meter["start_mj"] == 0
            and meter["end_ns"] == r["end_ns"]
            and meter["end_mj"] == 1000 * joules
            and joules == watts * 12,
            "counter",
        )
        check(
            r["tail_ns"] == r["end_ns"] - end
            and r["measurement"]["tail_integral_j"] == watts * r["tail_ns"] / 1e9
            and r["measurement"]["integrated_j"] == r["eligible_j"] == joules
            and r["j_per_qualified"] == joules / count,
            "summary",
        )
    return data


def verify(path):
    raw = Path(path).read_bytes()
    check(hashlib.sha256(raw).hexdigest() == PIN, "fixture digest mismatch")
    return audit(json.loads(raw))


def replay(data, deadline):
    result = {}
    for name, r in data["services"].items():
        passed, changed = [], []
        for row in r["requests"]:
            i = row["id"]
            ok = score(row, r["outputs"][str(i)], deadline)[2]
            if ok:
                passed.append(i)
            if ok != row["qualified"]:
                changed.append(i)
        j = r["eligible_j"]
        result[name] = dict(
            ids=passed,
            changed=changed,
            joules=j,
            jqa=j / len(passed) if passed else None,
        )
    return result


def show(data, deadline):
    results = replay(data, deadline)
    for name, r in results.items():
        value = "undefined" if r["jqa"] is None else f"{r['jqa']:.2f}"
        changes = ", ".join(map(str, r["changed"])) or "none"
        print(
            f"{name}  {len(r['ids'])}/12 qualified  {value} JQA  changed IDs: {changes}"
        )
    a, b = results["A"]["jqa"], results["B"]["jqa"]
    if a and b is not None:
        print(f"B vs A  {100*(b/a-1):+.1f}% JQA")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("--deadline-ms", type=int)
    args = parser.parse_args()
    if args.deadline_ms is not None and args.deadline_ms < 0:
        parser.error("deadline must be nonnegative")
    try:
        data = verify(args.record)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"REJECTED: {exc}\n")
    print("VERIFIED synthetic fixture | frozen 500 ms")
    show(data, 500)
    if args.deadline_ms is not None:
        print(f"Hypothetical replay | {args.deadline_ms} ms")
        show(data, args.deadline_ms)
