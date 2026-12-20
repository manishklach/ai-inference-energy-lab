"""CPU-only, self-contained synthetic illustrations generated from the checked reader."""

import sys, runpy
from pathlib import Path

root = Path(__file__).resolve().parents[1]
api = runpy.run_path(str(root / "verification/decision.py"))
x = api["example"]()
r = api["analyze"](x)
A, B, INK = "#005b73", "#923710", "#172739"


def label(x, y, text, color=INK, size=18):
    parts.append(
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{text}</text>'
    )


def line(a, b, c, d, col, width=2, dash=""):
    parts.append(
        f'<path d="M{a:g} {b:g}L{c:g} {d:g}" stroke="{col}" stroke-width="{width}" {dash}/>'
    )


def start(title, desc):
    parts[:] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 340" role="img"><title>{title}</title><desc>{desc}</desc><rect width="500" height="340" rx="12" fill="#f7fafc"/><g font-family="Arial,sans-serif">'
    ]
    label(18, 30, title, INK, 21)
    label(18, 55, "SYNTHETIC   /   EnergyEval   ·   decision/1", A, 16)


def save(name):
    data = ("\n".join(parts + ["</g></svg>"]) + "\n").encode()
    p = root / "docs" / ("decision-" + name + ".svg")
    if "--check" in sys.argv:
        if p.read_bytes().replace(b"\r\n", b"\n") != data:
            raise ValueError(name)
    else:
        p.write_bytes(data)


parts = []
start(
    "Who waits when dispatch changes?",
    "Symbols divide waiting, scripted prefill and decode. Times use one common origin.",
)
for j, (key, who) in enumerate(
    [("A", "early"), ("B", "early"), ("A", "peer"), ("B", "peer")]
):
    q = r[key]["trace"][who]
    y = 95 + j * 48
    label(15, y + 6, key + " " + who)
    scale = lambda v: 94 + v * 0.63
    times = [q[k] for k in ("due", "cutoff", "dispatch", "first", "end")]
    for l, u, color, w in zip(times, times[1:], ["#64748b", INK, A, B], [4, 9, 15, 15]):
        line(scale(l), y, scale(u), y, color, w)
    for t in times:
        line(scale(t), y - 10, scale(t), y + 10, INK)
    label(scale(times[-1]) - 15, y - 14, str(times[-1]), INK, 15)
label(18, 284, "Left to right, ms from origin · end labels")
label(18, 311, "Hold → queue → prefill → decode (scripted)")
save("request")
start(
    "Which energy boundary counts?",
    "Full counter span 0 to 1000 ms. Dashes indicate B. Vertical markers show arrivals and completion.",
)
for t in [0, 100, 160, 500, 575, 1000]:
    line(40 + t * 0.42, 79, 40 + t * 0.42, 220, "#98a7b4")
for k, col in [("A", A), ("B", B)]:
    pts = [
        (s["monotonic_ns"] / 1e6, s["power_mw"] / 1000)
        for s in x[k]["board"]["meter"]["samples"]
    ]
    for (t, p), (u, q) in zip(pts, pts[1:]):
        line(
            40 + t * 0.42,
            220 - p * 2,
            40 + u * 0.42,
            220 - q * 2,
            col,
            3,
            "" if k == "A" else 'stroke-dasharray="7 5"',
        )
    for t, p in pts:
        parts.append(f'<circle cx="{40+t*.42}" cy="{220-p*2}" r="4" fill="{col}"/>')
    label(
        40 if k == "A" else 255,
        276,
        f'{k} · {r[k]["meter"]["gross_mj"]/1000:g} J '
        + ("solid" if k == "A" else "dashed"),
        col,
    )
label(8, 94, "65", INK, 16)
label(15, 220, "0", INK, 16)
line(40, 220, 460, 220, INK)
label(35, 244, "0              W vs elapsed ms             1000")
label(20, 305, "Replies end at 500 / 575 ms. Keep the tail.")
label(20, 328, "Missing final sample → withhold.", B, 16)
save("power")
start(
    "Is the difference large enough?",
    "Control envelope and two sampling choices. Read cost is a synthetic assumption.",
)
band = r["control_mj"] / 1000
effect = r["effect_mj"] / 1000
label(20, 91, f"B − A {effect:g} J · shaded control range ±{band:g} J")
parts.append(
    f'<rect x="{250-70*band}" y="105" width="{140*band}" height="45" fill="#c1d9df"/>'
)
line(40, 128, 460, 128, INK)
line(250 + 70 * effect, 106, 250 + 70 * effect, 149, B, 7)
for j in [-3, 0, 3]:
    label(241 + 70 * j, 175, str(j))
label(20, 212, "Observer trade-off · assumed 10 µs/read")
p = [s["power_mw"] // 1000 for s in x["A"]["board"]["meter"]["samples"]]
for j, s in enumerate([p, p[::3] + p[-1:]]):
    y = 242 + 36 * j
    line(22, y, 22 + len(s) * 22, y, A, 12)
    label(166, y + 6, f"{len(s)*10} µs · missed peak {max(p)-max(s)} W")
label(18, 321, "Sparse series is a stress test, not eligible.", INK, 17)
save("uncertainty")
for name, title, steps in [
    (
        "system",
        "Where does evidence meet?",
        [
            "Client offers → scheduler → runtime",
            "Accelerator → observer → meter record",
            "Runtime replies → task oracle",
            "Meter + oracle → verifier → decision",
            "Failed custody → recovery review",
        ],
    ),
    (
        "recovery",
        "What prevents unsafe promotion?",
        [
            "Admit → monitor → detect failure",
            "Pause intake → retain checkpoint",
            "Fallback → replay unique work once",
            "Verify output → confirm cleanup",
            "Unresolved state → block promotion",
        ],
    ),
    (
        "bill",
        "What changes the invoice?",
        [
            f"Same work · {r['A']['qualified']} timely replies each",
            f"Gross · {r['A']['meter']['gross_mj']/1000:g} → {r['B']['meter']['gross_mj']/1000:g} J",
            f"Paid time · {x['seconds'][0]} → {x['seconds'][1]} s at 120 cents/h",
            f"Rental · {r['A']['modeled_cents']:g} → {r['B']['modeled_cents']:g} cents before recovery",
            "Net saving withheld · invoice missing",
        ],
    ),
]:
    start(title, "Read top to bottom. Final bar shows the stop condition.")
    for j, s in enumerate(steps):
        y = 93 + j * 49
        line(28, y - 17, 28, y + 7, B if j == 4 else A, 5)
        label(44, y, f"{j+1}   {s}", INK, 18)
    save(name)
