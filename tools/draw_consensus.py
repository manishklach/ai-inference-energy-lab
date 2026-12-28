"""Regenerate the retrospective V9 consensus figure from published totals."""
from pathlib import Path


def render():
    colors = ("#a54423", "#546687", "#087268")
    counts = (43, 2, 2)
    assert sum(counts) == 47
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="412" viewBox="0 0 960 412" role="img" aria-labelledby="t d">',
        '<title id="t">What happened after two agents agreed on a wrong answer?</title>',
        '<desc id="d">In 47 wrong agreements on C, 43 final votes kept C, two changed to another wrong answer and two corrected the mistake.</desc>',
        '<rect width="960" height="412" rx="20" fill="#f4f7fb"/>',
        '<g font-family="DejaVu Sans,Arial,sans-serif">',
    ]

    def label(x, y, text, size, color="#152d47", weight=400):
        parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{text}</text>')

    label(36, 43, "ENERGYPILOT   /   V9 REPLAY     •     ADAPTIVE TEAM", 17, "#365d86", 700)
    label(36, 96, "All 47 wrong agreements were on C", 39, weight=700)
    label(36, 137, "Each square represents one decision where the first two agents agreed and were wrong.", 19)
    for i in range(sum(counts)):
        color = colors[0 if i < counts[0] else 1 if i < sum(counts[:2]) else 2]
        x, y = 37 + 33*(i%12), 178 + 34*(i//12)
        parts.append(f'<rect x="{x}" y="{y}" width="26" height="26" rx="5" fill="{color}"/>')
    for i, (count, text) in enumerate(zip(counts, ("Kept C", "Changed to another wrong answer", "Changed to the correct answer"))):
        label(486, 204+46*i, str(count), 28, colors[i], 700)
        label(546, 203+46*i, text, 21, colors[i], 700)
    label(36, 365, "144 decisions   /   58 initial agreements   /   47 wrong agreements", 20, weight=700)
    label(36, 394, "The replay shows what the agents chose. It cannot tell us why.", 18)
    return "\n".join(parts + ["</g></svg>", ""])


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "docs/figures/consensus.svg"
    path.write_text(render(), encoding="utf8")
