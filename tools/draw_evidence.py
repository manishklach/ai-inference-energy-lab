"""Render independently specified teaching examples using only the standard library."""

from pathlib import Path
from html import escape
import sys
from xml.etree import ElementTree as ET

DOC = Path(__file__).resolve().parents[1] / "docs"
mint, amber, blue, ink, muted = "#64e2ca", "#ffcd85", "#8bbcff", "#101e32", "#c6d6e8"


def canvas(tag, title, desc):
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="400" viewBox="0 0 1040 400" role="img"><title>{escape(title)}</title><desc>{escape(desc)}</desc><rect width="1040" height="400" rx="18" fill="{ink}"/><g font-family="DejaVu Sans, sans-serif">'
    ]

    def label(x, y, text, size=17, color=muted):
        parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{escape(str(text))}</text>'
        )

    def box(x, y, w, h, color):
        parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="5"/>'
        )

    label(36, 39, tag, 15, mint)
    label(36, 82, title, 29, "white")
    label(36, 373, desc, 16)
    return parts, label, box


def finish(parts):
    return "\n".join(parts + ["</g></svg>", ""])


def tiles(title, rows, desc):
    parts, label, box = canvas("RESEARCH MAP    /    ILLUSTRATIVE", title, desc)
    for i, (heading, *lines) in enumerate(rows):
        x = 36 + i * 330
        box(x, 113, 306, 212, "#203653")
        label(x + 16, 151, heading, 20, [blue, mint, amber][i])
        for j, line in enumerate(lines):
            label(x + 16, 191 + 34 * j, line, 16)
        if i < 2:
            label(x + 308, 230, "→", 21, mint)
    return finish(parts)


def figures():
    parts, label, box = canvas(
        "METER CHECK    /    SYNTHETIC",
        "A zero mean gap can conceal two failures",
        "Counter minus integral, in joules. The integral is 100 J in both windows. The illustrative limit is 5%.",
    )
    for i, c in enumerate((80, 120)):
        gap = c - 100
        ratio = abs(gap) / c
        y = 159 + i * 94
        label(36, y, f"Window {i+1}  /  {c} J")
        box(492 + min(0, gap * 10), y - 25, abs(gap) * 10, 36, [amber, blue][i])
        label(731, y, f"{gap:+d} J    {ratio:.1%}    WITHHOLD", 17, "white")
    box(491, 109, 2, 185, muted)
    label(475, 319, "0 J")
    yield "observer-effects", finish(parts)
    parts, label, box = canvas(
        "SERVICE CHOICE    /    SYNTHETIC",
        "Does a longer generation earn its extra cost?",
        "Equal offered tasks and deadlines. One additional qualified answer costs $0.04 in this illustration.",
    )
    for i, (name, tokens, q, cents) in enumerate(
        [("Short", 400, 7, 6), ("Long", 900, 8, 10)]
    ):
        y = 171 + i * 90
        label(36, y, name, 21, "white")
        box(156, y - 25, tokens * 0.48, 36, [mint, blue][i])
        label(620, y, f"{tokens} tokens    {q}/10 qualified    ${cents/100:.2f}", 18)
    label(156, 119, "Completion tokens across ten offers")
    label(
        156, 317, "The marginal cost is undefined when the qualification gain is zero."
    )
    yield "effort-example", finish(parts)
    yield "io-boundaries", tiles(
        "Which boundary did the bytes cross?",
        [
            (
                "01   Storage and host",
                "File bytes and page faults",
                "Host reads and writes",
                "Network traffic",
                "Time to load",
            ),
            (
                "02   Host and device",
                "PCIe rate and link state",
                "Copy direction and bytes",
                "DMA start and finish",
                "Overlap with computation",
            ),
            (
                "03   Accelerator",
                "Device memory traffic",
                "Cache and SRAM counters",
                "Kernel execution",
                "Synchronization gaps",
            ),
        ],
        "An allocation is a capacity observation. It does not measure traffic. Count each transfer at one boundary.",
    )
    yield "dense-and-routed", tiles(
        "How should two serving paths be compared?",
        [
            (
                "01   Match inputs",
                "Same task and oracle",
                "Pin the chat template",
                "Keep the same deadlines",
                "Alternate execution order",
            ),
            (
                "02   Compare paths",
                "Dense: shared layers",
                "Sparse: expert selection",
                "Record expert imbalance",
                "Check device residency",
            ),
            (
                "03   Score service",
                "Count late answers",
                "Compare gross joules",
                "Include recovery",
                "Test repeatability",
            ),
        ],
        "Different model sizes and quantization can confound routing effects. Active parameters alone cannot rank energy.",
    )
    yield "hardware-evidence", tiles(
        "Hardware coverage follows the available evidence",
        [
            (
                "01   CPU replay",
                "Available today",
                "Synthetic request traces",
                "Adversarial meter cases",
                "Deterministic grading",
            ),
            (
                "02   Board studies",
                "Summary evidence",
                "NVIDIA and AMD studies",
                "Consent before raw release",
                "Require independent replay",
            ),
            (
                "03   Future validation",
                "Proposed research",
                "External board reference",
                "Matched backend tests",
                "Multi-device accounting",
            ),
        ],
        "Summary findings cannot certify a new deployment. Recheck each runtime, device and measurement boundary.",
    )


if __name__ == "__main__":
    for name, data in figures():
        ET.fromstring(data)
        path = DOC / (name + ".svg")
        if sys.argv[1:] == ["--check"]:
            if path.read_text(encoding="utf8") != data:
                raise SystemExit("Stale " + path.name)
        else:
            path.write_text(data, encoding="utf8")
        print(name)
