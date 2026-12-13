"""Reconstruct a benchmark before describing qualification misses."""

import argparse
import json
from pathlib import Path
from .verify import verify


def diagnose(folder, pin):
    report = verify(folder, pin)
    counts = dict(qualified=0, incorrect_only=0, late_only=0, both=0, incomplete=0)
    for r in report["requests"]:
        if r["status"] != "complete":
            key = "incomplete"
        elif r["qualified"]:
            key = "qualified"
        elif r["correct"]:
            key = "late_only"
        else:
            key = "incorrect_only" if r["on_time"] else "both"
        counts[key] += 1
    return dict(
        schema="traffic-diagnosis/1",
        manifest=pin,
        outcomes=counts,
        scientific=report["scientific"],
        calibrated=report["calibrated"],
        j_per_qualified=report["j_per_qualified"],
        questions=[
            text
            for condition, text in (
                (counts["incomplete"], "Which attempts failed before completion?"),
                (
                    counts["incorrect_only"] + counts["both"],
                    "Which outputs violate the oracle?",
                ),
                (
                    counts["late_only"] + counts["both"],
                    "Compare queue and service time under matched arrivals.",
                ),
                (
                    not report["calibrated"],
                    "What independent meter evidence is missing?",
                ),
            )
            if condition
        ],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--pin", required=True)
    args = p.parse_args()
    print(json.dumps(diagnose(args.folder, args.pin), sort_keys=True))
