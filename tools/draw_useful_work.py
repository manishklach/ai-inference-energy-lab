"""Render both public figures from an audited record. Run from the root."""

from argparse import ArgumentParser
from html import escape
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
audit = runpy.run_path(str(ROOT / "tools/audit_useful_work.py"))
INK, TEAL, RUST, BLUE = "#10253d", "#00665e", "#a4371c", "#214f9c"


def label(x, y, s, size=20, color=INK, anchor="start", weight=600):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'


def panel(x, y, w, h, color, r=10):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>'


def svg(title, h, parts):
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 {h}" font-family="Arial, sans-serif" role="img" aria-labelledby="title">',
            f'<title id="title">{escape(title)}</title>',
            panel(0, 0, 640, h, "#f1f5fa"),
            *parts,
            "</svg>",
            "",
        ]
    )


def comparison(data):
    record = data["services"]["B"]
    deadline = record["deadline_ms"]
    rows = record["requests"]
    ms = audit["MS"]
    seconds = record["window_ms"] / 1000
    pair = audit["replay"](data, deadline)
    a, b = pair.values()
    change = 100 * (b["jqa"] / a["jqa"] - 1)
    gross = 100 * (b["joules"] / a["joules"] - 1)
    parts = [
        panel(0, 0, 640, 66, INK),
        label(18, 27, "Synthetic CPU example", 20, "white"),
        label(18, 52, f"{seconds:g} seconds per service", 18, "#b8d5ff"),
        label(619, 27, f"{gross:+.0f}% gross energy", 21, "#79ede2", "end"),
        label(619, 53, f"{change:+.1f}% J per qualified answer", 21, "#ffbea6", "end"),
        label(18, 94, "Request ID", 17),
        label(410, 94, "Gross", 17, anchor="middle"),
        label(504, 94, "Qualified", 17, anchor="middle"),
        label(597, 94, "JQA", 17, anchor="middle"),
    ]
    for n, (name, r) in enumerate(pair.items()):
        y = 124 + n * 58
        parts.extend(
            [
                panel(9, y - 24, 622, 50, "white"),
                label(18, y + 8, name, 24),
                label(410, y + 7, f"{r['joules']:g} J", 22, anchor="middle"),
                label(504, y + 7, f"{len(r['ids'])}/{len(rows)}", 22, anchor="middle"),
                label(597, y + 7, f"{r['jqa']:.2f}", 22, RUST if n else INK, "middle"),
            ]
        )
        for i in range(1, len(rows) + 1):
            x = 56 + (i - 1) * 26
            parts.append(
                panel(x - 12, y - 16, 24, 32, TEAL, 3)
                if i in r["ids"]
                else f'<path d="M{x} {y-21}l13 21 -13 21 -13 -21Z" fill="{RUST}"/>'
            )
            parts.append(label(x, y + 5, i, 15, "white", "middle"))
    parts.extend(
        [
            panel(18, 222, 18, 18, TEAL, 2),
            label(44, 238, "Correct on time", 18, TEAL),
            f'<path d="M245 219l10 12 -10 12 -10 -12Z" fill="{RUST}"/>',
            label(265, 238, "Correct late", 18, RUST),
            label(620, 238, f"{deadline} ms limit", 18, INK, "end"),
        ]
    )
    parts.extend(
        [
            panel(12, 256, 616, 184, "white"),
            label(26, 284, "B   /   Arrival to delivery", 21),
            label(608, 283, "Due time  /  Latency", 17, BLUE, "end"),
        ]
    )
    scale = 276 / max(r["latency_ns"] / ms for r in rows)
    for index, r in enumerate(rows[-4:]):
        y = 308 + index * 30
        late = r["id"] not in b["ids"]
        duration = r["latency_ns"] / ms
        color = RUST if late else TEAL
        parts.extend(
            [
                label(26, y + 6, f'#{r["id"]}   {r["due_ns"]/ms:,.0f} ms', 17),
                panel(185, y - 6, duration * scale, 12, color, 3),
                label(
                    610,
                    y + 6,
                    f'{duration:g} ms  {"late" if late else "pass"}',
                    17,
                    color,
                    "end",
                ),
            ]
        )
    x = 185 + deadline * scale
    parts.extend(
        [
            f'<path d="M{x} 294v120" stroke="{INK}" stroke-width="3" stroke-dasharray="4 3"/>',
            label(
                26,
                431,
                f"Gross interval 0 to {seconds:g} s includes idle and late work.",
                17,
            ),
            panel(12, 448, 616, 49, INK),
            label(
                25,
                479,
                "Missing meter  /  keep service failure, withhold JQA",
                19,
                "white",
            ),
        ]
    )
    return svg(
        "Synthetic CPU example. " + f"{gross:+.0f}% energy, {change:+.1f}% JQA for B.",
        510,
        parts,
    )


def roadmap():
    parts = [
        label(20, 33, "From applications to silicon", 26),
        label(620, 32, "PUBLIC REPLAY", 16, TEAL, "end"),
    ]
    for i, (name, description) in enumerate(
        [
            ("01   Application", "One task includes every repair."),
            ("02   Model", "Check tokens and the terminal event."),
            ("03   Serving", "Time delivery from scheduled arrival."),
            ("04   Runtime", "Align dispatch and device events."),
            ("05   Board", "Count the gross interval once."),
        ]
    ):
        y = 48 + i * 57
        parts.extend(
            [
                panel(15, y, 610, 50, "white"),
                panel(15, y, 6, 50, TEAL, 2),
                label(33, y + 32, name, 19, TEAL),
                label(202, y + 32, description, 19),
            ]
        )
    parts.extend(
        [
            panel(15, 336, 610, 75, "#ffe8df"),
            label(32, 364, "WITHHOLD COMPARISON", 18, RUST),
            label(
                32,
                392,
                "Missing coverage or an incompatible boundary.",
                19,
            ),
            panel(15, 422, 610, 75, "#e0eafb"),
            label(32, 449, "OPEN  /  ACCELERATOR MEASUREMENT", 18, BLUE),
            label(32, 478, "Which memory events need direct counters?", 19),
            panel(15, 508, 610, 75, INK),
            label(32, 535, "FUTURE  /  DESIGN FEEDBACK", 18, "#79ede2"),
            label(
                32,
                564,
                "Test learned scheduling and hardware trade-offs.",
                19,
                "white",
            ),
        ]
    )
    return svg(
        "Public artifacts, limits on comparison and research directions", 597, parts
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("record")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    record = audit["verify"](args.record)
    for name, body in [
        ("useful-work", comparison(record)),
        ("applications-to-silicon", roadmap()),
    ]:
        path = ROOT / "docs/figures" / (name + ".svg")
        if args.check:
            if path.read_text(encoding="utf8") != body:
                raise SystemExit(f"stale figure: {name}")
        else:
            path.write_text(body, encoding="utf8", newline="\n")
