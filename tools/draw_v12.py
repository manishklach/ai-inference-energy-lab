"""Regenerate three V12 figures from reviewed aggregate counts, with no dependencies."""
from math import isfinite
from pathlib import Path
from xml.sax.saxutils import escape

ROWS = [
    ('1 worker', 227.7152, 16.85685, 0, 2, 1),
    ('2 workers', 157.93107, 16.85225, 0, 2, 2),
    ('4 workers', 99.821, 16.85168, 0, 2, 4),
    ('8 workers', 65.80477, 16.84216, 0, 2, 8),
    ('Adaptive', 269.61302, 16.83622, 0, 2, 8),
]

INK = "#162d46"
BLUE = "#315c89"
TEAL = "#087268"
RED = "#a84324"
SLATE = "#476078"
BORDER = "#c5d6e6"
PAPER = "#f4f7fb"
WHITE = "#ffffff"


class Figure:
    def __init__(self, title, description, height):
        self.out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="{height}" '
            f'viewBox="0 0 1060 {height}" role="img" aria-labelledby="t d">',
            f'<title id="t">{escape(title)}</title>',
            f'<desc id="d">{escape(description)}</desc>',
            '<g font-family="DejaVu Sans,Arial,sans-serif">',
        ]
        self.box(0, 0, 1060, height, PAPER, 22)
        self.text(36, 43, "ENERGYPILOT   /   V12     •     GRAVITON4     /     PARALLEL INFERENCE", 17, BLUE, 700)
        self.text(36, 99, title, 41, INK, 700)

    def text(self, x, y, value, size=19, color=INK, weight=400, anchor="start"):
        self.out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'
        )

    def box(self, x, y, width, height, fill, radius=0, stroke="none"):
        self.out.append(
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        )

    def path(self, points, color=BLUE, width=2.5):
        self.out.append(
            f'<path d="{points}" stroke="{color}" stroke-width="{width}" '
            'stroke-linejoin="round" stroke-linecap="round" fill="none"/>'
        )

    def down(self, x, y, color=BLUE):
        self.out.append(f'<path d="M{x-6} {y-10} h12 l-6 10 Z" fill="{color}"/>')

    def svg(self):
        return "\n".join(self.out + ["</g></svg>", ""])


def draw(rows):
    """Per cap, supply total seconds, minimum available GiB, failures, correct, peak."""
    if len(rows) != 5 or len({row[0] for row in rows}) != 5:
        raise ValueError("Supply the four fixed caps followed by the adaptive policy")
    for (_, seconds, available, failed, correct, peak), cap in zip(rows, (1, 2, 4, 8, 8)):
        if not isfinite(seconds) or seconds <= 0 or not 0 <= available <= 32:
            raise ValueError("Expected positive seconds and available memory in GiB")
        if any(type(n) is not int or n < 0 for n in (failed, correct, peak)):
            raise ValueError("Expected nonnegative integer counts")
        if correct > 8 or peak > cap:
            raise ValueError("Check the matched update count and peak concurrency")
    limit = max(row[1] for row in rows)
    description = " ".join(
        f"{name} took {seconds:.1f} seconds with at least {available:.2f} GiB available in samples, "
        f"{peak} peak streams, {failed} failed calls and {correct} correct decisions out of 8."
        for name, seconds, available, failed, correct, peak in rows
    )
    description += " Only the adaptive test uses a simulated co-tenant reservation."
    g = Figure("How many workers should run at once?", description, 682)
    g.text(36, 140, "Each of eight matched updates has eight specialist tasks followed by a lead decision.", 19)
    for x, header, sub, color, anchor in (
        (36, "Worker cap", "Requested", INK, "start"),
        (185, "Elapsed time", "Total seconds", BLUE, "start"),
        (450, "Memory available", "Minimum GiB of 32", TEAL, "start"),
        (747, "Peak", "Streams", INK, "middle"),
        (867, "Failed", "Calls", INK, "middle"),
        (982, "Correct", "Out of 8", INK, "middle"),
    ):
        g.text(x, 203, header, 20, color, 700, anchor)
        g.text(x, 228, sub, 17, SLATE, 400, anchor)
    g.path("M36 244 H1024", BORDER, 1.5)
    for i, (name, seconds, available, failed, correct, peak) in enumerate(rows):
        y = 276 + i * 56 + (55 if i == 4 else 0)
        if i == 4:
            g.box(22, y-74, 1016, 102, "#e4edf7", 11)
            g.text(36, y-41, "Separate test", 18, BLUE, 700)
            g.text(185, y-41, "Only this policy has a simulated co-tenant reservation.", 18, BLUE)
        g.text(36, y+7, name, 20, INK, 700)
        for x, width, amount, scale, color, digits in (
            (185, 153, seconds, limit, BLUE, 1),
            (450, 148, available, 32, TEAL, 2),
        ):
            g.box(x, y-10, width, 20, "#d3dfeb", 4)
            if amount:
                g.box(x, y-10, round(width*amount/scale, 3), 20, color, 4)
            g.text(x+width+79, y+7, f"{amount:.{digits}f}", 20, color, 700, "end")
        g.text(747, y+7, peak, 21, INK, 700, "middle")
        g.text(867, y+7, failed, 21, RED if failed else INK, 700, "middle")
        g.text(982, y+7, f"{correct} / 8", 21, INK, 700, "middle")
    g.text(36, 620, "Peak streams count overlapping content intervals observed by the client.", 19, INK, 700)
    g.text(36, 652, "Time bars scale to the longest run. Memory bars show observed headroom on the 32 GiB host.", 18, SLATE)
    return g.svg()


def scheduler():
    """Draw the adaptive specialist path and the pressure conditions shared by all caps."""
    description = (
        "Use the lower of measured MemAvailable and the simulated co-tenant ceiling. "
        "Reserve 4 GiB for the host and allow 1 GiB per active worker. "
        "Below 1% full memory stall time, allow the largest group that fits from 1, 2, 4 or 8. "
        "At 1% or more, cap the group at one. At 10% or more, or if no worker fits, defer. "
        "Recheck after one second and abort after three consecutive deferrals. "
        "Only release pending tasks. Run the lead once all eight workers finish."
    )
    g = Figure("How memory limits the next group", description, 798)
    g.text(36, 139, "The adaptive policy checks memory before each group of specialist requests.", 21)
    for x, heading, note in (
        (36, "Measured on the host", "Read Linux MemAvailable."),
        (552, "Simulated co-tenant", "Apply a ceiling without allocating RAM."),
    ):
        g.box(x, 172, 472, 88, WHITE, 13, BORDER)
        g.text(x+236, 208, heading, 21, INK, 700, "middle")
        g.text(x+236, 238, note, 18, SLATE, 400, "middle")
    g.path("M272 261 V284 H788 V261")
    g.path("M530 284 V304")
    g.down(530, 310)
    g.box(36, 312, 988, 128, "#e1ebf6", 14)
    g.text(530, 351, "Start with the lower value and reserve 4 GiB for the host.", 24, BLUE, 700, "middle")
    g.text(530, 388, "Allow 1 GiB of additional memory per active worker. Models are already loaded.", 20, INK, 400, "middle")
    g.text(530, 419, "Check the percentage of time all active tasks stalled on memory.", 19, INK, 400, "middle")

    for x, color, test, action, note1, note2 in (
        (36, TEAL, "Below 1%", "Release a group", "Choose the largest group", "that fits (1, 2, 4 or 8)."),
        (373, BLUE, "1% to below 10%", "Limit to one", "Release a single worker", "if there is room."),
        (710, RED, "10% or more, or no room", "Defer the group", "Retry after 1 second. Stop", "after 3 consecutive pauses."),
    ):
        mid = x+157
        g.path(f"M{mid} 441 V472", color)
        g.down(mid, 478, color)
        g.box(x, 480, 314, 177, WHITE, 15, BORDER)
        g.text(mid, 518, test, 20, color, 700, "middle")
        g.text(mid, 560, action, 24, INK, 700, "middle")
        g.text(mid, 600, note1, 18, SLATE, 400, "middle")
        g.text(mid, 627, note2, 18, SLATE, 400, "middle")
    g.text(530, 706, "Only release as many requests as remain in the queue.", 21, BLUE, 700, "middle")
    g.text(530, 749, "After all eight specialists finish, the lead runs under the host memory checks", 19, INK, 400, "middle")
    g.text(530, 776, "without the simulated ceiling.", 19, INK, 400, "middle")
    return g.svg()



# Case, four total decision times in cap order, expected action, four replies.
# First pass in the fixed group is balanced. Only rows 1–4 start with a fixed cap.
CASES = [
    ('Checkout', (94.28516, 14.67455, 6.3397, 4.15329), 'C', 'AAAA'),
    ('Claims', (18.22523, 77.46594, 12.05817, 4.11898), 'H', 'AAAA'),
    ('Receipts', (16.23131, 8.94072, 42.78764, 8.70722), 'B', 'AAAA'),
    ('Captions', (23.73031, 10.06861, 6.17516, 28.22833), 'A', 'AAAA'),
    ('Translation', (24.30031, 10.36788, 6.28646, 4.04316), 'B', 'AAAA'),
    ('Search', (18.46324, 16.95411, 7.28301, 4.72869), 'C', 'AAAA'),
    ('Redaction', (17.41969, 9.74708, 11.5893, 3.85814), 'H', 'AAAA'),
    ('Dispatch', (15.05995, 9.71217, 7.30157, 7.96695), 'A', 'AAAA'),
]


def positions(cases, rows):
    """Display all paired times on one seconds scale, including original order."""
    if len(cases) != 8:
        raise ValueError("Eight matched observations required")
    for i, (_, elapsed, _, _, correct, _) in enumerate(rows[:4]):
        if abs(sum(t[i] for _, t, _, _ in cases) - elapsed) > .01:
            raise ValueError("Time totals disagree")
        if sum(target == answers[i] for _, _, target, answers in cases) != correct:
            raise ValueError("Answers disagree")
    g = Figure("Which cap saw each prompt first?",
               "Each row is a separate incident. Amber identifies the first pass. "
               "In the lower block, each cap followed an adaptive pass on the same prompts. "
               "Answers at right follow cap order. H means hold.", 882)
    g.text(36, 141, "Seconds from the first specialist batch through the lead decision. Lower is faster.", 20)
    cols = [310, 440, 570, 700]
    for x, label in zip([36]+cols+[834,954],["Incident","1 worker","2 workers","4 workers","8 workers","Target","Replies"]):
        g.text(x, 196, label, 19, INK, 700, "middle" if x != 36 else "start")
    g.path("M36 214 H1024", BORDER, 1.5)
    limit = max(max(t) for _, t, _, _ in cases)
    for i, (name, times, target, replies) in enumerate(cases):
        first = i if i < 4 else None
        y = 294 + i*53 + 63*(i>=4)
        if i in [0,4]:
            g.box(23, y-67, 1014, 36, "#e4edf7", 8)
            g.text(36, y-43, "A fixed cap ran first. Amber shows the first pass." if not i else
                   "The adaptive test ran first. All four caps received repeated specialist prompts.", 18, BLUE, 700)
        g.text(36, y+5, name, 19, INK, 700)
        for j,(x,t) in enumerate(zip(cols, times)):
            if not isfinite(t) or t <= 0:
                raise ValueError("Invalid duration")
            color = "#974307" if j==first else BLUE
            if j==first:
                g.box(x-57, y-24, 114, 46, "#ffedd0", 7)
            g.text(x, y+2, f"{t:.2f}", 20, color, 700, "middle")
            g.box(x-50,y+10,100,5,"#ccdae4",2)
            g.box(x-50,y+10,round(100*t/limit,3),5,color,2)
        g.text(834, y+5, target, 21, INK, 700, "middle")
        for j,c in enumerate(replies):
            g.text(921+j*22, y+5, c, 19, TEAL if c==target else RED, 700, "middle")
    g.path("M36 766 H1024", BORDER, 1.5)
    g.text(36, 801, "Each set of four replies follows the worker caps from left to right. H means hold.", 19, INK)
    g.text(36, 837, "Bars share a zero baseline and one time scale. First use and repeated use can differ sharply.", 18, SLATE)
    return g.svg()


if __name__ == "__main__":
    dest = Path(__file__).resolve().parents[1] / "docs/figures"
    (dest / "graviton-v12.svg").write_text(draw(ROWS), encoding="utf-8")
    (dest / "v12-scheduler.svg").write_text(scheduler(), encoding="utf-8")
    (dest / "v12-order.svg").write_text(positions(CASES, ROWS), encoding="utf-8")
