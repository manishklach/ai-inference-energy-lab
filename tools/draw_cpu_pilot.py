"""Build the CPU pilot figure from public aggregate counts. Use --check for drift."""
import argparse
import json
from html import escape
from pathlib import Path

FIGURES = Path(__file__).resolve().parents[1] / "docs" / "figures"
INK, MUTED, LINE = "#142E45", "#40596D", "#D6E2E9"
PAPER, WHITE = "#F3F7FA", "#FFFFFF"
BLUE, TEAL, ORANGE = "#28589F", "#006C61", "#AF421F"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


class Chart:
    """Self-contained SVG. Include every outcome count in the text description."""
    def __init__(self, height, title):
        self.height = height
        self.title = title
        self.description = []
        self.parts = []
        self.box(0, 0, 840, height, PAPER, 18)
        self.box(26, 24, 16, 16, TEAL, 4)
        self.text(54, 40, "ENERGYPILOT   /   CPU LAB", 19, TEAL, 700)
        self.text(814, 40, "GRAVITON4   /   PILOT", 19, MUTED, 700, "end")
        self.text(24, 95, title, 35, INK, 700)

    def box(self, x, y, width, height, color, radius=0):
        if width > 0:
            self.parts.append(
                f'<rect x="{x:g}" y="{y:g}" width="{width:.2f}" height="{height:g}" '
                f'rx="{radius:g}" fill="{color}"/>')

    def text(self, x, y, value, size=22, color=INK, weight=400, anchor="start"):
        self.parts.append(
            f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')

    def finish(self):
        h = self.height
        return "\n".join([
            f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{h}" '
            f'viewBox="0 0 840 {h}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(self.title)}</title>',
            f'<desc id="desc">{escape(" ".join(self.description))}</desc>',
            '<g font-family="DejaVu Sans,Arial,sans-serif">',
            *self.parts, "</g>", "</svg>", "",
        ])


def validate(data):
    def count(value, max_value):
        return type(value) is int and 0 <= value <= max_value

    for cohort in (data["base"], data.get("stretch")):
        if cohort is None:
            continue
        done, correct, teams, calls = (cohort[k] for k in ("completed", "correct", "teams", "calls"))
        require(cohort["agents"] == 128 and count(done, 128), "Expected 128 logical agents")
        require(count(calls, 384) and calls >= done * 3, "Invalid call count")
        require(len(correct) == 3 and all(count(n, 128) for n in correct)
                and correct[2] <= done and sum(correct) <= calls, "Invalid turn counts")
        require(len(teams) == 16 and all(count(n, 8) for n in teams)
                and sum(teams) == correct[2], "Team totals disagree with the final count")
    require(type(data["seconds"]) in (float, int) and 0 <= data["seconds"] < float("inf"),
            "Invalid measured duration")
    require(count(data["peak"], data["base"]["calls"] + (data.get("stretch") or {}).get("calls", 0)),
            "Invalid request concurrency")


def sequence(g):
    steps = (("Propose", "Own evidence"), ("Revise", "Peer’s case"), ("Decide", "Team tally"))
    for j, (action, source) in enumerate(steps):
        x = 20 + 278*j
        g.box(x, 161, 244, 95, INK, 14)
        g.box(x+15, 178, 37, 37, "#2E4B66", 18.5)
        g.text(x+33.5, 205, j+1, 22, WHITE, 700, "middle")
        g.text(x+65, 204, action, 25, WHITE, 700)
        g.text(x+65, 234, source, 21, "#D9E6F1")
        if j < 2:
            g.parts.append(f'<path d="M{x+251} 208h19m-8 -8 8 8 -8 8" fill="none" '
                           f'stroke="{MUTED}" stroke-width="3" stroke-linecap="round" '
                           'stroke-linejoin="round"/>')
    g.description.append("Each logical agent proposes a cause, reads a partner’s evidence "
                         "and proposal, then makes a final choice after seeing the team tally.")


def panel(g, y, name, d, first_team):
    n, answers, done = d["agents"], d["correct"], d["completed"]
    final = answers[2]
    g.box(20, y, 800, 479, WHITE, 15)
    g.text(42, y+41, name, 24, INK, 700)
    g.text(798, y+41, f"{done}/{n} finished all three turns   ·   {d['calls']} calls", 21, INK, 600, "end")
    g.box(42, y+60, 756, 1, LINE)
    g.description.append(f"{name}. {done} of {n} agents finished the three turns, with "
                         f"{d['calls']} calls overall. Exact answers by turn were "
                         f"{answers[0]}, {answers[1]} and {answers[2]} out of {n}.")

    for j, (label, value) in enumerate(zip(("Exact proposals", "Exact revisions", "Exact final answers"), answers)):
        cx = 142 + 278*j
        g.text(cx, y+97, label, 20, MUTED, 600, "middle")
        g.text(cx, y+140, f"{value}/{n}", 32, BLUE, 700, "middle")
        g.box(cx-95, y+156, 190, 10, LINE, 4)
        g.box(cx-95, y+156, 190*value/n, 10, BLUE, 4)

    g.text(42, y+220, "Final", 22, INK, 700)
    left = 121
    outcomes = ((final, TEAL, "exact"), (done-final, ORANGE, "wrong"), (n-done, MUTED, "unfinished"))
    for j, (value, color, label) in enumerate(outcomes):
        g.box(left, y+192, 678*value/n, 9, color)
        left += 678*value/n
        x = (121, 318, 540)[j]
        g.box(x, y+216, 16, 16, color, 3)
        g.text(x+25, y+232, f"{value} {label}", 22, color, 700)
    g.description.append(f"Final outcomes. {final} exact, {done-final} wrong, {n-done} unfinished.")

    g.box(42, y+258, 756, 1, LINE)
    g.text(42, y+296, "Final answers by team", 23, INK, 700)
    g.text(798, y+296, "Exact out of eight", 20, MUTED, 600, "end")
    for j, value in enumerate(d["teams"]):
        x = 67 + 47*j
        g.text(x, y+334, value, 22, TEAL, 700, "middle")
        for slot in range(8):
            g.box(x-16, y+418-slot*10, 32, 8, TEAL if slot < value else "#E2EBEF", 2)
        g.text(x, y+456, f"{j+first_team:02}", 18, MUTED, 400, "middle")
    g.description.append(f"Exact final answers out of eight for teams {first_team} to {first_team+15}, in order. "
                         + ", ".join(map(str, d["teams"])) + ".")

    return y + 492


def figure(data):
    validate(data)
    cohorts = [("Base", data["base"])]
    if data.get("stretch") is not None:
        cohorts.append(("Stretch", data["stretch"]))
    start = 272
    foot = start + 492*len(cohorts)
    g = Chart(foot + 136, "Can agents diagnose a service failure?")
    scope = ("16 teams of eight logical agents in each group." if len(cohorts) == 2
             else "16 teams of eight logical agents.")
    g.text(26, 134, "Synthetic incidents. " + scope, 22, MUTED)
    g.description.append("Synthetic incidents. " + scope)
    sequence(g)
    y = start
    for j, (label, d) in enumerate(cohorts):
        y = panel(g, y, label, d, 16*j+1)
    agents = sum(d["agents"] for _, d in cohorts)
    stats = (("Logical agents", str(agents)), ("Peak active requests", str(data["peak"])),
             ("Measured time", f"{data['seconds']:,.1f} s"))
    for i, (label, value) in enumerate(stats):
        cx = 142 + 278*i
        g.text(cx, foot+33, value, 27, INK, 700, "middle")
        g.text(cx, foot+62, label, 20, MUTED, 600, "middle")
        g.description.append(f"{label} {value}.")
        if i < 2:
            g.box(cx+138, foot+9, 1, 58, LINE)
    line = "Exact answers identify both the failed component and the cause."
    g.text(420, foot+106, line, 20, MUTED, 400, "middle")
    g.description.append(line)
    return g.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.loads((FIGURES / "cpu-pilot.json").read_text(encoding="utf-8"))
    target = FIGURES / "cpu-pilot.svg"
    content = figure(data).encode("utf-8")
    if args.check:
        require(target.read_bytes() == content, "Stale cpu-pilot.svg")
    else:
        target.write_bytes(content)


if __name__ == "__main__":
    main()
