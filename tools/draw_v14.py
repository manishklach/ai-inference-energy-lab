"""Regenerate five V14 charts from the published aggregate counts. Standard library only."""
from math import isfinite
from pathlib import Path
from xml.sax.saxutils import escape

# stops partitions the 24 cases by final specialist count. Lead reviews are inside stops[2].
DATA = {'full_fixed': {'correct': 7,
                'wrong': 16,
                'withheld': 1,
                'workers': 192,
                'leads': 17,
                'elapsed_s': 106.331601123,
                'stops': [0, 0, 24]},
 'staged_fixed': {'correct': 9,
                  'wrong': 15,
                  'withheld': 0,
                  'workers': 124,
                  'leads': 11,
                  'elapsed_s': 138.80595919499999,
                  'stops': [8, 5, 11]},
 'full_rotated': {'correct': 7,
                  'wrong': 14,
                  'withheld': 3,
                  'workers': 192,
                  'leads': 17,
                  'elapsed_s': 97.398302198,
                  'stops': [0, 0, 24]},
 'staged_rotated': {'correct': 8,
                    'wrong': 15,
                    'withheld': 1,
                    'workers': 126,
                    'leads': 12,
                    'elapsed_s': 137.143190681,
                    'stops': [9, 3, 12]}}

N = 24
STAGES = (2, 4, 8)
MAX_CALLS = N * (8 + 1)
SCHEMAS = (("fixed", "Fixed schema"), ("rotated", "Rotated schema"))
TEAMS = (("full", "All eight"), ("staged", "Staged"))
INK, SLATE, PAPER = "#162d46", "#476078", "#f4f7fb"
BLUE, TEAL, RED, VIOLET = "#315c89", "#087268", "#a84324", "#6a51a3"
BORDER, TRACK, WHITE = "#c5d6e6", "#dce7f1", "#ffffff"


def validate(data):
    if set(data) != {f"{t}_{s}" for t, _ in TEAMS for s, _ in SCHEMAS}:
        raise ValueError("Both team sizes and both schema orders are required")
    for key, row in data.items():
        counts = [row[k] for k in ("correct", "wrong", "withheld", "workers", "leads")]
        stops = row["stops"]
        if len(stops) != 3 or any(type(n) is not int or n < 0 for n in [*counts, *stops]):
            raise ValueError("Nonnegative integer counts and three stop counts are required")
        if sum(counts[:3]) != N or sum(stops) != N:
            raise ValueError("Each arm must account for all 24 handoffs")
        if key.startswith("full_") and stops[2] != N:
            raise ValueError("All full-team cases use eight specialists")
        if sum(n * size for n, size in zip(stops, STAGES)) != row["workers"]:
            raise ValueError("Specialist calls and stage counts disagree")
        if not row["withheld"] <= row["leads"] <= stops[2]:
            raise ValueError("Only cases that reached eight can go to the lead, and only reviewed cases can be withheld")
        if not isfinite(row["elapsed_s"]) or row["elapsed_s"] <= 0:
            raise ValueError("Expected positive, finite total seconds")


class Figure:
    def __init__(self, title, description, subtitle, height):
        self.out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="{height}" '
            f'viewBox="0 0 1060 {height}" role="img" aria-labelledby="t d">',
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(description)}</desc>',
            '<g font-family="DejaVu Sans,Arial,sans-serif">',
        ]
        self.box(0, 0, 1060, height, PAPER, 22)
        self.text(36, 43, "ENERGYPILOT   /   V14     •     GRAVITON4     /     STAGED REVIEW", 17, BLUE, 700)
        self.text(36, 99, title, 41, INK, 700)
        self.text(36, 141, subtitle)

    def text(self, x, y, value, size=19, color=INK, weight=400, anchor="start"):
        self.out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'
        )

    def box(self, x, y, w, h, fill, radius=0, stroke="none"):
        self.out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        )

    def tile(self, x, y, color, dot=False):
        self.box(x, y, 34, 34, color, 5)
        if dot:
            self.out.append(f'<circle cx="{x+17}" cy="{y+17}" fill="{WHITE}" r="7"/>')

    def svg(self):
        return "\n".join(self.out + ["</g></svg>", ""])


def calls(row):
    return row["workers"] + row["leads"]


def tradeoff_alt(data):
    lines = ["Each policy saw the same 24 handoffs."]
    for schema, name in SCHEMAS:
        for team, label in TEAMS:
            r = data[f"{team}_{schema}"]
            lines.append(f'{name}, {label.lower()}. {calls(r)} calls in {r["elapsed_s"]:.1f} seconds '
                         f'with {r["correct"]} correct, {r["wrong"]} wrong and {r["withheld"]} withheld.')
    return " ".join(lines)


def effect(full, staged):
    delta = calls(staged) - calls(full)
    diff = staged["correct"] - full["correct"]
    uses = (f"{abs(delta)} {'more' if delta > 0 else 'fewer'} "
            f"{'call' if abs(delta) == 1 else 'calls'}") if delta else "the same number of calls"
    right = f"{abs(diff)} {'more' if diff > 0 else 'fewer'}" if diff else "the same number"
    return f"Staging used {uses} and got {right} right."


def tradeoff(data):
    validate(data)
    g = Figure("What did staged review change?", tradeoff_alt(data),
               "The same 24 handoffs ran under each policy. Staged teams started with two specialists.", 731)
    for x, label, color, anchor in (
        (52, "Team", INK, "start"), (205, "Model calls", BLUE, "start"),
        (539, "Total time", INK, "middle"), (690, "Correct", TEAL, "middle"),
        (827, "Wrong", RED, "middle"), (961, "Withheld", SLATE, "middle"),
    ):
        g.text(x, 197, label, 20, color, 700, anchor)
    for i, (schema, name) in enumerate(SCHEMAS):
        full, staged = (data[f"{t}_{schema}"] for t, _ in TEAMS)
        y = 217 + i * 211
        g.box(27, y, 1006, 194, WHITE, 15, BORDER)
        g.box(28, y+1, 1004, 55, "#e4edf7", 14)
        g.box(28, y+30, 1004, 26, "#e4edf7")
        g.text(52, y+37, name, 23, INK, 700)
        g.text(1007, y+36, effect(full, staged), 18, BLUE, 700, "end")
        for j, (team, label) in enumerate(TEAMS):
            r = data[f"{team}_{schema}"]
            base = y + 102 + j*62
            g.text(52, base, label, 21, INK, 700)
            g.box(205, base-17, 161, 18, TRACK, 4)
            g.box(205, base-17, round(161*calls(r)/MAX_CALLS, 3), 18, BLUE, 4)
            g.text(431, base, calls(r), 23, BLUE, 700, "end")
            g.text(539, base, f'{r["elapsed_s"]:.1f} s', 21, INK, 400, "middle")
            for x, field, color in ((690, "correct", TEAL), (827, "wrong", RED), (961, "withheld", SLATE)):
                g.text(x, base, r[field], 25, color, 700, "middle")
    g.text(36, 662, "The schema lists allowed answers in a fixed or rotating order. A justified HOLD counts as correct.", 19)
    g.text(36, 699, "Withheld means no answer. Bars run from 0 to 216 calls and include specialists and lead reviews.", 18, SLATE)
    return g.svg()


def stages_alt(data):
    lines = ["Each staged policy handled 24 handoffs."]
    for schema, name in SCHEMAS:
        r = data[f"staged_{schema}"]
        a, b, c = r["stops"]
        lines.append(f'{name}. {a} stopped at two specialists, {b} at four and {c} reached eight. '
                     f'The lead reviewed {r["leads"]} of the cases that reached eight.')
    return " ".join(lines)


def stages(data):
    validate(data)
    g = Figure("When did the staged team stop?", stages_alt(data),
               "Each handoff started with two specialists. The scheduler could add two more, then another four.", 695)
    for x, color, dot, name in (
        (36, BLUE, False, "2 specialists"), (278, TEAL, False, "4 specialists"),
        (522, VIOLET, False, "8 specialists"), (771, VIOLET, True, "8 plus lead review"),
    ):
        g.tile(x, 171, color, dot)
        g.text(x+47, 195, name, 19, INK, 700)
    for i, (schema, name) in enumerate(SCHEMAS):
        r = data[f"staged_{schema}"]
        a, b, c = r["stops"]
        y = 232 + i * 183
        g.box(27, y, 1006, 166, WHITE, 15, BORDER)
        g.text(53, y+42, name, 24, INK, 700)
        g.text(1007, y+42, f"{a+b} of 24 stopped before eight", 21, INK, 700, "end")
        for case in range(N):
            color = BLUE if case < a else TEAL if case < a+b else VIOLET
            g.tile(53+40*case, y+65, color, case >= N-r["leads"])
        for x, count, size, color in ((53, a, 2, BLUE), (285, b, 4, TEAL), (527, c, 8, VIOLET)):
            g.text(x, y+138, f"{count} at {size}", 21, color, 700)
        note = f'Lead reviewed {r["leads"]} of {c}' if c else "No lead reviews"
        g.text(1007, y+138, note, 20, VIOLET, 700, "end")
    g.text(36, 624, "One tile per handoff, grouped by final team size. A dot marks a review within the group of eight.", 19)
    g.text(36, 662, "The lead reviewed a case only if no allowed answer earned a majority among the eight specialists.", 18, SLATE)
    return g.svg()


# Matched differences, grouped by how many specialists the staged arm used.
# Each entry is (cases, calls saved, staged seconds minus full seconds).
PAIRED = {'fixed': [(8, 52, -14.1658101), (5, 23, 8.6233136), (11, -1, 38.0168546)],
 'rotated': [(9, 58, -32.7975131), (3, 13, 15.4947423), (12, 0, 57.0476593)]}


def timing(data, paired):
    validate(data)
    groups = ("2 workers", "4 workers", "8 workers")
    span = max(abs(delta) for rows in paired.values() for _,_,delta in rows)
    scale = 198 / max(span,1)
    details = []
    for schema,name in SCHEMAS:
        f,s=data["full_"+schema],data["staged_"+schema]
        rows=paired[schema]
        if ([n for n,_,_ in rows] != s["stops"] or sum(saved for _,saved,_ in rows) != calls(f)-calls(s)
            or abs(sum(delta for _,_,delta in rows)-(s["elapsed_s"]-f["elapsed_s"]))>1e-5):
            raise ValueError("Matched time groups disagree with totals")
        details.append(name+". "+" ".join(f"{n} at {k} workers, {saved} calls saved, {dt:+.1f} seconds."
                      for k,(n,saved,dt) in zip(STAGES,rows)))
    g=Figure("Where did the time go?", " ".join(details),
             "Each row compares the same handoffs. Total time change equals staged time minus all-eight time.", 786)
    for x,label,anchor,color in [(51,"Staged exit","start",INK),(255,"Cases","middle",INK),
                                 (408,"Calls saved","middle",BLUE),(583,"Faster","middle",TEAL),
                                 (736,"0 s","middle",SLATE),(896,"Slower","middle",RED)]:
        g.text(x,197,label,20,color,700,anchor)
    for i,(schema,name) in enumerate(SCHEMAS):
        rows=paired[schema]
        y=217+i*234
        g.box(27,y,1006,219,WHITE,15,BORDER)
        g.box(28,y+1,1004,54,"#e4edf7",14)
        g.box(28,y+30,1004,25,"#e4edf7")
        g.text(52,y+36,name,22,INK,700)
        g.text(1006,y+36,f"Net change   {sum(r[2] for r in rows):+.1f} s",20,INK,700,"end")
        g.box(735,y+56,2,149,BORDER)
        for j,(n,saved,dt) in enumerate(rows):
            line=y+94+j*50
            g.text(52,line,groups[j],21)
            g.text(255,line,n,21,INK,400,"middle")
            g.text(408,line,saved,21,BLUE,700,"middle")
            end=736+dt*scale
            ink=TEAL if dt<0 else RED
            g.box(min(736,end),line-17,abs(dt)*scale,18,ink,4)
            g.text(end+(-10 if dt<0 else 10),line,f"{dt:+.1f} s",18,ink,700,"end" if dt<0 else "start")
    g.text(36,721,"A staged team that reaches eight waits for three waves. The full team launches all eight together.",19)
    g.text(36,756,"Groups reflect observed stops. Case difficulty, order and prompt reuse can all affect timing.",18,SLATE)
    return g.svg()


# Within each schema, 12 handoffs ran all eight first and 12 ran staged first.
# Rows hold all-eight seconds, staged seconds, all-eight busy seconds and staged busy seconds.
ORDER = {'fixed': [(82.9733075, 41.6803906, 538.02, 116.34), (23.3582936, 97.1255686, 144.7, 251.21)],
 'rotated': [(71.4064631, 28.2222551, 470.19, 67.87), (25.9918391, 108.9209356, 161.87, 295.83)]}


def order(data, split):
    rows = []
    for schema,name in SCHEMAS:
        a,b=split[schema]
        if any(abs(a[i]+b[i]-data[key+"_"+schema]["elapsed_s"])>1e-5 for i,key in enumerate(("full","staged"))):
            raise ValueError("Order groups do not recover total duration")
        for label,(f,s,fc,sc) in zip(("All eight earlier","Staged earlier"),(a,b)):
            rows.append((name,label,s-f,sc-fc))
    description=" ".join(f"{schema}, {label.lower()}. {dt:+.1f} seconds and {dc:+.1f} busy seconds."
                         for schema,label,dt,dc in rows)
    g=Figure("Which team ran earlier?",description,
             "Staged minus all eight, grouped by relative order. Each row covers 12 handoffs.",655)
    g.text(52,201,"Within each pair",20,INK,700)
    g.text(436,201,"Elapsed seconds",20,INK,700,"middle")
    g.text(819,201,"Guest CPU busy seconds",20,INK,700,"middle")
    for j,(_,name) in enumerate(SCHEMAS):
        y=219+176*j
        g.box(27,y,1006,163,WHITE,15,BORDER)
        g.text(52,y+37,name,22,INK,700)
        for mid in (436,819):
            g.box(mid-1,y+34,2,115,BORDER)
            g.text(mid,y+26,"0",15,SLATE,400,"middle")
        for i,(_,label,t,c) in enumerate(rows[2*j:2*j+2]):
            base=y+83+i*52
            g.text(52,base,label,19)
            for mid,x,lim in [(436,t,90),(819,c,450)]:
                end=mid+x*117/lim
                color=TEAL if x<0 else RED
                g.box(min(end,mid),base-17,abs(mid-end),18,color,4)
                g.text(end+(-8 if x<0 else 8),base,f"{x:+.1f}",18,color,700,"end" if x<0 else "start")
    g.text(36,597,"Lower values favor staging. Both measures changed direction when the order reversed.",19)
    g.text(36,631,"The groups contain different cases. Repeated prompts and shared servers complicate the comparison.",18,SLATE)
    return g.svg()


# Agreement across all four final decisions. The last group includes withheld answers.
AGREEMENT = (7, 8, 5, 4)


def agreement(counts):
    if len(counts)!=4 or any(type(n) is not int or n<0 for n in counts) or sum(counts)!=N:
        raise ValueError("Expected one status for each of 24 handoffs")
    correct,dispatch,hold,split=counts
    same=N-split
    summary=f"All four policies agreed on {same} cases. {correct} decisions were correct, {dispatch} sent work to the wrong site or during a hold, and {hold} held unnecessarily. The other {split} had mixed decisions."
    g=Figure(f"Four policies agreed {same} times",summary,
             "Each tile represents one synthetic handoff. We compared all four final decisions on that handoff.",571)
    g.box(27,176,1006,307,WHITE,15,BORDER)
    groups=[(TEAL,"Correct","Valid route or justified hold"),(RED,"Wrong dispatch","Wrong site or suspended work"),
            (VIOLET,"False hold","An authorized site was available"),(SLATE,"Decisions differed","At least two policies disagreed")]
    i=0
    for j,(n,(color,label,detail)) in enumerate(zip(counts,groups)):
        for _ in range(n):
            g.tile(53+40*i,208,color)
            i+=1
        x=55+485*(j%2)
        y=306+95*(j//2)
        g.box(x,y-19,19,19,color,4)
        g.text(x+33,y,f"{n}   {label}",23,color,700)
        g.text(x+33,y+32,detail,18,SLATE)
    g.text(36,535,f"The same {dispatch+hold} errors survived every change to team size and answer order.",21,INK,700)
    return g.svg()


if __name__ == "__main__":
    dest = Path(__file__).resolve().parents[1] / "docs/figures"
    (dest / "v14-tradeoff.svg").write_text(tradeoff(DATA), encoding="utf-8")
    (dest / "v14-stages.svg").write_text(stages(DATA), encoding="utf-8")
    (dest / "v14-timing.svg").write_text(timing(DATA, PAIRED), encoding="utf-8")
    (dest / "v14-order.svg").write_text(order(DATA, ORDER), encoding="utf-8")
    (dest / "v14-agreement.svg").write_text(agreement(AGREEMENT), encoding="utf-8")
