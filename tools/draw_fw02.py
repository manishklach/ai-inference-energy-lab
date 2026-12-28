"""Regenerate the public figure from reviewed aggregate counts."""

from pathlib import Path


def chart(before, after):
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 552" width="960" height="552" role="img" aria-labelledby="t d">',
        '<title id="t">Does the decision survive a change of labels?</title>',
        f'<desc id="d">Of 36 reports, the base model solved {before} under all three label orders and the adapter solved {after}. Nearest text solved 15 and rules with structured inputs solved 36.</desc>',
        '<rect width="960" height="552" fill="#f3f6fb" rx="22"/>',
        '<g font-family="DejaVu Sans,Arial,sans-serif">',
    ]

    def label(x, y, t, size=18, color="#162d46", weight=400):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{t}</text>'
        )

    label(
        34,
        40,
        "ENERGYPILOT    /    FIREWORKS      •      INKLING 2 SMALL      /      4 UPDATES",
        16,
        "#31587a",
        700,
    )
    label(34, 92, "Does the decision survive a label change?", 36, weight=700)
    label(
        34,
        129,
        "Each block represents one synthetic report answered correctly in all three orders.",
        20,
    )
    for i, (name, count, color) in enumerate(
        [
            ("Before training", before, "#365d86"),
            ("After training", after, "#066a60"),
            ("Nearest text", 15, "#705495"),
            ("Structured rules", 36, "#485569"),
        ]
    ):
        assert 0 <= count <= 36
        y = 164 + 64 * i
        label(34, y + 25, name, 19, weight=700)
        for k in range(36):
            fill = color if k < count else "#d5dfed"
            out.append(
                f'<rect x="{232 + 17 * k}" y="{y}" width="14" height="34" rx="3" fill="{fill}"/>'
            )
        label(856, y + 26, f"{count} / 36", 20, weight=700)
    out.append('<rect x="30" y="428" width="900" height="98" fill="#142f4a" rx="15"/>')
    label(
        51,
        468,
        "The model ranks three supplied letters. It never writes an answer.",
        22,
        "white",
        700,
    )
    label(
        51,
        503,
        "Rules use manually structured facts. The other methods receive text.",
        19,
        "#deebf6",
    )
    return "\n".join(out + ["</g></svg>", ""])


if __name__ == "__main__":
    (Path(__file__).resolve().parents[1] / "docs/figures/fw02.svg").write_text(
        chart(10, 16), encoding="utf8"
    )
