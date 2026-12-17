"""Independent, standard-library replay for the exact published step control."""

import hashlib
import json
import sys
from pathlib import Path

PIN = "133da8eb39af82c65a61dba13b9bdb4a55d9922c79b2655059f9e038755ff9f3"
MS = 1_000_000


def check(test, reason):
    if not test:
        raise ValueError(reason)


def audit(r):
    check(r["schema"] == "stepping/1" and r["domain"] == "simulation", "domain")
    check(
        [r[k] for k in ("start_ns", "end_ns", "window_ms", "ttft_ms", "deadline_ms")]
        == [0, 2000 * MS, 2000, 500, 600],
        "boundary",
    )
    check(len(r["requests"]) == 4 and set(r["outputs"]) == set("0123"), "count")
    correct = timely = qualified = 0
    for i, row in enumerate(r["requests"]):
        check(type(row["id"]) is int and row["id"] == i, "id")
        due = (0, 100, 100, 1000)[i] * MS
        admitted = (0, 200, 200, 1000)[i] * MS
        first = (200, 500, 800, 1200)[i] * MS
        done = first + 100 * MS
        check(
            row["due_ns"] == due
            and row["enqueue_ns"] == row["admission_ns"] == admitted
            and row["lateness_ns"] == admitted - due,
            "arrival",
        )
        check(
            row["status"] == "complete"
            and row["reason"] == "eos"
            and row["terminal_ns"] == row["completion_ns"] == done,
            "terminal",
        )
        check(
            row["token_ns"] == [first, done]
            and row["first_ns"] == first
            and row["ttft_ns"] == first - due
            and row["latency_ns"] == done - due,
            "clock",
        )
        tokens = r["outputs"][str(i)]
        check(tokens == [[7 if i < 3 else 8, False], [99, True]], "tokens")
        c = tokens == [[3 + 4, False], [99, True]]
        t = first - due <= 500 * MS and done - due <= 600 * MS
        check(
            row["correct"] is c
            and row["timely"] is t
            and row["qualified"] is (c and t),
            "decision",
        )
        correct += c
        timely += t
        qualified += c and t
    check(
        [
            r[k]
            for k in (
                "offered",
                "admitted",
                "completed",
                "correct",
                "timely",
                "qualified",
            )
        ]
        == [4, 4, 4, correct, timely, qualified]
        and r["error"] is r["meter_error"] is None,
        "counts",
    )
    check(r["tail_ns"] == r["end_ns"] - done and r["overrun_ns"] == 0, "tail")
    meter = r["board_observation"]
    check(
        [meter[k] for k in ("uuid", "start_ns", "end_ns", "start_mj", "end_mj")]
        == ["fixture", 0, 2000 * MS, 0, 20000],
        "counter",
    )
    points = meter["samples"]
    check(
        len(points) == 21
        and all(
            p["monotonic_ns"] == p["entry_ns"] == p["exit_ns"] == i * 100 * MS
            and p["power_mw"] == 10000
            and p["status"] == 0
            for i, p in enumerate(points)
        ),
        "coverage",
    )
    joules = sum(p["power_mw"] for p in points[:-1]) / 10000
    check(
        meter["joules"] == r["board_joules"] == r["eligible_j"] == joules
        and meter["average_watts"] == r["average_board_watts"] == joules / 2
        and r["measurement"]
        == dict(
            status="CONSISTENT", joules=joules, integrated_j=joules, tail_integral_j=7
        ),
        "energy",
    )
    check(
        r["scientific"] == "SYNTHETIC"
        and r["abstention"] is None
        and r["j_per_qualified"] == joules / qualified
        and r["board_joules_per_answer"] == joules / 4,
        "summary",
    )
    return qualified, joules / qualified


def verify(path):
    raw = Path(path).read_bytes()
    check(hashlib.sha256(raw).hexdigest() == PIN, "digest")
    return audit(json.loads(raw))


if __name__ == "__main__":
    print("Synthetic qualified, JQA:", verify(sys.argv[1]))
