"""Draw V11 from the reviewed incident totals. No raw logs or external packages."""
from pathlib import Path
from xml.sax.saxutils import escape

ROWS = [('Rules only', 32, 0, 0, 0), ('Lead only', 8, 23, 1, 32), ('Full team', 8, 24, 0, 288), ('Selective', 17, 0, 15, 76)]


def draw(rows):
    """Each row is (policy, correct, wrong, unresolved, model calls)."""
    count = 8 * 4
    if len(rows) != 4 or len({r[0] for r in rows}) != 4:
        raise ValueError("Expected four distinct policies")
    for name, *values in rows:
        if len(values) != 4 or any(type(v) is not int or v < 0 for v in values):
            raise ValueError("Counts must be nonnegative integers")
        if sum(values[:3]) != count:
            raise ValueError("Each policy must account for every incident update")
    scale = max(1, max(r[4] for r in rows))
    ink, blue, teal, red, slate = "#162d46", "#315c89", "#087268", "#a84324", "#596884"
    colors = teal, red, slate
    desc = " ".join(
        f"{name} recorded {c} correct, {w} wrong and {u} unresolved with {m} model calls."
        for name, c, w, u, m in rows
    )
    desc += (
        " The selective policy routes complete facts to the rules. For missing fields,"
        " three parallel extractors must agree with supporting evidence. Otherwise a"
        " larger reviewer gets one chance. Unsupported answers are withheld."
    )
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="810" viewBox="0 0 1000 810" role="img" aria-labelledby="t d">',
        '<title id="t">When can the team skip inference?</title>',
        f'<desc id="d">{escape(desc)}</desc>',
        '<g font-family="DejaVu Sans,Arial,sans-serif">',
    ]

    def text(x, y, message, size=18, color=ink, weight=400, anchor="start"):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(message))}</text>'
        )

    def rect(x, y, width, height, color, radius=0, stroke="none"):
        out.append(
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
            f'fill="{color}" stroke="{stroke}" stroke-width="1.5"/>'
        )

    def node(x, y, width, lines, fill="#ffffff", color=ink, stroke="#b4c7db"):
        rect(x, y, width, 58, fill, 10, stroke)
        for j, label in enumerate(lines):
            text(x+width/2, y+35+21*j-10.5*(len(lines)-1), label, 17, color, 700, "middle")

    def arrow(path, x, y, color, angle=0):
        out.append(
            f'<path d="{path}" stroke="{color}" stroke-width="2.5" fill="none"/>'
            f'<path d="M-10 -5 L0 0 L-10 5 Z" transform="translate({x} {y}) rotate({angle})" fill="{color}"/>'
        )

    rect(0, 0, 1000, 810, "#f4f7fb", 22)
    text(36, 43, "ENERGYPILOT   /   V11     •     GRAVITON4     /     QWEN3", 17, blue, 700)
    text(36, 99, "When can the team skip inference?", 42, weight=700)
    text(36, 141, "Every policy saw the same eight synthetic incidents with four updates each.", 21)

    text(36, 195, "Policy", 18, blue, 700)
    text(183, 195, f"{count} decisions", 18, blue, 700)
    centers = 552, 636, 741
    for x, label, color in zip(centers, ["Correct", "Wrong", "Unresolved"], colors):
        text(x, 195, label, 17, color, 700, "middle")
    text(963, 195, "Model calls", 18, blue, 700, "end")
    for i, (name, correct, wrong, unresolved, calls) in enumerate(rows):
        y = 233 + 54*i
        text(36, y+7, name, 20, weight=700)
        left = 183
        for x, value, color in zip(centers, [correct, wrong, unresolved], colors):
            text(x, y+7, value, 21, color, 700, "middle")
            if value:
                rect(left, y-14, value*10, 28, color)
                left += value*10
        rect(820, y-7, 92, 14, "#dce5ef", 3)
        if calls:
            rect(820, y-7, round(calls/scale*92, 2), 14, blue, 3)
        text(963, y+7, calls, 20, blue, 700, "end")

    text(36, 450, "A required hold counts as correct. Unresolved decisions remain in the total.", 19)
    rect(26, 481, 948, 303, "#e4edf7", 17)
    text(48, 521, "How the selective policy routes a decision", 24, weight=700)
    node(48, 547, 150, ["All facts", "present"])
    node(48, 649, 150, ["Field", "missing"])
    node(234, 649, 141, ["3 parallel", "extractors"])
    node(411, 649, 198, ["All three agree", "with evidence?"])
    node(659, 649, 130, ["Larger", "reviewer"])
    node(825, 649, 127, ["Evidence", "verified?"])
    node(825, 547, 127, ["Apply", "rules"], teal, "#ffffff", teal)
    arrow("M199 576 H816", 822, 576, teal)
    text(342, 564, "No model calls", 17, teal, 700, "middle")
    arrow("M199 678 H226", 232, 678, blue)
    arrow("M376 678 H403", 409, 678, blue)
    arrow("M510 648 V576", 510, 578, teal, -90)
    text(521, 620, "Yes", 16, teal, 700)
    arrow("M610 678 H651", 657, 678, red)
    text(634, 666, "No", 16, red, 700, "middle")
    arrow("M790 678 H817", 823, 678, blue)
    arrow("M888 648 V614", 888, 608, teal, -90)
    text(900, 634, "Yes", 16, teal, 700)
    arrow("M888 708 V737", 888, 743, red, 90)
    text(900, 731, "No", 16, red, 700)
    text(888, 764, "Withhold", 17, red, 700, "middle")
    text(48, 757, "The full team asks eight specialists in parallel, then a lead.", 18, blue)
    return "\n".join(out + ["</g></svg>", ""])


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "docs/figures/graviton-v11.svg"
    target.write_text(draw(ROWS), encoding="utf-8")
