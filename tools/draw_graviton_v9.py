"""Draw a summary from reviewed aggregates with only the standard library."""
from pathlib import Path


def draw(n, rows, c):
    output = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="636" viewBox="0 0 1000 636" role="img" aria-labelledby="title desc">',
        '<title id="title">Do more reviewers improve deployment decisions?</title>',
        '<desc id="desc">Calls, correct decisions and frequency of choosing C on the same synthetic deployment tasks. The final two columns use the same scale.</desc>',
        '<rect width="1000" height="636" rx="22" fill="#f4f7fb"/>',
        '<g font-family="DejaVu Sans,Arial,sans-serif">',
    ]

    def label(x, y, message, size=19, color="#162d46", weight=400):
        output.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{message}</text>'
        )

    label(38, 45, f"ENERGYPILOT   /   V9      •      GRAVITON4      /      {n} DECISIONS PER POLICY", 17, "#365d86", 700)
    label(38, 101, "Do more reviewers improve decisions?", 41, weight=700)
    label(38, 143, "Each team saw the same plans, a constraint change, a conflict and a recovery.", 21)
    for x, title in zip([38, 235, 496, 757], ["Policy", "Model calls", "Correct", "Chose C"]):
        label(x, 206, title, 22, weight=700)
    for i, (name, calls, right, chosen) in enumerate(rows):
        y = 263 + i * 75
        label(38, y, name, 21, weight=700)
        for j, value in enumerate([calls, right, chosen]):
            x = 235 + 261*j
            scale = n * (10 if j == 0 else 1)
            assert 0 <= value <= scale
            color = ["#365d86", "#087268", "#ad481e"][j]
            label(x, y-4, f"{value:,}" if j == 0 else f"{value} / {n}", 21, color, 700)
            for w, fill in [(199, "#dce5ee"), (199*value/scale, color)]:
                output.append(f'<rect x="{x}" y="{y+8}" width="{w:.3f}" height="12" fill="{fill}" rx="4"/>')
    output.append('<rect x="35" y="467" width="930" height="100" rx="12" fill="#e2ebf4"/>')
    label(54, 506, f"Always choosing C would score {c} / {n}.", 24, weight=700)
    label(54, 544, f"A rule using the structured inputs scored {n} / {n} with no model calls.", 21)
    label(38, 607, "One shared model. A correct hold counts as a success. No electrical energy was measured.", 18)
    return "\n".join(output + ['</g></svg>', ''])


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "docs/figures/graviton-v9.svg"
    target.write_text(draw(144, [('Ten roles', 1440, 37, 126), ('Five roles', 720, 41, 120), ('Adaptive', 690, 42, 136)], 42), encoding="utf-8")
