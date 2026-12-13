"""Offline AB/BA observer cost control. Inputs are independently frozen work units."""

import json, re, sys
from statistics import median
from pathlib import Path


def compare(rows):
    if len(rows) != 8:
        raise ValueError("four complete pairs required")
    first = rows[0]
    for key in ("device", "runtime", "workload_sha256", "output_sha256"):
        if not first[key] or any(r[key] != first[key] for r in rows):
            raise ValueError("changed " + key)
    for k in ("workload_sha256", "output_sha256"):
        if not re.fullmatch("[a-f0-9]{64}", first[k]):
            raise ValueError(k)
    for i, r in enumerate(rows):
        if (
            r["arm"] != "ABBAABBA"[i]
            or r["block"] != i // 2
            or r["ok"] is not True
            or type(r["elapsed_ns"]) is not int
            or r["elapsed_ns"] <= 0
        ):
            raise ValueError("failed, reordered or incomplete work")
    ratios = []
    for i in range(0, 8, 2):
        pair = {r["arm"]: r["elapsed_ns"] for r in rows[i : i + 2]}
        ratios.append((pair["B"] - pair["A"]) / pair["A"])
    return dict(
        fractional_overhead=ratios,
        median=median(ratios),
        all_within_5pct=all(abs(x) <= 0.05 for x in ratios),
        calibrated=False,
    )


if __name__ == "__main__":
    print(json.dumps(compare(json.loads(Path(sys.argv[1]).read_bytes()))))
