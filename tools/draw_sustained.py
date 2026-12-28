"""Rebuild the A02 charts from the published timing, stage and vote counts."""
import argparse
import json
from html import escape
from math import ceil, isfinite
from pathlib import Path

FIGURES = Path(__file__).resolve().parents[1] / "docs" / "figures"
INK, MUTED, LINE = "#142E45", "#40596D", "#D6E2E9"
PAPER, WHITE = "#F3F7FA", "#FFFFFF"
BLUE, TEAL, ORANGE = "#28589F", "#006C61", "#AF421F"
STAGES = ("Propose", "Review", "Decide")
OUTCOMES = ("exact", "other", "infeasible")


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def count(n):
    return type(n) is int and n >= 0


def bucket(row, total, label):
    require(all(count(row[k]) for k in ("n", *OUTCOMES))
            and row["n"] == total == sum(row[k] for k in OUTCOMES),
            f"Inconsistent counts for {label}")


def movements(data, field, rows):
    for name, a, b in (("proposal_review", 0, 1), ("review_decision", 1, 2),
                       ("proposal_decision", 0, 2)):
        t = data[field][name]
        before, after = rows[a], rows[b]
        require(all(count(t[k]) for k in ("n", "changed", "corrected", "regressed",
                                            "left_infeasible", "became_infeasible"))
                and t["n"] == before["n"] == after["n"]
                and t["changed"] <= t["n"] - before["exact"] + t["regressed"],
                f"Invalid {field} transition {name}")
        for key, gained, lost in (("exact", t["corrected"], t["regressed"]),
                                  ("infeasible", t["became_infeasible"], t["left_infeasible"])):
            require(gained + lost <= t["changed"] and before[key] - lost + gained == after[key]
                    and lost <= before[key] and gained <= t["n"] - before[key],
                    f"Inconsistent {field} transition {name} for {key}")


def review_matrix(data):
    review, final = data["team_votes"][1:]
    matrix = data["exploratory"]["after_check"]
    all_rows = matrix["all"]
    for label in ("all", *OUTCOMES):
        r = matrix[label]
        bucket(r, review["n"] if label == "all" else review[label], label)
        require(count(r["same_plan"]) and r["same_plan"] <= (r["n"] if label == "all" else r[label])
                and count(r["same_plan_individual"])
                and 2*r["same_plan"] <= r["same_plan_individual"] <= 4*(r["n"] + r["same_plan"])
                and count(r["unanimous_wrong"]) and r["unanimous_wrong"] <= r["n"] - r["exact"],
                f"Invalid plurality details for {label}")
    for key in ("n", *OUTCOMES, "same_plan", "same_plan_individual", "unanimous_wrong"):
        require(sum(matrix[row][key] for row in OUTCOMES) == all_rows[key],
                f"Review groups disagree with aggregate {key}")
    unanimous_exact = final["unanimous"] - all_rows["unanimous_wrong"]
    require(all(all_rows[k] == final[k] for k in OUTCOMES)
            and matrix["exact"]["same_plan"] == matrix["exact"]["exact"]
            and count(data["exploratory"]["qualified_total"])
            and data["exploratory"]["qualified_total"] == final["exact"] + final["other"]
            and 0 <= unanimous_exact <= final["exact"],
            "Inconsistent final team vote totals")
    t = data["plurality_transitions"]["review_decision"]
    require(t["changed"] == final["n"] - all_rows["same_plan"]
            and t["corrected"] == final["exact"] - matrix["exact"]["exact"]
            and t["regressed"] == review["exact"] - matrix["exact"]["exact"]
            and t["became_infeasible"] == final["infeasible"] - matrix["infeasible"]["infeasible"]
            and t["left_infeasible"] == review["infeasible"] - matrix["infeasible"]["infeasible"],
            "Vote transitions disagree with review outcomes")


def plan_counts(counts, total):
    require(set(counts) == set("ABCD") and all(count(v) for v in counts.values())
            and sum(counts.values()) == total, "Plan counts do not match the total")


def validate(data):
    require(data["partial"] is False and count(data["pending"]) and data["pending"] == 0,
            "Only a closed 20-minute run can be published")
    for k in ("agents", "teams", "workers", "seconds", "updates", "participated",
              "total", "failures", "cutoffs", "unpaired_valid", "partial_updates", "note_length_matches"):
        require(count(data[k]), f"Invalid {k} count")
    require((data["agents"], data["teams"], data["workers"], data["seconds"])
            == (128, 16, 4, 1200), "Unexpected pilot design")
    updates = data["updates"]
    require(data["participated"] == data["agents"] and updates >= data["teams"]
            and data["cutoffs"] <= data["workers"], "Incomplete participation or invalid cutoffs")
    require(24*updates + data["unpaired_valid"] == data["total"], "Invalid paired response total")
    partials = data["partial_updates"]
    unpaired = data["unpaired_valid"]
    attempted = unpaired + data["failures"] + data["cutoffs"]
    require(unpaired <= 23*partials and partials <= attempted <= 24*partials,
            "Inconsistent incomplete update counts")
    lo, hi = data["update_range"]
    require(count(lo) and count(hi) and 0 < lo <= hi
            and 15*lo + hi <= updates <= lo + 15*hi, "Invalid team update range")
    require(data["note_length_matches"] <= data["total"], "Invalid handoff count")
    plan_counts(data["valid_choices"], data["total"])
    proposals = data["first_proposals"]
    require(len(proposals) == 2, "Missing proposal round")
    for group in proposals:
        require(count(group["n"]) and group["n"] == 128
                and all(type(v) in (int, float) and isfinite(v) and v > 0
                        for v in (group["median_seconds"], group["median_eval_tokens"])),
                "Invalid proposal comparison")
    positions = data["exploratory"]["positions"]
    require(len(positions) == len(STAGES), "Missing team vote positions")
    for distribution in [*positions, data["exploratory"]["targets"]]:
        plan_counts(distribution, updates)
    require(len(data["minutes"]) == 20, "Each minute must have a measurement")
    for i, m in enumerate(data["minutes"], 1):
        require(count(m["minute"]) and m["minute"] == i and count(m["completed"])
                and m["completed"] > 0, f"Invalid minute {i}")
        busy, four = m["busy"], m["four"]
        require(all(type(v) in (int, float) and isfinite(v) for v in (busy, four))
                and 0 < four <= 60 and 0 < busy <= 240, f"Invalid seconds at minute {i}")
        # Outside the four-client intervals, no more than three clients are active.
        require(4*four - 1e-8 <= busy <= 180 + four + 1e-8, f"Inconsistent minute {i} occupancy")
    require(sum(m["completed"] for m in data["minutes"]) == data["total"],
            "Minute counts disagree with total valid responses")
    for field, size in (("stages", 8*updates), ("team_votes", updates)):
        require(tuple(s["label"] for s in data[field]) == STAGES, f"Unexpected {field} labels")
        for stage in data[field]:
            bucket(stage, size, field + " " + stage["label"])
    for stage, vote in zip(data["stages"], data["team_votes"]):
        require(count(vote["tied"]) and count(vote["unanimous"])
                and vote["tied"] + vote["unanimous"] <= updates,
                "Invalid tie or unanimity counts")
        # With eight voters and four plans, each leading plan has at least two votes.
        require(all(2*vote[k] <= stage[k] for k in OUTCOMES),
                "Impossible team counts for individual votes")
    movements(data, "transitions", data["stages"])
    movements(data, "plurality_transitions", data["team_votes"])
    review_matrix(data)


class Chart:
    """Draw text and rectangles in one light, fixed-contrast coordinate system."""
    def __init__(self, height, section, title, subtitle):
        self.height = height
        self.title = title
        self.description = [subtitle]
        self.parts = []
        self.box(0, 0, 880, height, PAPER, 18)
        self.box(26, 24, 16, 16, TEAL, 4)
        self.text(54, 40, "ENERGYPILOT   /   GRAVITON4", 19, TEAL, 700)
        self.text(854, 40, "A02   /   " + section, 19, MUTED, 700, "end")
        self.text(24, 96, title, 35, INK, 700)
        self.text(26, 138, subtitle, 22, MUTED)

    def box(self, x, y, width, height, color, radius=0):
        if width > 0 and height > 0:
            self.parts.append(
                f'<rect x="{x:.3f}" y="{y:.3f}" width="{width:.3f}" height="{height:.3f}" '
                f'rx="{radius:g}" fill="{color}"/>')

    def text(self, x, y, value, size=22, color=INK, weight=400, anchor="start"):
        self.parts.append(
            f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')

    def stats(self, y, items):
        self.box(20, y, 840, 101, INK, 14)
        for i, (value, label) in enumerate(items):
            x = 160 + i*280
            self.text(x, y+45, value, 32, WHITE, 700, "middle")
            self.text(x, y+78, label, 20, "#DFEDF5", 400, "middle")
            if i:
                self.box(x-140, y+21, 1, 59, "#557084")
            self.description.append(f"{label} {value}.")

    def notes(self, y, *lines):
        self.description.extend(lines)
        for i, line in enumerate(lines):
            self.text(26, y + 30*i, line, 20, MUTED)

    def finish(self):
        h = self.height
        return "\n".join([
            f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{h}" '
            f'viewBox="0 0 880 {h}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(self.title)}</title>',
            f'<desc id="desc">{escape(" ".join(self.description))}</desc>',
            '<g font-family="DejaVu Sans,Arial,sans-serif">',
            *self.parts, "</g>", "</svg>", "",
        ])


def timing(data):
    rows = data["minutes"]
    busy = sum(m["busy"] for m in rows)
    share = busy/(data["seconds"]*data["workers"])
    all_four = sum(m["four"] for m in rows)
    completed = sum(m["completed"] for m in rows)
    g = Chart(920, "CONCURRENCY", "How often were all four clients active?",
              "Four clients shared requests from 128 logical agents for 20 minutes.")
    g.stats(166, ((f"{completed:,}", "Valid responses"), (f"{share:.2%}", "Client time in use"),
                  (f"{all_four:,.1f} s", "All four active")))
    g.box(20, 285, 840, 521, WHITE, 15)
    peak = max(m["completed"] for m in rows)
    step = 1 if peak <= 10 else 5 if peak <= 60 else 10
    cap = max(2*step, 2*step*ceil(peak/(2*step)))
    for chart, (metric, title, color, top) in enumerate((
            ("four", "Seconds with all four clients active", TEAL, 60),
            ("completed", "Valid responses per minute", BLUE, cap))):
        baseline = 483 + chart*235
        g.text(44, baseline-151, title, 24, INK, 700)
        values = [m[metric] for m in rows]
        if metric == "four":
            span = f"{min(values):.2f}–{max(values):.2f} s"
        else:
            span = f"{min(values):,}–{max(values):,} per minute"
        g.text(830, baseline-151, span, 21, color, 700, "end")
        for tick in (0, 0.5, 1):
            y = baseline - tick*124
            g.box(95, y, 738, 1, LINE)
            g.text(81, y+7, f"{top*tick:g}", 18, MUTED, 500, "end")
        for i, m in enumerate(rows):
            x = 114 + 36.8*i
            h = 124*m[metric]/top
            g.box(x-13, baseline-h, 26, h, color)
            if metric == "completed":
                g.text(x, baseline+30, m["minute"], 18, MUTED, 500, "middle")
    g.text(463, 785, "Minute after warm-up", 20, MUTED, 600, "middle")
    for row in rows:
        g.description.append(f"Minute {row['minute']}, {row['four']:g} seconds with four requests, "
                             f"{row['busy']:g} active client seconds, {row['completed']} responses.")
    g.notes(845, "Four clients can log up to 4,800 active seconds in 20 minutes.",
            "The upper bars count time when every client had a request in flight.",
            "The lower bars count responses in the minute they finished.")
    return g.finish()


def quality(data):
    g = Chart(946, "PLAN QUALITY", "What changed after sharing evidence?",
              "Sixteen teams of eight agents evaluated four simulated recovery plans.")
    rows = data["stages"]
    g.stats(166, ((f"{data['updates']:,}", "Complete team updates"),
                  (f"{sum(r['n'] for r in rows):,}", "Scored choices"),
                  (f"{data['participated']:,}", "Agents participating")))
    labels = (("exact", "Cheapest feasible", TEAL), ("other", "Costlier feasible", BLUE),
              ("infeasible", "Infeasible", ORANGE))
    cues = ("Own observation", "All eight observations and a peer’s proposal",
            "Team vote and a rule check on the leading plan")
    for i, (stage, cue) in enumerate(zip(rows, cues)):
        y = 285 + 189*i
        total = stage["n"]
        g.box(20, y, 840, 177, WHITE, 14)
        g.box(41, y+17, 37, 37, INK, 19)
        g.text(59, y+44, i+1, 22, WHITE, 700, "middle")
        g.text(93, y+44, stage["label"], 25, INK, 700)
        g.text(833, y+43, cue, 21, MUTED, 500, "end")
        x = 44
        g.description.append(f"{stage['label']}. {cue}. {total} scored choices.")
        for j, (metric, name, color) in enumerate(labels):
            n = stage[metric]
            w = 792*n/total
            g.box(x, y+69, w, 24, color)
            x += w
            cx = 176 + j*264
            g.text(cx, y+126, f"{n:,}   ·   {n/total:.1%}", 23, color, 700, "middle")
            g.text(cx, y+155, name, 20, MUTED, 500, "middle")
            g.description.append(f"{name} {n}.")
    g.notes(881, "An exact answer is the cheapest plan passing every check.",
            "Scores include only updates in which the team finished all three stages.")
    return g.finish()


def votes(data):
    groups = data["exploratory"]["after_check"]
    blocked = groups["infeasible"]
    g = Chart(868, "TEAM VOTES", "What followed a failed plan check?",
              "Team pluralities at review and final vote for each completed update.")
    g.stats(166, ((f"{blocked['n']:,}", "Flagged at review"),
                  (f"{blocked['exact'] + blocked['other']:,}", "Switched to feasible"),
                  (f"{blocked['infeasible']:,}", "Still infeasible")))
    g.box(20, 285, 840, 361, WHITE, 15)
    g.text(44, 329, "Review leader", 23, INK, 700)
    g.text(551, 329, "Final leader", 23, INK, 700, "middle")
    g.box(44, 350, 789, 1, LINE)
    columns = (("exact", "Cheapest", TEAL), ("other", "Costlier", BLUE),
               ("infeasible", "Blocked", ORANGE), ("n", "Total", INK))
    g.description.append("Rows show review pluralities and columns show final pluralities.")
    for j, (_, label, color) in enumerate(columns):
        g.text(341+137*j, 390, label, 21, color, 700, "middle")
    for i, (key, label) in enumerate((("infeasible", "Blocked"), ("exact", "Cheapest"),
                                       ("other", "Costlier"), ("all", "Total"))):
        row = groups[key]
        y = 440 + i*58
        if i == 0:
            g.box(35, y-34, 810, 50, "#FFF0E6", 8)
            g.box(35, y-34, 6, 50, ORANGE, 3)
        if key == "all":
            g.box(44, y-39, 789, 1, LINE)
        g.text(53, y, label, 22, ORANGE if i == 0 else INK, 700)
        for j, (category, _, color) in enumerate(columns):
            g.text(341+137*j, y, f"{row[category]:,}", 24, color, 700, "middle")
        g.description.append(f"{label} at review, {row['n']} cases. The final leader would "
                             f"be cheapest feasible in {row['exact']}, costlier feasible in "
                             f"{row['other']} and blocked in {row['infeasible']}.")
    same = (f"{blocked['same_plan']:,} of {blocked['n']:,} flagged plans also won the final vote."
            if blocked["n"] else "No review leader failed the plan check.")
    g.text(26, 689, same, 23, INK, 700)
    g.description.append(same)
    g.notes(735, "A blocked plan would fail at least one of the eight checks.",
            "Cheapest and costlier both refer to plans that pass all eight checks.",
            "The highest vote count leads. Ties go to the earliest label from A to D.",
            "This exploratory comparison cannot isolate the effect of the check.")
    return g.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.loads((FIGURES / "sustained.json").read_text(encoding="utf-8"))
    validate(data)
    for name, render in (("sustained-time", timing), ("sustained-quality", quality),
                         ("sustained-votes", votes)):
        target = FIGURES / f"{name}.svg"
        content = render(data).encode("utf-8")
        if args.check:
            require(target.read_bytes() == content, f"Stale {target.name}")
        else:
            target.write_bytes(content)


if __name__ == "__main__":
    main()
