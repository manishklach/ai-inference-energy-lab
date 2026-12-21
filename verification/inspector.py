"""Render a standalone, offline, summary-only diagnostic report."""

import argparse
import json
import math
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = "id run model config hardware family workload outcome status source".split()
TIMES = "arrival_ms deadline_ms start_ms first_ms finish_ms tokens recovery_ms".split()
TRACES = ("power", "memory", "io")


def fixture():
    simulate = runpy.run_path(str(HERE / "neighbors.py"))["simulate"]
    requests, windows = [], []
    for extra in (False, True):
        arm = simulate(extra)
        name = arm["effort"]
        status = "disagree" if extra else "illustrative"
        for block in range(2):
            prefix = "XY"[block]
            for i, r in enumerate(arm["requests"]):
                requests.append(
                    dict(
                        id=prefix + r["id"],
                        run=name,
                        config=name,
                        model="Model A",
                        hardware="Device A",
                        family="planning" if not i else "lookup",
                        workload="burst",
                        source="synthetic",
                        outcome=(
                            "qualified"
                            if r["qualified"]
                            else ("late" if r["correct"] else "incorrect")
                        ),
                        tokens=(80 if extra else 10) if not i else 16,
                        effort=name if not i else "standard",
                        blocker=prefix + "AB"[i - 1] if i else None,
                        status=status,
                        **{
                            k: r["due_ms" if k == "deadline_ms" else k] + 240 * block
                            for k in TIMES[:5]
                        },
                    )
                )
        # Each period is 120 ms. Endpoints repeat, so trapezoids integrate exactly.
        watts = 150 if extra else 100
        windows.append(
            dict(
                run=name,
                domain="Board",
                status=status,
                counter_j=2 * arm["joules"],
                sampled_j=watts * 0.48,
                usd=2 * arm["usd"],
                power=[[40 * i, watts + (i % 3 - 1) * 30] for i in range(13)],
                memory=[
                    [0, 900],
                    [30, 1200],
                    [170, 1200],
                    [210, 900],
                    [270, 1200],
                    [410, 1200],
                    [480, 900],
                ],
                io=[
                    [0, 0],
                    [15, 800 if extra else 600],
                    [30, 0],
                    [240, 0],
                    [255, 800 if extra else 600],
                    [270, 0],
                    [480, 0],
                ],
            )
        )
    requests.append(
        dict(
            run="fault",
            id="Z",
            model="Model B",
            hardware="Device B",
            config="restart",
            workload="isolated",
            source="synthetic",
            family="lookup",
            outcome="timeout",
            arrival_ms=0,
            deadline_ms=70,
            start_ms=2,
            status="unavailable",
            recovery_ms=84,
        )
    )
    return dict(requests=requests, windows=windows)


def number(x):
    if type(x) not in (int, float) or not math.isfinite(x) or not 0 <= x <= 2**53 - 1:
        raise ValueError("Expected finite nonnegative number")
    return x


def labels(row, required, optional=()):
    if not isinstance(row, dict) or not set(required) <= row.keys() <= set(
        required
    ) | set(optional):
        raise ValueError("Invalid fields")
    for k in required:
        if not isinstance(row[k], str) or not row[k].strip() or len(row[k]) > 180:
            raise ValueError("Expected short labels")


def validate(data):
    labels(data, (), ("requests", "windows"))
    rows = data.get("requests")
    windows = data.get("windows", [])
    if not isinstance(rows, list) or not rows or not isinstance(windows, list):
        raise ValueError("Missing requests or invalid windows")
    seen = set()
    runs = {}
    for r in rows:
        labels(r, LABELS, TIMES + ["blocker", "effort"])
        for k in ("blocker", "effort"):
            if r.get(k) is not None:
                labels({k: r[k]}, [k])
        key = (r["run"], r["id"])
        group = tuple(r[k] for k in ("hardware", "model", "config", "source", "status"))
        if (
            key in seen
            or runs.setdefault(r["run"], group) != group
            or r["source"] not in ("synthetic", "measured", "modeled")
        ):
            raise ValueError("Invalid request identity, provenance or mixed run")
        seen.add(key)
        for k in TIMES:
            if k in TIMES[:2] or r.get(k) is not None:
                number(r.get(k))
        times = [
            r[k]
            for k in ("arrival_ms", "start_ms", "first_ms", "finish_ms")
            if r.get(k) is not None
        ]
        if times != sorted(times) or r["deadline_ms"] < times[0]:
            raise ValueError("Clock order")
        if r["outcome"] == "qualified" and (
            r.get("finish_ms") is None or r["finish_ms"] > r["deadline_ms"]
        ):
            raise ValueError("Unsubstantiated completion")
    for w in windows:
        quantities = ("counter_j", "sampled_j", "usd")
        labels(w, ("run", "domain", "status"), quantities + TRACES)
        if w["run"] not in runs or runs.pop(w["run"])[-1] != w["status"]:
            raise ValueError("Window linkage")
        for k in quantities:
            if w.get(k) is not None:
                number(w[k])
        for k in TRACES:
            last = -1
            for t, v in w.get(k) or []:
                if number(t) <= last:
                    raise ValueError("Sample order")
                last = t
                number(v)
    return data


def render(data, *, paired=False):
    case = None
    if paired:
        import runpy

        pair = runpy.run_path(str(HERE / "paired.py"))
        case = pair["report"](pair["fixture"]())
    page = (HERE / "inspector.html").read_text("utf8")
    page = page.replace(
        "MATCHED_PAYLOAD", json.dumps(case, allow_nan=False).replace("<", "\\u003c")
    )
    return page.replace(
        "REPORT_PAYLOAD",
        json.dumps(validate(data), ensure_ascii=True, allow_nan=False).replace(
            "<", "\\u003c"
        ),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--data", type=Path)
    args = cli.parse_args()
    if args.output.suffix.lower() != ".html" or args.output.exists():
        cli.error("Choose a new .html output path")
    payload = (
        fixture() if args.data is None else json.loads(args.data.read_text("utf-8-sig"))
    )
    page = render(payload, paired=args.data is None)
    with args.output.open("x", encoding="utf8", newline="\n") as out:
        out.write(page)
