"""Draw editable diagrams from independently checked synthetic events."""

import json
import sys
from pathlib import Path
from html import escape
from audit_step import verify

out = Path(__file__).resolve().parents[1] / "docs" / "figures"
ink = "#142845"
teal = "#006e68"
red = "#ab422e"
blue = "#3158b4"


def label(x, y, msg, color=ink, size=18, anchor="start"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}">{escape(str(msg))}</text>'


def rect(x, y, w, h, color):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="4"/>'


def draw(name, title, lines, h):
    body = "\n".join(lines)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 {h}" font-family="Arial, sans-serif" role="img">
<title>{escape(title)}</title>
{rect(0,0,1100,h,"#f6f9fd")}
{label(32,36,"AI INFERENCE POWER & ENERGY LAB    /    SYNTHETIC CONTROL    /    NO PHYSICAL READINGS",teal,15)}
{label(32,80,title,ink,30)}
{body}
</svg>
"""
    (out / f"{name}.svg").write_bytes(svg.encode())


def main(path):
    q, jqa = verify(path)
    r = json.loads(Path(path).read_bytes())

    def x(t):
        return 134 + t * 0.00000045

    a = [
        rect(x(1300000000), 123, 315, 246, "#dce7fc"),
        label(1020, 146, "700 ms idle tail", blue, 16, "end"),
    ]
    for t in range(0, 2001, 250):
        p = x(t * 1000000)
        a.extend([rect(p, 125, 1, 245, "#becbe0"), label(p, 395, t, ink, 16, "middle")])
    for i, row in enumerate(r["requests"]):
        y = 166 + 56 * i
        due, admit, first, done = [
            x(row[k + "_ns"]) for k in ("due", "admission", "first", "completion")
        ]
        a.extend(
            [
                label(32, y + 6, f"Req {i}"),
                rect(admit, y - 6, done - admit, 12, teal),
                rect(due - 1, y - 18, 3, 36, ink),
                rect(admit - 6, y - 6, 12, 12, blue),
                f'<circle cx="{first}" cy="{y}" r="6" stroke="{teal}" fill="white" stroke-width="2"/>',
                rect(done - 4, y - 8, 8, 16, ink),
                rect(due + 269, y - 18, 3, 36, red),
            ]
        )
    a.extend(
        [
            label(
                30,
                433,
                "Host time (ms)     | due      ■ admitted      ○ first visible      ▮ terminal",
                ink,
            ),
            label(666, 433, "| completion deadline", red),
            label(
                30,
                466,
                "Bar spans admission to return, including internal waiting. Overlapping markers indicate ties.",
                teal,
            ),
        ]
    )
    draw("stepped", "Dispatch delay counts against the deadline", a, 495)

    b = [
        label(35, 126, "Request"),
        label(193, 126, "Exact sum"),
        label(355, 126, "On time"),
        label(510, 126, "Qualified"),
    ]
    for i, row in enumerate(r["requests"]):
        y = 172 + i * 46
        b.append(label(35, y, i))
        for pos, key in zip((193, 355, 510), ("correct", "timely", "qualified")):
            b.append(
                label(
                    pos, y, "Yes" if row[key] else "No", teal if row[key] else red, 21
                )
            )
    b.extend(
        [
            rect(675, 103, 395, 231, ink),
            label(695, 145, f"{q} qualified / 4 offered", "white", 25),
            label(695, 194, f"Valid simulation    {jqa:g} JQA", "white", 21),
            label(695, 240, "Missing meter    JQA undefined", "white", 21),
            label(695, 304, "The same two answers qualify.", "#8ce6da"),
        ]
    )
    draw("step-gates", "A missing meter changes the metric, not the answers", b, 365)
    c = []
    for x0, w, value, legend, color in [
        (35, 300, "6 J", "Qualified", teal),
        (335, 300, "6 J", "Late or wrong", red),
        (635, 50, "1 J", "Gap", ink),
        (685, 350, "7 J", "Tail", blue),
    ]:
        c.extend(
            [
                rect(x0, 142, w, 86, color),
                label(x0 + w / 2, 193, value, "white", 21, "middle"),
                label(x0 + w / 2, 260, legend, ink, 17, "middle"),
            ]
        )
    c.extend(
        [
            label(
                35,
                118,
                "10 W constant across 2 seconds, each request uses 300 ms of scripted service",
            ),
            label(35, 313, "20 J / 4 completed = 5 J each", ink, 24),
            label(528, 313, "20 J / 2 qualified = 10 JQA", teal, 24),
            label(
                35,
                355,
                "Intervals are disjoint in this serial script. Do not allocate concurrent board energy by request duration.",
            ),
        ]
    )
    draw(
        "step-tail", "All four attempts and both idle intervals consume energy", c, 383
    )
    d = []
    for i, (name, text) in enumerate(
        [
            (
                "Task evaluation",
                "Synthetic artifact, acceptance tests and repair history",
            ),
            ("Inference", "Scheduled arrivals, admission and token events"),
            (
                "EnergyEval",
                "Quality and deadline decisions plus a separate energy screen",
            ),
            (
                "Optimization research",
                "Future only: controlled alternatives, rights review and post-training",
            ),
        ]
    ):
        y = 110 + i * 81
        d.extend(
            [
                rect(35, y, 1030, 69, "#e0eafc" if i == 3 else "#d9f2ef"),
                label(54, y + 42, f"0{i+1}   {name}", blue if i == 3 else teal, 21),
                label(370, y + 42, text),
            ]
        )
    draw("step-platform", "How replay could inform a future controller", d, 452)


if __name__ == "__main__":
    main(sys.argv[1])
