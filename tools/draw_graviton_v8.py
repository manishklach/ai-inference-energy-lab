"""Public aggregates, reproducible with Python only."""

from pathlib import Path


def draw(n, rows):
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 560" width="960" height="560" role="img" aria-labelledby="t d">',
        '<title id="t">What happens when a second review is optional?</title>',
        '<desc id="d">Compare calls, correct decisions and unresolved cases on the same synthetic reports. The verifier has access to structured facts.</desc>',
        '<rect width="960" height="560" fill="#f3f6fb" rx="22"/>',
        '<g font-family="DejaVu Sans,Arial,sans-serif">',
    ]

    def label(x, y, t, size=18, color="#162d46", weight=400):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{t}</text>'
        )

    label(
        36,
        43,
        f"ENERGYPILOT  /  V8      •      GRAVITON4      /      {n} PAIRED VISITS",
        17,
        "#365d86",
        700,
    )
    label(35, 97, "When does a second review help?", 40, weight=700)
    label(36, 144, "Model calls", 21, weight=700)
    for i, (name, calls, right, wrong, hold) in enumerate(rows):
        assert right + wrong + hold == n
        y = 166 + 55 * i
        label(36, y + 25, name, 19, weight=700)
        width = 610 * calls / (2 * n)
        out.append(
            f'<rect x="220" y="{y}" width="{width}" height="34" rx="5" fill="#365d86"/>'
        )
        label(231 + width, y + 25, str(calls), 20, weight=700)
        y += 189
        label(36, y + 26, name, 19, weight=700)
        x = 220
        for count, color in zip(
            [right, wrong, hold], ["#08695f", "#aa3624", "#665280"]
        ):
            if count:
                width = 700 * count / n
                out.append(
                    f'<rect x="{x}" y="{y}" width="{width}" height="36" fill="{color}"/>'
                )
                if width > 36:
                    label(x + width / 2 - 12, y + 25, str(count), 19, "white", 700)
                x += width
    label(36, 326, "Outcomes", 21, weight=700)
    for i, (name, color) in enumerate(
        zip(["Correct", "Wrong", "Unresolved"], ["#08695f", "#aa3624", "#665280"])
    ):
        label(220 + i * 195, 326, "■  " + name, 19, color, 700)
    label(
        36,
        498,
        "The verifier checks structured facts and can withhold an answer.",
        21,
        weight=700,
    )
    label(
        36, 531, "A correct abstention counts as correct. No hardware was switched.", 19
    )
    return "\n".join(out + ["</g></svg>", ""])


if __name__ == "__main__":
    (Path(__file__).resolve().parents[1] / "docs/figures/graviton-v8.svg").write_text(
        draw(
            1008,
            [("Always review", 2016, 359, 649, 0), ("Verify first", 1645, 562, 0, 446)],
        ),
        encoding="utf8",
    )
