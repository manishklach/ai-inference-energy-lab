"""Rebuild three public V13 figures from the reviewed counters below. Standard library only."""
from pathlib import Path
from xml.sax.saxutils import escape

# Each arm covers the same 32 cases. pre_correct and final_correct include direct.
# median_width counts workers admitted per batch, peak counts overlapping streams.
DATA = {'baseline': {'direct': 12,
              'pre_correct': 12,
              'final_correct': 20,
              'wrong': 0,
              'lead_calls': 20,
              'elapsed_s': 125.54454600700001,
              'min_gib': 16.50103759765625,
              'median_width': 8.0,
              'peak': 8},
 'tenant': {'direct': 12,
            'pre_correct': 12,
            'final_correct': 20,
            'wrong': 0,
            'lead_calls': 20,
            'elapsed_s': 339.623858869,
            'min_gib': 6.048530578613281,
            'median_width': 2.0,
            'peak': 2}}

ARMS = (("baseline", "Baseline"), ("tenant", "With co-tenant"))
N = 32
INK, SLATE, PAPER = "#162d46", "#476078", "#f4f7fb"
BLUE, TEAL, RED = "#315c89", "#087268", "#a84324"
BORDER, TRACK, WHITE, VIOLET = "#c5d6e6", "#dce7f1", "#ffffff", "#6a51a3"


def validate(data):
    if set(data) != {key for key, _ in ARMS}:
        raise ValueError("Both matched conditions are required")
    for arm in data.values():
        direct, before, after, wrong, calls, peak = (
            arm[k] for k in ("direct", "pre_correct", "final_correct", "wrong", "lead_calls", "peak")
        )
        if any(type(n) is not int or n < 0 for n in (direct, before, after, wrong, calls, peak)):
            raise ValueError("Expected nonnegative integer counts")
        if not (direct == 12 and direct <= before <= after <= N - wrong):
            raise ValueError("Check cumulative correct counts and the denominator")
        if not after - before <= calls <= N - before:
            raise ValueError("Only unresolved handoffs may reach the lead once")
        if not (0 < arm["elapsed_s"] < float("inf") and 0 <= arm["min_gib"] <= 32
                and 0 < arm["median_width"] <= 8 and peak <= 8):
            raise ValueError("Invalid timing, memory or concurrency")


class Figure:
    def __init__(self, title, description, subtitle, height):
        self.out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="{height}" '
            f'viewBox="0 0 1060 {height}" role="img" aria-labelledby="t d">',
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(description)}</desc>',
            '<g font-family="DejaVu Sans,Arial,sans-serif">',
        ]
        self.box(0, 0, 1060, height, PAPER, 22)
        self.text(36, 43, "ENERGYPILOT   /   V13     •     GRAVITON4     /     SELECTIVE REVIEW", 17, BLUE, 700)
        self.text(36, 99, title, 41, INK, 700)
        self.text(36, 141, subtitle)

    def box(self, x, y, w, h, fill, radius=0, stroke="none"):
        self.out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        )

    def text(self, x, y, value, size=19, color=INK, weight=400, anchor="start"):
        self.out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'
        )

    def svg(self):
        return "\n".join(self.out + ["</g></svg>", ""])


def outcomes(r):
    """Partition each case once, by the stage that solved it or why it remains unsolved."""
    return (
        ("by rule", r["direct"], BLUE),
        ("by workers", r["pre_correct"] - r["direct"], VIOLET),
        ("valid holds", r["final_correct"] - r["pre_correct"], TEAL),
        ("withheld", N - r["final_correct"] - r["wrong"], TRACK),
        ("wrong", r["wrong"], RED),
    )


def decisions(data):
    validate(data)
    description = []
    for key, name in ARMS:
        r = data[key]
        counts = ", ".join(f"{n} {label}" for label, n, _ in outcomes(r))
        description.append(f'{name} had {r["pre_correct"]} correct before review and '
                           f'{r["final_correct"]} of 32 correct after {r["lead_calls"]} lead calls. '
                           f'Outcomes include {counts}.')
    g = Figure("Which decisions passed the checks?", " ".join(description),
               "The lead answered HOLD on every handoff. The evidence supported eight holds in each condition.",
               690)
    for idx, (key, name) in enumerate(ARMS):
        r = data[key]
        y = 174 + idx * 219
        g.box(27, y, 1006, 201, WHITE, 15, BORDER)
        g.text(53, y+46, name, 26, INK, 700)
        g.text(53, y+81, f'{r["lead_calls"]} lead calls', 20, SLATE)
        for x, title, value, color in (
            (446, "Correct before review", f'{r["pre_correct"]} / {N}', INK),
            (738, "Correct after review", f'{r["final_correct"]} / {N}', INK),
            (937, "Added", f'+{r["final_correct"] - r["pre_correct"]}', TEAL),
        ):
            g.text(x, y+37, title, 18, SLATE, 700, "middle")
            g.text(x, y+83, value, 35, color, 700, "middle")
        g.out.append(f'<path d="M571 {y+70} h43 m-10 -9 l10 9 -10 9" fill="none" '
                     f'stroke="{BLUE}" stroke-width="3" stroke-linejoin="round"/>')
        x = 52
        for label_x, (label, count, color) in zip((52, 235, 458, 644, 869), outcomes(r)):
            stroke = "#91abc3" if color == TRACK else "none"
            for _ in range(count):
                g.box(x, y+106, 26, 32, color, 4, stroke)
                x += 30
            g.box(label_x, y+159, 17, 17, color, 3, stroke)
            g.text(label_x+27, y+174, f"{count} {label}", 19, INK, 700)
    g.text(36, 634, "Each tile represents one case. The first three groups count toward the final correct total.", 19)
    g.text(36, 664, "A withheld decision stays unresolved. A wrong decision is an incorrect answer that passed the checks.",
           18, SLATE)
    return g.svg()


def memory(data):
    validate(data)
    description = []
    for key, name in ARMS:
        r = data[key]
        description.append(f'{name} had a minimum of {r["min_gib"]:.2f} GiB available, '
                           f'a median of {r["median_width"]:g} workers per batch, '
                           f'a peak of {r["peak"]} overlapping streams and '
                           f'{r["elapsed_s"]:.2f} seconds across 32 cases.')
    g = Figure("How did the scheduler respond?", " ".join(description),
               "On one 32 GiB Graviton4 host, a separate process used RAM during the co-tenant test.",
               731)
    panels = (
        ("min_gib", "Available memory", "Lowest sample during decisions", 32, ".2f", " GiB"),
        ("median_width", "Workers per batch", "Median number admitted together", 8, "g", ""),
        ("peak", "Peak overlap", "Concurrent specialist response streams", 8, "g", ""),
        ("elapsed_s", "Decision time", "Total elapsed across 32 matched cases",
         max(r["elapsed_s"] for r in data.values()), ".2f", " s"),
    )
    for i, (field, label, sub, limit, fmt, unit) in enumerate(panels):
        x, y = 27 + 513*(i % 2), 174 + 237*(i // 2)
        g.box(x, y, 493, 219, WHITE, 15, BORDER)
        g.text(x+24, y+39, label, 25, INK, 700)
        g.text(x+24, y+66, sub, 18, SLATE)
        for j, (key, name) in enumerate(ARMS):
            color = (BLUE, TEAL)[j]
            value = data[key][field]
            top = y+101+62*j
            g.text(x+24, top, name, 19, color, 700)
            g.text(x+468, top, f"{value:{fmt}}{unit}", 21, INK, 700, "end")
            g.box(x+24, top+10, 445, 17, TRACK, 4)
            if value:
                g.box(x+24, top+10, round(445*value/limit, 3), 17, color, 4)
    g.text(36, 674, "All bars start at zero. Scales end at 32 GiB, eight workers, eight streams or the longer total time.", 18)
    g.text(36, 705, "Overlap uses content arrival times at the client. Elapsed time alone cannot establish energy savings.", 18, SLATE)
    return g.svg()



# Total decision seconds for the ten handoffs per group. Columns are in execution order.
ORDER = {'baseline': (93.6244, 89.9673), 'tenant': (249.6538, 31.918)}


def order_chart(data):
    rows = [
        ("Baseline ran first", ("Baseline", "Co-tenant"), data["baseline"]),
        ("Co-tenant ran first", ("Co-tenant", "Baseline"), data["tenant"]),
    ]
    if not all(len(v)==2 and all(0<t<1e4 for t in v) for _,_,v in rows):
        raise ValueError("Two positive elapsed times expected per group")
    description = " ".join(f"{label}. First pass {v[0]:.2f} seconds, second pass {v[1]:.2f} seconds."
                           for label,_,v in rows)
    g = Figure("Why the order of the runs matters", description,
               "Each row compares the same ten handoffs twice. The two rows cover different handoffs.", 598)
    for i,title in enumerate(("First pass","Repeat pass")):
        g.text(306+368*i,197,title,21,SLATE,700)
    longest=max(max(v) for _,_,v in rows)
    for i,(label,names,times) in enumerate(rows):
        top=216+134*i
        g.box(24,top,1012,118,WHITE,12,BORDER)
        g.text(44,top+49,label,20,INK,700)
        g.text(44,top+80,"10 handoffs",18,SLATE)
        for j,(name,t) in enumerate(zip(names,times)):
            x=306+368*j
            color=BLUE if name=="Baseline" else TEAL
            g.text(x,top+46,name,19,color,700)
            g.text(x+324,top+46,f"{t:.2f} s",21,INK,700,"end")
            g.box(x,top+67,324,18,TRACK,5)
            g.box(x,top+67,round(t/longest*324,3),18,color,5)
    g.text(36,517,"Each bar shows total decision time on the same scale, starting at zero.",19)
    g.text(36,555,"Repeated prompts may reuse prior work. The trace does not directly identify cache hits.",18,SLATE)
    return g.svg()


if __name__ == "__main__":
    dest = Path(__file__).resolve().parents[1] / "docs/figures"
    (dest / "v13-decisions.svg").write_text(decisions(DATA), encoding="utf-8")
    (dest / "v13-memory.svg").write_text(memory(DATA), encoding="utf-8")
    (dest / "v13-order.svg").write_text(order_chart(ORDER), encoding="utf-8")
