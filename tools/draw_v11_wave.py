"""Rebuild one V11 fan-out and handoff from public relative timestamps."""
from pathlib import Path
from xml.sax.saxutils import escape

ROWS = [('Worker 1', 0, 9700, 11900, 11900), ('Worker 2', 0, 9700, 12100, 12200), ('Worker 3', 0, 9500, 11700, 11800), ('Worker 4', 0, 9500, 12000, 12000), ('Worker 5', 0, 9800, 11800, 11800), ('Worker 6', 0, 9500, 11600, 11700), ('Worker 7', 0, 9400, 12100, 12200), ('Worker 8', 0, 9700, 11600, 11600), ('Lead', 12200, 17500, 18300, 18300)]


def draw(rows):
    """Eight worker rows then one lead, with four relative client times in ms."""
    if len(rows) != 9 or len({r[0] for r in rows}) != 9:
        raise ValueError("Expected eight distinct workers and one lead")
    for _, begin, first, last, end in rows:
        if any(type(v) is not int for v in (begin, first, last, end)):
            raise ValueError("Use integer milliseconds")
        if not 0 <= begin <= first <= last <= end or begin == end:
            raise ValueError("Check timestamp order and request duration")
    workers = rows[:-1]
    if min(r[1] for r in workers) != 0 or max(r[-1] for r in workers) > rows[-1][1]:
        raise ValueError("Start the clock at the first request and verify the handoff")
    # Count half-open client intervals. A single timestamp has no measurable span.
    peak = max(sum(r[2] <= t < r[3] for r in workers) for t in (r[2] for r in workers))
    duration = rows[-1][-1]
    tick = 1
    while duration > tick * 9:
        tick *= 10
    if duration <= tick * 9 // 5:
        tick //= 5
    elif duration <= tick * 9 // 2:
        tick //= 2
    tick = max(tick, 1)
    left, right = 159, 828
    ink, blue, teal, wait = "#162d46", "#315c89", "#087268", "#a7c6e4"

    def x(ms):
        return round(left + ms * (right-left) / duration, 3)

    desc = " ".join(
        f"{name} started at {b} ms, received first and last content at {f} and {l} ms,"
        f" and finished at {e} ms." for name, b, f, l, e in rows
    )
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="691" viewBox="0 0 1000 691" role="img" aria-labelledby="t d">',
        '<title id="t">Eight parallel requests followed by the lead decision</title>',
        f'<desc id="d">{escape(desc)} Peak overlap of worker content intervals was {peak} of 8.</desc>',
        '<g font-family="DejaVu Sans,Arial,sans-serif">',
    ]

    def label(px, py, msg, size=18, color=ink, weight=400, anchor="start"):
        out.append(
            f'<text x="{px}" y="{py}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(msg))}</text>'
        )

    def rect(px, py, w, h, color, radius=0):
        out.append(f'<rect x="{px}" y="{py}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>')

    rect(0, 0, 1000, 691, "#f4f7fb", 22)
    label(36, 43, "ENERGYPILOT   /   V11     •     GRAVITON4     /     ONE INCIDENT UPDATE", 17, blue, 700)
    label(36, 99, "Eight workers, then the lead", 40, weight=700)
    label(36, 137, "The lead receives all eight reports before deciding.", 21)
    rect(717, 54, 247, 94, "#e0ebf6", 14)
    label(840, 87, "Peak stream overlap", 17, blue, 700, "middle")
    label(840, 126, f"{peak} of 8", 31, ink, 700, "middle")
    for pos, name, color in [(36, "Waiting for first content", wait),
                             (345, "First to last content", teal),
                             (627, "Finishing the request", blue)]:
        rect(pos, 173, 17, 17, color, 3)
        label(pos+26, 188, name, 18, ink, 700)

    rect(23, 545, 954, 46, "#e4edf7", 8)
    label(36, 233, "Role", 17, blue, 700)
    label(963, 233, "Duration", 17, blue, 700, "end")
    for t in range(0, duration+1, tick):
        label(x(t), 233, f"{t/1000:g}s", 16, blue, 700, "middle")
        rect(x(t), 244, 1, 341, "#cfdeec")

    for i, (name, begin, first, last, end) in enumerate(rows):
        y = 264 + i*37 + (8 if i == 8 else 0)
        weight = 700 if i == 8 else 400
        label(36, y+6, name, 18, ink, weight)
        for a, b, color in [(begin, first, wait), (first, last, teal), (last, end, blue)]:
            if b > a:
                rect(x(a), y-10, round(x(b)-x(a), 3), 20, color)
        label(963, y+6, f"{(end-begin)/1000:.3f} s", 18, ink, weight, "end")

    label(36, 631, "Time starts at the first request. Overlap uses first-to-last content intervals.", 19, ink, 700)
    label(36, 663, "Client timings include queueing and delivery. They cannot establish simultaneous CPU execution.", 18)
    return "\n".join(out + ["</g></svg>", ""])


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "docs/figures/v11-wave.svg"
    target.write_text(draw(ROWS), encoding="utf-8")
