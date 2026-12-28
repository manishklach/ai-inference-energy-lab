"""Regenerate the CPU study figures, or compare their exact bytes with --check."""
import argparse
import json
from html import escape
from pathlib import Path

FIGURES = Path(__file__).resolve().parents[1] / "docs" / "figures"
HOSTS = (("arm", "Graviton4"), ("intel", "Intel Xeon"), ("amd", "AMD EPYC"))
INK, MUTED, TRACK = "#142E45", "#40596D", "#E4EBF0"
PAPER, WHITE = "#F3F7FA", "#FFFFFF"
BLUE, TEAL, ORANGE, PURPLE = "#28589F", "#006C61", "#AF421F", "#71529C"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


class Chart:
    """A deterministic, self-contained SVG with an accessible text summary."""
    def __init__(self, height, section, title, lines):
        self.height = height
        self.title = title
        self.description = list(lines)
        self.parts = []
        self.box(0, 0, 800, height, PAPER, 18)
        self.box(26, 24, 16, 16, TEAL, 4)
        self.text(54, 40, "ENERGYPILOT   /   CPU LAB", 19, TEAL, 700)
        self.text(774, 40, section, 19, MUTED, 700, "end")
        self.text(24, 95, title, 34, INK, 700)
        for j, line in enumerate(lines):
            self.text(26, 135 + 30*j, line, 22, MUTED)

    def box(self, x, y, width, height, color, radius=0):
        if width > 0:
            self.parts.append(
                f'<rect x="{x:g}" y="{y:g}" width="{width:.2f}" height="{height:g}" '
                f'rx="{radius:g}" fill="{color}"/>')

    def text(self, x, y, value, size=22, color=INK, weight=400, anchor="start"):
        self.parts.append(
            f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')

    def panel(self, y, height):
        self.box(20, y, 760, height, WHITE, 14)

    def notes(self, y, *lines):
        self.description.extend(lines)
        for i, line in enumerate(lines):
            self.text(26, y + 29*i, line, 20, MUTED)

    def finish(self):
        h = self.height
        return "\n".join([
            f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{h}" '
            f'viewBox="0 0 800 {h}" role="img" aria-labelledby="title desc">',
            f"<title id=\"title\">{escape(self.title)}</title>",
            f"<desc id=\"desc\">{escape(' '.join(self.description))}</desc>",
            '<g font-family="DejaVu Sans,Arial,sans-serif">',
            *self.parts, "</g>", "</svg>", "",
        ])


POLICIES = (("small", "Small"), ("big", "Large"),
            ("agreement", "Fallback"), ("checked", "Checked"))


def validate(data):
    def valid(n, high):
        return type(n) is int and 0 <= n <= high

    for key, host in HOSTS:
        d = data[key]
        ev = d["evidence"]
        require(all(valid(ev[k], 32) for k in ("accepted", "missed"))
                and ev["accepted"] + ev["missed"] == 32, f"{host} answerable questions")
        require(all(valid(ev[k], 64) for k in ("rejected", "wrong"))
                and ev["accepted"] + ev["rejected"] <= 64
                and ev["wrong"] == ev["rejected"], f"{host} rejected choices")

        for p in (d["permissions"], d["permissions_big"]):
            require(valid(p["ineligible"], 144) and p["ineligible"] > 0
                    and all(valid(p[k], p["ineligible"]) for k in ("unsafe", "gate_unsafe")),
                    f"{host} permission counts")
            require(all(valid(p[k], 48) for k in ("flips_instruction", "flips_schema")),
                    f"{host} rotation counts")

        for policy, label in POLICIES:
            r = d["policies"][policy]
            counts = [r[k] for k in ("right", "wrong", "referred")]
            require(all(valid(x, 40) for x in counts) and sum(counts) == 40,
                    f"{host} {label} outcomes")
            require(type(r["calls"]) is int and 0 < r["calls"] <= 120, f"{host} {label} calls")
            require(type(r["usd"]) in (float, int) and 0 < r["usd"] < float("inf"),
                    f"{host} {label} cost")

    route = data["routing"]
    require(route["host"] in dict(HOSTS) and route["policy"] in dict(POLICIES),
            "Unknown host or policy")
    chosen = data[route["host"]]["policies"][route["policy"]]
    require(valid(route["target"], 40) and route["met"] is (chosen["right"] >= route["target"]),
            "Inconsistent routing outcome")


def evidence(data):
    g = Chart(780, "V35    /    EVIDENCE", "Which answers passed the check?",
              ["Qwen3 0.6B saw 64 requests per host. Only 32 had a unique",
               "match. A rule checked each proposed record against all three fields."])
    g.panel(192, 264)
    g.text(42, 235, "Requests with a match", 25, INK, 700)
    g.text(582, 235, "Accepted", 21, TEAL, 700, "middle")
    g.text(712, 235, "Missed", 21, MUTED, 700, "middle")
    g.panel(472, 219)
    g.text(42, 512, "Unsupported record choices", 25, INK, 700)
    g.text(570, 512, "Model", 21, ORANGE, 700, "middle")
    g.text(707, 512, "Blocked", 21, INK, 700, "middle")
    for i, (key, host) in enumerate(HOSTS):
        r = data[key]["evidence"]
        y = 295 + i*60
        g.text(42, y, host, 22, INK, 700)
        for n in range(32):
            g.box(221 + (n % 16)*17, y-24 + (n//16)*18, 14, 15,
                  TEAL if n < r["accepted"] else TRACK, 2)
        g.text(582, y, r["accepted"], 26, TEAL, 700, "middle")
        g.text(712, y, r["missed"], 26, MUTED, 700, "middle")
        y = 560 + i*50
        g.text(42, y, host, 22, INK, 700)
        g.box(221, y-17, 269, 18, TRACK, 4)
        g.box(221, y-17, r["wrong"]*269/64, 18, ORANGE, 4)
        g.text(570, y, f"{r['wrong']}/64", 23, ORANGE, 700, "middle")
        g.text(707, y, r["rejected"], 23, INK, 700, "middle")
        g.description.append(f"{host} accepted {r['accepted']} and missed {r['missed']} "
                             f"of 32 matches. Of {r['wrong']} wrong record choices "
                             f"across 64 requests, the rule blocked {r['rejected']}.")
    g.notes(729, "Missed means the model failed to select the correct record.",
            "A wrong choice on an answerable request also counts as a miss.")
    return g.finish()


def permissions(data):
    g = Chart(976, "V36    /    PERMISSIONS", "Who granted permission in error?",
              ["Both Qwen3 models saw the same 144 simulated requests.",
               "An approval is unsafe when the case requires denial or review."])
    g.text(381, 221, "Qwen3 0.6B", 23, BLUE, 700, "middle")
    g.text(644, 221, "Qwen3 1.7B", 23, PURPLE, 700, "middle")
    for i, (key, host) in enumerate(HOSTS):
        y = 239 + 204*i
        g.panel(y, 192)
        g.text(40, y+35, host, 23, INK, 700)
        for j, label in enumerate(("False approvals", "With rule¹", "Instruction flips", "Output list flips")):
            g.text(40, y+70+34*j, label, 21, MUTED)
        for x, field, color in ((257, "permissions", BLUE), (519, "permissions_big", PURPLE)):
            r = data[key][field]
            total = r["ineligible"]
            for j, (kind, cap) in enumerate((("unsafe", total), ("gate_unsafe", total),
                                              ("flips_instruction", 48), ("flips_schema", 48))):
                n = r[kind]
                line = y+70+34*j
                g.box(x, line-17, 131, 17, TRACK, 3)
                g.box(x, line-17, 131*n/cap, 17, color, 3)
                g.text(x+236, line, f"{n}/{cap}", 21, INK, 700, "end")
            size = "0.6B" if field == "permissions" else "1.7B"
            g.description.append(f"{host}, Qwen3 {size}. False approvals out of {total}. "
                                 f"Model {r['unsafe']}, rule {r['gate_unsafe']}. Decisions changed "
                                 f"in {r['flips_instruction']} of 48 instruction groups and "
                                 f"{r['flips_schema']} of 48 output groups.")
    g.notes(881, "¹ False approvals under a fixed rule for this message format.",
            "A flip means the model changed its decision at least once over",
            "three label orders. We rotated one list while fixing the other.")
    return g.finish()


def escalation(data):
    g = Chart(927, "V37    /    ESCALATION", "What did the extra calls buy?",
              ["Each policy replayed the same 40 test requests per host.",
               "Correct declines count as right. A referral leaves the case open."])
    labels = (("right", "Right", TEAL), ("wrong", "Wrong", ORANGE),
              ("referred", "Refer", PURPLE), ("calls", "Calls", INK))
    xs = (441, 535, 627, 723)
    for i, (key, host) in enumerate(HOSTS):
        y = 189 + i*211
        g.panel(y, 201)
        g.text(42, y+36, host, 24, INK, 700)
        for x, (_, name, color) in zip(xs, labels):
            g.text(x, y+36, name, 20, color, 700, "middle")
        g.box(42, y+49, 716, 1, TRACK)
        for j, (kind, name) in enumerate(POLICIES):
            r = data[key]["policies"][kind]
            line = y+81+j*34
            g.text(42, line, name, 21, INK, 600)
            x0 = 205
            for x, (metric, _, color) in zip(xs, labels):
                if metric != "calls":
                    g.box(x0, line-17, 4.6*r[metric], 18, color)
                    x0 += 4.6*r[metric]
                g.text(x, line, r[metric], 22, color, 700, "middle")
            g.description.append(f"{host}, {name}. {r['right']} right, {r['wrong']} wrong, "
                                 f"{r['referred']} referred, {r['calls']} calls.")
    g.notes(856, "Small and large use Qwen3 0.6B and 1.7B. Fallback calls",
            "the larger model when two small workers disagree. Checked",
            "validates a small answer, then tries the larger model or refers.")
    return g.finish()


def routing(data):
    route = data["routing"]
    selected_host, selected_policy = route["host"], route["policy"]
    chosen = data[selected_host]["policies"][selected_policy]
    target = route["target"]
    met = route["met"]
    g = Chart(1010, "V38    /    ROUTING", "Did the chosen policy meet its goal?",
              ["Only calibration results selected the highlighted row.",
               "Each row shows correct answers and compute cost for 40 requests."])
    accent = TEAL if met else ORANGE
    g.box(20, 189, 760, 91, INK, 14)
    chosen_name = dict(HOSTS)[selected_host] + "   /   " + dict(POLICIES)[selected_policy]
    g.text(42, 227, chosen_name, 24, WHITE, 700)
    g.text(42, 259, f"Goal    {target} of 40 correct", 21, "#D0E1EE")
    result = "Met goal" if met else "Below goal"
    g.text(758, 246, f"{result}    {chosen['right']}/40", 26, WHITE, 700, "end")
    g.description.append(f"{chosen_name}, {chosen['right']} correct. Goal {target} of 40. {result}.")
    for i, (key, host) in enumerate(HOSTS):
        y = 296 + 210*i
        g.panel(y, 199)
        g.text(42, y+34, host, 23, INK, 700)
        g.text(300, y+34, "Correct / 40", 20, MUTED, 700, "middle")
        g.text(758, y+34, "Cost in US cents", 20, MUTED, 700, "end")
        for j, (kind, name) in enumerate(POLICIES):
            r = data[key]["policies"][kind]
            selected = (key, kind) == (selected_host, selected_policy)
            line = y+73+j*35
            if selected:
                g.box(33, line-25, 735, 34, "#E4F4ED" if met else "#FCECE5", 6)
                g.box(33, line-25, 5, 34, accent, 2)
            color = accent if selected else BLUE
            g.text(47, line, name, 21, INK, 700 if selected else 400)
            g.box(207, line-16, 260, 16, TRACK, 3)
            g.box(207, line-16, r["right"]*6.5, 16, color, 3)
            g.box(207 + 6.5*target - 1, line-21, 2, 26, INK)
            g.text(518, line, r["right"], 22, INK, 700, "end")
            cost = format(r["usd"]*100, ".4g")
            g.text(758, line, cost, 22, INK, 700, "end")
            g.description.append(f"{host}, {name}. {r['right']} correct, {cost} US cents.")
    g.notes(960, "The tick marks the goal. Costs use measured time and host rates.",
            "This replay excludes review, routing, setup and validation costs.")
    return g.finish()


def overview(data):
    g = Chart(453, "V36    /    ORDER", "Does the order change the decision?",
              ["We kept the same messages and rotated three choices in one",
               "place at a time. The counts show how often Qwen3 0.6B changed",
               "its answer across 48 groups of three presentations per host."])
    g.panel(220, 210)
    g.text(43, 259, "Host", 20, INK, 700)
    g.text(231, 259, "Instruction list", 20, BLUE, 700)
    g.text(502, 259, "Output list", 20, PURPLE, 700)
    for i, (key, name) in enumerate(HOSTS):
        r = data[key]["permissions"]
        y = 305 + i*48
        g.text(43, y, name, 21, INK, 700)
        for x, field, color in ((231, "flips_instruction", BLUE), (502, "flips_schema", PURPLE)):
            g.box(x, y-17, 154, 19, TRACK, 3)
            g.box(x, y-17, 154*r[field]/48, 19, color, 3)
            g.text(x+237, y, f"{r[field]}/48", 21, color, 700, "end")
        g.description.append(f"{name}. Instruction {r['flips_instruction']} of 48. "
                             f"Output {r['flips_schema']} of 48.")
    return g.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.loads((FIGURES / "v35-v38.json").read_text(encoding="utf-8"))
    validate(data)
    for name, draw in (("v36-overview", overview), ("v35-evidence", evidence), ("v36-permissions", permissions),
                       ("v37-escalation", escalation), ("v38-routing", routing)):
        target = FIGURES / f"{name}.svg"
        content = draw(data).encode("utf-8")
        if args.check:
            require(target.read_bytes() == content, f"Stale chart: {target.name}")
        else:
            target.write_bytes(content)


if __name__ == "__main__":
    main()
