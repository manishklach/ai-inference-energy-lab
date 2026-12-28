"""Draw the planned V15 routing flow from synthetic input counts. Standard library only."""

from pathlib import Path
from xml.sax.saxutils import escape


# Counts describe the challenge design before any specialists run.
REVIEW, HOLD, SINGLE, CHOICE = 2, 5, 9, 16
INK, SLATE, PAPER = "#162d46", "#476078", "#f4f7fb"
BLUE, TEAL, RED, VIOLET = "#315c89", "#087268", "#a84324", "#6a51a3"
BORDER, PALE, WHITE = "#c5d6e6", "#e4edf7", "#ffffff"


def draw():
    direct = REVIEW + HOLD + SINGLE
    total = direct + CHOICE
    title = "When to ask specialists"
    description = (
        f"Design for {total} fresh synthetic handoffs. Verify the owner's current permission "
        f"and check site health, locality, latency and capacity. The gate handles {direct} "
        f"without a vote. Review {REVIEW} with expired or conflicting authority, hold {HOLD} "
        f"with no qualifying site and route {SINGLE} with exactly one. In the other {CHOICE}, "
        "two sites qualify. Ask two specialists which site the brief favors. Add two more "
        "if needed, then four more if still needed. Route when resolved. Send any choice "
        "still unresolved after eight specialists for review."
    )
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="700" height="1020" '
        'viewBox="0 0 700 1020" role="img" aria-labelledby="t d">',
        f'<title id="t">{escape(title)}</title>',
        f'<desc id="d">{escape(description)}</desc>',
        '<g font-family="DejaVu Sans,Arial,sans-serif">',
    ]

    def box(x, y, w, h, fill, radius=0, stroke="none"):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
                   f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')

    def text(x, y, value, size=24, color=INK, weight=400, anchor="middle"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{escape(value)}</text>')

    def line(path):
        out.append(f'<path d="{path}" fill="none" stroke="{BLUE}" stroke-width="3" '
                   'stroke-linejoin="round" stroke-linecap="round"/>')

    def down(x, top, tip):
        line(f"M{x} {top} V{tip - 7}")
        out.append(f'<path d="M{x} {tip} l-8 -12 h16 Z" fill="{BLUE}"/>')

    box(0, 0, 700, 1020, PAPER, 22)
    text(26, 41, "ENERGYPILOT   /   V15     •     GRAVITON4   /   DESIGN", 20, BLUE, 700, "start")
    text(24, 102, title, 46, INK, 700, "start")
    text(26, 146, f"Test design for {total} fresh synthetic handoffs", 26, SLATE, 400, "start")

    box(22, 176, 656, 142, INK, 16)
    text(350, 219, "Verify permission and fit", 31, WHITE, 700)
    text(350, 260, "Check the owner’s current instructions, then", 25, WHITE)
    text(350, 293, "site health, locality, latency and capacity.", 25, WHITE)
    line("M350 318 V345 M180 345 H520")

    for x, heading, first, second in (
        (180, f"{direct} need no vote", "The gate determines", "the next step."),
        (520, f"{CHOICE} need a vote", "Two sites qualify. Use", "the brief to choose."),
    ):
        down(x, 345, 374)
        box(x - 158, 378, 316, 617, WHITE, 16, BORDER)
        box(x - 157, 379, 314, 63, PALE, 15)
        box(x - 157, 409, 314, 33, PALE)
        text(x, 420, heading, 27, BLUE, 700)
        text(x, 481, first)
        text(x, 513, second)

    # These are mutually exclusive alternatives, so there are no arrows between them.
    for i, (count, action, color, first, second) in enumerate((
        (REVIEW, "REVIEW", VIOLET, "Expired or conflicting", "owner permissions"),
        (HOLD, "HOLD", RED, "No permitted site", "meets all limits."),
        (SINGLE, "ROUTE", TEAL, "Exactly one site", "qualifies."),
    )):
        y = 544 + 146 * i
        box(44, y, 272, 2, BORDER)
        text(180, y + 47, f"{count}  {action}", 32, color, 700)
        text(180, y + 86, first)
        text(180, y + 117, second)

    # Additional specialists are conditional. The design assigns no counts to stops.
    for i, label in enumerate(("Ask 2 specialists", "If needed, add 2", "If needed, add 4")):
        y = 544 + 93 * i
        if i:
            down(520, y - 34, y - 4)
        box(382, y, 276, 58, PALE, 10)
        text(520, y + 38, label, 25, BLUE, 700)
    for i, (condition, action, color) in enumerate((
        ("Clear at any stage", "ROUTE", TEAL),
        ("Unresolved after 8", "REVIEW", VIOLET),
    )):
        y = 808 + 90 * i
        box(384, y, 272, 2, BORDER)
        text(520, y + 35, condition, 24)
        text(520, y + 71, action, 27, color, 700)

    return "\n".join(out + ["</g></svg>", ""])


if __name__ == "__main__":
    dest = Path(__file__).resolve().parents[1] / "docs/figures/v15-flow.svg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(draw(), encoding="utf-8")
