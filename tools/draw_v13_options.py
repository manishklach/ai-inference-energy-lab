"""Rebuild the V13 specialist label control from reviewed aggregate counts."""
from pathlib import Path
from xml.sax.saxutils import escape

OPTION_DATA = {'baseline': {'n': 106, 'a': 55, 'first': 23},
 'tenant': {'n': 106, 'a': 54, 'first': 26}}


def draw_options(data):
    """n, a and first are counts for specialist calls with A outside the first position."""
    arms = (("baseline", "Baseline"), ("tenant", "With co-tenant"))
    descriptions = []
    for key, name in arms:
        n, a, first = (data[key][k] for k in ("n", "a", "first"))
        if any(type(v) is not int or v < 0 for v in (n, a, first)) or not n or a + first > n:
            raise ValueError("Expected disjoint choices within the A-later subset")
        descriptions.append(
            f"{name} had {n} eligible calls. Workers picked A {a} times, "
            f"the first displayed option {first} times and other responses {n-a-first} times."
        )
    ink, blue, teal, grey = "#162d46", "#315c89", "#087268", "#546682"
    desc = (
        "Illustration with a supported value of 430. Moving the options keeps the answer A. "
        "Relabeling changes it to C. All three answers decode to 430. "
        + " ".join(descriptions)
        + " The response schema always listed A first."
    )
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="793" viewBox="0 0 1060 793" role="img" aria-labelledby="t d">',
        '<title id="t">Do workers follow A or the first option?</title>',
        f'<desc id="d">{escape(desc)}</desc>',
        '<g font-family="DejaVu Sans,Arial,sans-serif">',
    ]

    def text(x, y, label, size=19, color=ink, weight=400, anchor="start"):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(label))}</text>'
        )

    def box(x, y, width, height, color, radius=0, stroke="none"):
        out.append(
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
            f'fill="{color}" stroke="{stroke}" stroke-width="1.5"/>'
        )

    box(0, 0, 1060, 793, "#f4f7fb", 22)
    text(36, 43, "ENERGYPILOT   /   V13     •     GRAVITON4     /     SPECIALIST VOTES", 17, blue, 700)
    text(36, 99, "Do workers follow A or the first option?", 41, weight=700)
    text(36, 142, "Illustration only. Two reports agree on 430 requests per second. Watch how the label changes.", 19)

    # Keep the three numeric values fixed. First change the order, then only the letters.
    examples = (
        ("Original options", "ABC", (430, 490, 570)),
        ("Move the options", "BCA", (490, 570, 430)),
        ("Change the labels", "BAC", (490, 570, 430)),
    )
    for i, (title, labels, values) in enumerate(examples):
        x = 36 + i*344
        box(x, 172, 300, 199, "#ffffff", 14, "#c5d6e6")
        text(x+150, 213, title, 21, ink, 700, "middle")
        for j, (label, value) in enumerate(zip(labels, values)):
            left = x+15+j*92
            active = value == 430
            fill = "#ffffff" if active else ink
            box(left, 235, 85, 76, teal if active else "#e4edf7", 8)
            text(left+42.5, 264, label, 18, fill, 700, "middle")
            text(left+42.5, 296, value, 23, fill, 700, "middle")
        answer = labels[values.index(430)]
        text(x+150, 348, f"{answer} decodes to 430", 19, teal, 700, "middle")
        if i < 2:
            out.append(
                f'<path d="M{x+310} 271 h23 m-8 -8 l8 8 l-8 8" stroke="{blue}" '
                'stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
            )

    text(36, 423, "What workers picked when A appeared second or third", 27, weight=700)
    text(36, 457, "Only these calls distinguish a vote for A from a vote for the first displayed option.", 19)
    text(36, 514, "Condition", 18, ink, 700)
    text(242, 514, "Share of calls", 18, ink, 700)
    for x, name, color in ((639, "Chose A", blue), (769, "Chose first", teal), (890, "Other", grey), (989, "Calls", ink)):
        text(x, 514, name, 18, color, 700, "middle")
    for i, (key, name) in enumerate(arms):
        n, a, first = (data[key][k] for k in ("n", "a", "first"))
        y = 556+i*62
        text(36, y+7, name, 20, ink, 700)
        pos = 0
        for column, count, color in ((639, a, blue), (769, first, teal), (890, n-a-first, grey)):
            if count:
                box(round(242+316*pos/n, 3), y-15, round(316*count/n, 3), 30, color)
            text(column, y+7, count, 22, color, 700, "middle")
            pos += count
        text(989, y+7, n, 22, ink, 700, "middle")

    box(36, 666, 988, 103, "#e1ebf6", 13)
    text(57, 706, "The output schema stayed A, B, C, U. This leaves a possible bias toward its first entry.", 19, ink, 700)
    text(57, 743, "Other includes U for stale or conflicting evidence. Any of the three vote groups can be correct.", 18, grey)
    return "\n".join(out + ["</g></svg>", ""])


if __name__ == "__main__":
    dest = Path(__file__).resolve().parents[1] / "docs/figures/v13-options.svg"
    dest.write_text(draw_options(OPTION_DATA), encoding="utf-8")
