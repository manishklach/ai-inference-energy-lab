"""Synthetic single-server deadline experiment. No model, meter or third-party dependencies."""

import argparse
import json
from pathlib import Path


def simulate(extra, shift=0):
    """Shift both peer arrivals and their absolute deadlines together."""
    if type(extra) is not bool or type(shift) is not int or not 0 <= shift <= 60:
        raise ValueError("Use a Boolean effort and an integer shift of 0–60 ms")
    # name, arrival, service, first-token limit, completion limit, oracle
    offered = [
        ("A", 0, 100 if extra else 30, 20, 150, extra),
        ("B", 25 + shift, 35, 60, 85, True),
        ("C", 60 + shift, 35, 70, 95, True),
    ]
    finish = 0
    rows = []
    for name, arrival, service, first_limit, limit, correct in offered:
        start = max(arrival, finish)
        finish = start + service
        first = start + 10
        rows.append(
            dict(
                id=name,
                arrival_ms=arrival,
                start_ms=start,
                first_ms=first,
                finish_ms=finish,
                wait_ms=start - arrival,
                first_due_ms=arrival + first_limit,
                due_ms=arrival + limit,
                correct=correct,
                qualified=correct
                and first <= arrival + first_limit
                and finish <= arrival + limit,
            )
        )
    if finish > 240:
        raise ValueError("Incomplete service window")
    q = sum(r["qualified"] for r in rows)
    joules, mills, mb = (30, 18, 12) if extra else (24, 12, 9)
    return dict(
        synthetic=True,
        effort="extended" if extra else "short",
        requests=rows,
        qualified=q,
        qualified_per_s=q / 0.24,
        joules=joules,
        usd=mills / 1000,
        host_to_device_MB=mb,
        per_qualified=dict(J=joules / q, USD=mills / (1000 * q), MB=mb / q) if q else None,
    )


def figure():
    """Render timelines and a sensitivity plot directly from the FCFS replay."""
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 566" role="img" aria-labelledby="title desc">',
        '<title id="title">The cost of one better answer</title>',
        '<desc id="desc">Synthetic timelines. Extended effort corrects A but delays B and C. Postponing both peers by 25 ms recovers both.</desc>',
        '<rect width="760" height="566" fill="#f7fafc" rx="14"/>',
        '<g font-family="Arial,sans-serif" font-size="15" fill="#142c41">',
    ]

    def label(x, y, s, size=15):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}">{s}</text>')

    def line(x, y, x2, y2, color="#c3d0da", width=1):
        out.append(
            f'<path d="M{x} {y} L{x2} {y2}" stroke="{color}" stroke-width="{width}"/>'
        )

    good, bad = "#006e68", "#a83623"
    label(22, 35, "The cost of one better answer", 24)
    label(583, 34, "SYNTHETIC  /  FCFS")
    label(
        22,
        64,
        "Arrival to start in gray    •    Execution in color    •    Vertical tick at completion deadline",
    )
    for t in range(0, 201, 40):
        x = 140 + 2 * t
        line(x, 99, x, 318)
        label(x - 5, 92, str(t))
    label(570, 92, "Elapsed ms")
    for i in (0, 1):
        run = simulate(bool(i))
        for j, r in enumerate(run["requests"]):
            y = 118 + i * 121 + j * 33
            label(22, y + 5, run["effort"].capitalize() if j == 0 else "")
            label(112, y + 5, r["id"])
            a, b, c, d = (
                140 + 2 * r[k + "_ms"] for k in ("arrival", "start", "finish", "due")
            )
            line(a, y, b, y, "#93a6b7", 6)
            line(b, y, c, y, good if r["qualified"] else bad, 18)
            line(d, y - 13, d, y + 13, "#142c41", 2)
            label(
                570,
                y + 5,
                (
                    "Qualified"
                    if r["qualified"]
                    else ("Late" if r["correct"] else "Incorrect")
                ),
            )
    label(22, 361, "When do both neighbors recover?", 21)
    label(22, 384, "Qualified answers per 240 ms window")
    for q in (1, 2, 3):
        y = 520 - 36 * q
        line(140, y, 620, y)
        label(110, y + 5, q)
    for shift in (0, 15, 25, 45, 60):
        x = 140 + 8 * shift
        label(x - 6, 516, shift)
    for extra, color in ((True, "#115bb0"), (False, "#006e68")):
        prev = None
        for shift in range(61):
            y = 520 - 36 * simulate(extra, shift)["qualified"]
            x = 140 + 8 * shift
            if shift:
                line(x - 8, prev, x, prev, color, 9 if extra else 3)
                line(x, prev, x, y, color, 4)
            prev = y
        line(623, y, 633, y, color, 4)
        label(636, y + 5, "Extended" if extra else "Short")
    label(178, 550, "Shift of both peer arrivals and deadlines (ms)")
    out.append("</g></svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--shift", type=int, default=0, help="0 to 60 ms")
    cli.add_argument("--draw", action="store_true")
    args = cli.parse_args()
    print(json.dumps([simulate(e, args.shift) for e in (False, True)], indent=2))
    if args.draw:
        (Path(__file__).resolve().parents[1] / "docs" / "neighbor-cost.svg").write_text(
            figure(), encoding="utf8", newline="\n"
        )
