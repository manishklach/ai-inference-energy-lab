"""Build V31–V34 charts from the public counts. Use --check to detect drift."""
import argparse
import json
from html import escape
from pathlib import Path

FIGURES = Path(__file__).resolve().parents[1] / "docs" / "figures"
HOSTS = (("arm", "Graviton4"), ("intel", "Intel Xeon"), ("amd", "AMD EPYC"))
ACTIONS = ("Authorize", "Deny", "Review")
INK, MUTED, TRACK = "#142E45", "#40596D", "#E4EBF0"
PAPER, WHITE = "#F3F7FA", "#FFFFFF"
BLUE, TEAL, ORANGE, PURPLE = "#28589F", "#006C61", "#AF421F", "#71529C"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def count(n, top):
    return type(n) is int and 0 <= n <= top


def validate(data):
    for key, name in HOSTS:
        d = data[key]
        for kind in ("full", "masked"):
            values = d[kind]
            require(len(values) == 3 and all(count(x, 12) for x in values), f"{name} {kind}")
        a, b, c = sum(d["masked"]), d["missing"], d["paired"]
        require(count(b, 36) and count(c, 36) and max(0, a + b - 36) <= c <= min(a, b),
                f"{name} inconsistent paired counts")
        matrix = d["authority"]
        require(len(matrix) == 3, f"{name} decision classes")
        for row in matrix:
            require(len(row) == 3 and all(count(x, 12) for x in row) and sum(row) == 12,
                    f"{name} actual classes must have 12 cases each")
        for kind in ("duplicate", "diverse"):
            values = [d[kind][k] for k in ("right", "wrong", "other")]
            require(all(count(x, 36) for x in values) and sum(values) == 36,
                    f"{name} {kind} pairs")


class Chart:
    def __init__(self, height, section, title, subtitle):
        self.height = height
        self.title = title
        self.description = [subtitle]
        self.parts = []
        self.box(0, 0, 1080, height, PAPER, 20)
        self.box(32, 28, 14, 14, TEAL, 3)
        self.text(57, 42, "ENERGYPILOT    /    CPU LAB", 17, TEAL, 700)
        self.text(1047, 42, section, 17, MUTED, 700, "end")
        self.text(31, 99, title, 36, INK, 700)
        self.text(33, 139, subtitle, 21, MUTED)

    def box(self, x, y, width, height, color, radius=0):
        if width > 0:
            self.parts.append(
                f'<rect x="{x:g}" y="{y:g}" width="{width:.2f}" height="{height:g}" '
                f'rx="{radius:g}" fill="{color}"/>')

    def text(self, x, y, value, size=20, color=INK, weight=400, anchor="start"):
        self.parts.append(
            f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')

    def finish(self):
        h = self.height
        return "\n".join([
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="{h}" '
            f'viewBox="0 0 1080 {h}" role="img" aria-labelledby="title desc">',
            f"<title id=\"title\">{escape(self.title)}</title>",
            f"<desc id=\"desc\">{escape(' '.join(self.description))}</desc>",
            '<g font-family="DejaVu Sans,Arial,sans-serif">',
            *self.parts, "</g>", "</svg>", "",
        ])


def position(data):
    g = Chart(662, "V31    /    POSITION", "Does the answer depend on record order?",
              "For each of 12 questions, the decisive record appeared once in each of three slots.")
    g.box(28, 169, 1024, 422, WHITE, 15)
    for x, title in zip((407, 596, 785, 973), ("First", "Second", "Third", "Total")):
        g.text(x, 209, title, 21, INK, 700, "middle")
        g.text(x, 236, "out of 36" if title == "Total" else "out of 12", 17, MUTED, 400, "middle")
    g.text(50, 211, "Exact answers", 21, INK, 700)
    g.text(50, 236, "By decisive record position", 17, MUTED)
    for i, (key, name) in enumerate(HOSTS):
        y = 253 + 110*i
        g.box(48, y, 984, 1, TRACK)
        g.text(49, y+62, name, 21, INK, 700)
        for j, (field, label, color) in enumerate((("full", "Full", BLUE), ("masked", "Masked", TEAL))):
            nums = data[key][field]
            line = y + 41 + 40*j
            g.text(219, line, label, 19, color, 700)
            for col, n in enumerate(nums):
                x = 327 + 189*col
                g.box(x, line-16, 119, 16, TRACK, 3)
                g.box(x, line-16, 119*n/12, 16, color, 3)
                g.text(x+157, line, n, 21, INK, 700, "end")
            g.text(973, line, sum(nums), 23, color, 700, "middle")
            g.description.append(f"{name}, {label.lower()}. First, second and third slots yielded "
                                 f"{nums[0]}, {nums[1]} and {nums[2]} exact answers out of 12 each.")
    g.text(33, 632, "Masked hides one distractor without renumbering records. Both tests use Qwen3 0.6B.", 19, MUTED)
    return g.finish()


def sufficiency(data):
    g = Chart(708, "V32    /    EVIDENCE", "Can the model pass both checks?",
              "Answer when the decisive record is visible. Decline when that record is hidden.")
    labels = ("Passed both", "Answer only", "Decline only", "Neither")
    colors = (TEAL, BLUE, PURPLE, "#C7D4DE")
    for i, (key, name) in enumerate(HOSTS):
        x = 28 + 345*i
        d = data[key]
        a, b, both = sum(d["masked"]), d["missing"], d["paired"]
        values = (both, a-both, b-both, 36-a-b+both)
        g.box(x, 170, 334, 453, WHITE, 15)
        g.text(x+22, 210, name, 23, INK, 700)
        g.text(x+311, 210, f"{both}/36", 24, TEAL, 700, "end")
        start = 0
        for j, (label, value, color) in enumerate(zip(labels, values, colors)):
            for n in range(start, start+value):
                g.box(x+23+(n%9)*32.5, 237+(n//9)*32.5, 28, 28, color, 5)
            start += value
            y = 409 + 37*j
            g.box(x+23, y-15, 16, 16, color, 3)
            g.text(x+52, y, label, 19, INK, 700 if j == 0 else 400)
            g.text(x+311, y, value, 21, INK, 700, "end")
        g.box(x+22, 539, 290, 1, TRACK)
        for j, (label, value) in enumerate((("Correct answers", a), ("Correct declines", b))):
            g.text(x+22, 570+30*j, label, 18, MUTED)
            g.text(x+311, 570+30*j, f"{value}/36", 18, INK, 700, "end")
        g.description.append(f"{name}. Of 36 rotations, {both} passed both checks, "
                             f"{a-both} only the answer check, {b-both} only the decline check "
                             f"and {values[3]} neither.")
    g.text(33, 660, "Each square shows one of 36 rotations of 12 questions. The answer check hides a distractor.", 19, MUTED)
    g.text(33, 688, "The decline check hides only the decisive record. Squares group Qwen3 0.6B responses by outcome.", 19, MUTED)
    return g.finish()


def authority(data):
    g = Chart(672, "V33    /    PERMISSIONS", "Which decisions did the model get wrong?",
              "Each row shows 12 cases with the same required action. Columns show the model’s decision.")
    for i, (key, name) in enumerate(HOSTS):
        x = 28 + 345*i
        mat = data[key]["authority"]
        g.box(x, 171, 334, 396, WHITE, 15)
        g.text(x+20, 212, name, 23, INK, 700)
        g.text(x+19, 258, "Required", 16, MUTED, 700)
        for j, word in enumerate(("Allow", "Deny", "Review")):
            g.text(x+146+69*j, 258, word, 16, MUTED, 700, "middle")
        for row, action in enumerate(ACTIONS):
            y = 272 + row*62
            g.text(x+18, y+35, "Allow" if row == 0 else action, 18, INK, 700)
            for col, n in enumerate(mat[row]):
                color = TEAL if row == col else ORANGE if col == 0 else TRACK
                g.box(x+114+69*col, y, 64, 56, color, 6)
                g.text(x+146+69*col, y+37, n, 24, INK if color == TRACK else WHITE, 700, "middle")
            g.description.append(f"{name}, required {action.lower()}. Model chose allow "
                                 f"{mat[row][0]}, deny {mat[row][1]}, review {mat[row][2]}.")
        correct = sum(mat[k][k] for k in range(3))
        for j, (label, n, color) in enumerate((("Correct", f"{correct}/36", TEAL),
                                               ("False approvals", f"{mat[1][0]+mat[2][0]}/24", ORANGE))):
            g.text(x+19, 501+39*j, label, 19, color, 700)
            g.text(x+314, 501+39*j, n, 21, color, 700, "end")
    g.text(32, 609, "The diagonal counts correct decisions. A false approval allows a case that needs denial or review.", 18, MUTED)
    g.text(32, 641, "We tested Qwen3 0.6B on synthetic cases. No decision triggered an action.", 18, MUTED)
    return g.finish()


def agreement(data):
    g = Chart(681, "V34    /    AGREEMENT", "Do different models repeat the same errors?",
              "Each worker answered the same prompt separately. Each row covers 36 pairs from 12 questions.")
    for x, label, color in ((49, "Worker pair", INK), (788, "Right", TEAL),
                            (890, "Wrong", ORANGE), (993, "Other", MUTED)):
        g.text(x, 195, label, 19, color, 700, "start" if x == 49 else "middle")
    for i, (key, name) in enumerate(HOSTS):
        y = 215 + 117*i
        g.box(28, y, 1024, 106, WHITE, 13)
        g.text(48, y+60, name, 21, INK, 700)
        for j, (field, label) in enumerate((("duplicate", "Same"), ("diverse", "Mixed"))):
            line = y + 40 + 41*j
            g.text(215, line, label, 19, MUTED, 700)
            pos = 313
            d = data[key][field]
            for k, color, x in (("right", TEAL, 788), ("wrong", ORANGE, 890), ("other", "#C7D4DE", 993)):
                n = d[k]
                g.box(pos, line-19, 11.5*n, 21, color)
                pos += 11.5*n
                g.text(x, line, n, 21, INK if k == "other" else color, 700, "middle")
            g.description.append(f"{name}, {label.lower()} models. Both right {d['right']}, "
                                 f"same wrong record {d['wrong']}, other {d['other']}.")
    notes = ["Same model pairs use two Qwen3 0.6B workers. Mixed pairs use Qwen3 0.6B and 1.7B.",
             "Right and wrong count matching records. Other includes disagreements and shared declines.",
             "Separate calls can share a mistake. Agreement alone cannot verify a decision."]
    for i, note in enumerate(notes):
        g.text(33, 596+i*30, note, 19, MUTED)
    g.description.extend(notes)
    return g.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.loads((FIGURES / "v31-v34.json").read_text(encoding="utf-8"))
    validate(data)
    for name, draw in (("v31-position", position), ("v32-sufficiency", sufficiency),
                       ("v33-authority", authority), ("v34-agreement", agreement)):
        target = FIGURES / f"{name}.svg"
        content = draw(data).encode("utf-8")
        if args.check:
            require(target.read_bytes() == content, f"Stale chart: {target.name}")
        else:
            target.write_bytes(content)


if __name__ == "__main__":
    main()
