"""Plot A02 memory samples and the final three minutes of reply counts."""
import argparse
import json
from html import escape
from math import isfinite
from pathlib import Path

FIGURES = Path(__file__).resolve().parents[1] / "docs" / "figures"
INK, MUTED, LINE = "#142E45", "#40596D", "#D6E2E9"
PAPER, WHITE = "#F3F7FA", "#FFFFFF"
BLUE, TEAL, RUST = "#28589F", "#006C61", "#A23C19"
LEFT, WIDTH = 86, 728


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate(data):
    e = data["memory_event"]
    require(data["partial"] is False and data["pending"] == 0 and data["seconds"] == 1200,
            "Expected a closed 20-minute run")
    start, end = e["missed_from"], e["missed_until"]
    last, next_reply = e["no_reply_from"], e["no_reply_until"]
    isolated, reading = e["isolated"]
    require(1020 <= e["first_zero"] <= last < start < isolated < e["oom_second"]
            < end < next_reply < 1200 and reading == 0, "Inconsistent event timing")
    times = []
    for t, available in e["available"]:
        require(0 <= t <= 1200 and (not times or times[-1] < t)
                and not start < t < end and 0 <= available <= 30,
                "Invalid or misplaced memory sample")
        times.append(t)
    require(start in times and end in times and dict(e["available"])[start] == 0
            and all(any(abs(t - target) < 1 for t in times)
                    for target in range(0, 1201, 30) if not start < target < end),
            "Missing half-minute or gap boundary")
    counts = e["valid_last_180"]
    require(len(counts) == 180 and all(type(n) is int and n >= 0 for n in counts),
            "Expected one valid completion count per second")
    a, b = int(last) - 1020, int(next_reply) - 1020
    require(counts[a] and counts[b] and not any(counts[a+1:b]),
            "Reply interval disagrees with one-second counts")
    require(len(data["minutes"]) == 20 and all(
        m["minute"] == 18+i and m["completed"] == sum(counts[60*i:60*i+60])
        for i, m in enumerate(data["minutes"][-3:])), "Minute totals disagree")
    require(e["recovery_minute_count"] == sum(counts[-60:])
            and e["valid_after"] == sum(counts[b:])
            and e["valid_before"] + e["valid_after"] == data["total"]
            and isfinite(e["peak_after_gib"]) and e["peak_after_gib"]
            >= max(v for t, v in e["available"] if t >= end), "Inconsistent recovery totals")


def elapsed(seconds, digits=0):
    minutes, secs = divmod(round(seconds, digits), 60)
    width = digits + 3 if digits else 2
    return f"{int(minutes)}:{secs:0{width}.{digits}f}"


def full(t):
    return LEFT + WIDTH*t/1200


def zoom(t):
    return LEFT + WIDTH*(t-1020)/180


def render(data):
    validate(data)
    e = data["memory_event"]
    samples, counts = e["available"], e["valid_last_180"]
    start, end = e["missed_from"], e["missed_until"]
    last, next_reply = e["no_reply_from"], e["no_reply_until"]
    isolated, reading = e["isolated"]
    title = "Memory pressure and a pause in replies"
    description = [
        f"Available memory first read zero at {elapsed(e['first_zero'], 2)}.",
        f"Two sampling gaps from {elapsed(start, 2)} to {elapsed(end, 2)} flank one "
        f"{reading:g} GiB reading at {elapsed(isolated, 2)}.",
        f"No valid reply between {elapsed(last, 2)} and {elapsed(next_reply, 2)}.",
        f"The kernel logged an out-of-memory event at {elapsed(e['oom_second'], 2)}.",
        "These observations cannot establish a memory leak.",
        "Elapsed time and available GiB. " + ", ".join(
            f"{elapsed(t, 2)} {v:.3f}" for t, v in samples) + ".",
        "Valid replies in each successive second starting at 17:00. " + ", ".join(map(str, counts)) + ".",
    ]
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="880" height="1110" '
        'viewBox="0 0 880 1110" role="img" aria-labelledby="title desc">',
        f'<title id="title">{title}</title>',
        f'<desc id="desc">{escape(" ".join(description))}</desc>',
        '<g font-family="DejaVu Sans,Arial,sans-serif">',
    ]

    def box(x, y, w, h, color, radius=0):
        parts.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" '
                     f'rx="{radius}" fill="{color}"/>')

    def dot(x, y, color, radius=4):
        parts.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{radius}" fill="{color}"/>')

    def text(x, y, value, size=20, color=MUTED, weight=400, anchor="start"):
        parts.append(f'<text x="{x:.3f}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                     f'font-weight="{weight}" fill="{color}">{escape(str(value))}</text>')

    box(0, 0, 880, 1110, PAPER, 18)
    box(26, 24, 16, 16, TEAL, 4)
    text(54, 40, "ENERGYPILOT   /   GRAVITON4", 19, TEAL, 700)
    text(854, 40, "A02   /   MEMORY", 19, MUTED, 700, "end")
    text(24, 95, title, 35, INK, 700)
    text(26, 134, "Elapsed time after warm-up on a single host with four clients.", 22)

    box(20, 161, 840, 336, WHITE, 15)
    text(44, 202, "Available memory in GiB", 24, INK, 700)
    text(834, 202, "Samples near 30-second marks", 20, MUTED, 400, "end")
    box(full(start), 231, full(end) - full(start), 198, "#E2E9F3")
    for tick in range(0, 31, 10):
        y = 429 - tick*6.6
        box(LEFT, y, WIDTH, 1, LINE)
        text(70, y+7, tick, 18, MUTED, 400, "end")
    for t in range(0, 1201, 300):
        text(full(t), 467, elapsed(t), 19, MUTED, 500, "middle")
    # No line or interpolation spans either interruption in the sampling stream.
    for run in ([p for p in samples if p[0] <= start], [p for p in samples if p[0] >= end]):
        points = [(full(t), 429 - v*6.6) for t, v in run]
        coords = " ".join(f"{x:.3f},{y:.3f}" for x, y in points)
        parts.append(f'<polyline points="{coords}" fill="none" stroke="{TEAL}" stroke-width="3"/>')
        for x, y in points:
            dot(x, y, TEAL, 3.5)
    dot(full(isolated), 429 - reading*6.6, BLUE, 5)
    text(117, 252, f"{samples[0][1]:.2f}", 20, TEAL, 700)
    text(816, 350, f"{samples[-1][1]:.2f}", 20, TEAL, 700, "end")
    box(full(samples[-1][0])-1, 356, 2, max(0, 429 - samples[-1][1]*6.6 - 356), TEAL)
    text(726, 278, "Sparse sampling", 19, BLUE, 700, "end")
    box(734, 272, full(start)-734, 2, BLUE)

    box(20, 517, 840, 444, WHITE, 15)
    text(44, 559, "Final three minutes", 24, INK, 700)
    text(834, 559, "Elapsed minutes and seconds", 20, MUTED, 400, "end")
    text(44, 606, "Memory sampling gaps", 21, INK, 700)
    text(834, 606, f"One reading at {elapsed(isolated, 1)} · {reading:g} GiB", 20, BLUE, 700, "end")
    x1, x2 = zoom(start), zoom(end)
    box(LEFT, 627, WIDTH, 12, TEAL, 6)
    box(x1, 623, x2-x1, 20, "#E2E9F3")
    dot(zoom(isolated), 633, BLUE, 7)
    text((x1+zoom(isolated))/2, 664, f"{isolated-start:.1f} s", 18, BLUE, 600, "middle")
    text((x2+zoom(isolated))/2, 664, f"{end-isolated:.1f} s", 18, BLUE, 600, "middle")
    text(44, 702, "Valid replies per second", 21, INK, 700)
    text(834, 702, f"{elapsed(last, 2)} to {elapsed(next_reply, 2)}", 20, RUST, 700, "end")
    x1, x2 = zoom(last), zoom(next_reply)
    box(x1, 717, x2-x1, 134, "#FFF0E6")
    peak = max(counts)
    for tick in range(peak+1):
        y = 851 - 134*tick/peak
        box(LEFT, y, WIDTH, 1, LINE)
        text(70, y+6, tick, 18, MUTED, 400, "end")
    for i, count in enumerate(counts):
        if count:
            h = 134*count/peak
            box(zoom(1020+i)+0.35, 851-h, WIDTH/180-0.7, h, BLUE)
    box(x1+4, 749, x2-x1-8, 72, "#FFF0E6")
    text((x1+x2)/2, 780, f"{next_reply-last:.2f} s", 28, RUST, 700, "middle")
    text((x1+x2)/2, 809, "between valid replies", 20, RUST, 500, "middle")
    for t in range(1020, 1201, 30):
        text(zoom(t), 884, elapsed(t), 19, MUTED, 500, "middle")
    for i in range(3):
        n = sum(counts[i*60:(i+1)*60])
        x = zoom(1020+i*60)
        box(x+3, 900, WIDTH/3 - 6, 41, PAPER, 7)
        text(x+WIDTH/6, 928, f"{n} replies", 21, INK, 700, "middle")
    text(26, 1000, f"Available memory first read zero at {elapsed(e['first_zero'], 2)}. "
                   "The sampler then had two gaps.")
    text(26, 1034, f"The kernel logged an out-of-memory event at {elapsed(e['oom_second'], 2)}.", 21, INK, 700)
    text(26, 1068, "These observations cannot establish a memory leak.")
    return "\n".join([*parts, "</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.loads((FIGURES / "sustained.json").read_text(encoding="utf-8"))
    target = FIGURES / "sustained-memory.svg"
    content = render(data).encode("utf-8")
    if args.check:
        require(target.read_bytes() == content, f"Stale {target.name}")
    else:
        target.write_bytes(content)


if __name__ == "__main__":
    main()
