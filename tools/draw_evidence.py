"""Render teaching examples and published summaries using only the standard library."""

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


def operator_figures():
    import runpy

    case=runpy.run_path(str(DOC.parent/"verification"/"paired.py"))
    data=case["report"](case["fixture"]())
    rows=data["rows"]
    tag="SYNTHETIC     /     MATCHED QUEUE     /     V1"
    p,label,box=canvas(tag,"Can the parser accept a wrong answer?",
        "Exact integer contract · negative signs carry meaning. Reject wrappers and never repair the sign.")
    for x,t in zip([45,240,405,575,797],["Request","Reference","Response","Parser","Meaning"]):
        label(x,130,t,16)
    for j,i in enumerate([1,2,3,4]):
        r=rows[i]
        e=r["change"]
        y=173+49*j
        for x,value in zip([45,240,405,575,797],[r['id'],r['answer'],e['value'],"accept" if e["valid"] else "reject","correct" if e['hit'] else "wrong sign" if e["sign"] else "ungraded"]):
            label(x,y,value,21,mint if e['hit'] else amber)
    yield "queue-grade",finish(p)

    p,label,box=canvas(tag,"One rescue, one late peer, one delayed peer",
        "Milliseconds from first arrival · bars show service · vertical marker is B’s deadline. Other offers omitted.")
    def line(x,y,x2,y2,color):
        p.append(f'<path d="M{x} {y} L{x2} {y2}" stroke="{color}" stroke-width="2"/>')
    x=lambda t:180+t*3.7
    for j,arm in enumerate(["base","change"]):
        y=165+j*83
        label(36,y+8,["Baseline","Candidate"][j])
        for r,col in zip(rows[:3],[blue,amber,mint]):
            e=r[arm]
            box(x(e["start"]),y-20,x(e["end"])-x(e["start"])-3,42,col)
            label(x(e["start"])+10,y+7,r["id"]+(" pass" if e["Q"] else " fail"),16,ink)
    t=rows[1]["due"]
    line(x(t),126,x(t),288,"white")
    label(x(t)-14,118,f"B due {t} ms",15,"white")
    for t in range(0,211,30):
        label(x(t)-9,320,t,16)
    yield "queue-delay",finish(p)

    p,label,box=canvas(tag,"Which resource became available?",
        "Times in ms · only G has a server termination record. Neither event proves the accelerator became idle.")
    g,h,i=(r["change"] for r in rows[6:])
    for j,(t,k) in enumerate([(g["end"],"G cancelled"),(g['release'],"Slot released"),(h['first'],"H first token"),(h["visible"],"H visible"),(i['end'],"I timed out")]):
        x=45+192*j
        box(x,142,178,97,mint if j<4 else amber)
        label(x+13,181,f"{t} ms",22,ink)
        label(x+13,215,k,16,ink)
    label(45,302,"I   /   backend termination unknown    ·    release unknown    ·    hardware idle unknown",18,amber)
    yield "queue-release",finish(p)

    p,label,box=canvas(tag,"What did the whole board consume?",
        "Gross J · 9 offers per arm, failures included · 0–600 ms service, 600–800 ms tail. Candidate withheld.")
    for j,(key,a) in enumerate(data['arms'].items()):
        m=a['meter']
        y=147+110*j
        label(36,y+12,["Baseline","Candidate"][j])
        for left,length,text,col in [(0,m['service'],'service',blue),(m['service'],m['tail'],'tail',mint)]:
            box(164+9*left,y-16,9*length-2,42,col)
            label(174+9*left,y+11,f"{length:g} J {text}",15,ink)
        label(842,y+10,f"{m['whole']:g} J total",18,"white")
        label(164,y+62,f"Power integral {m['full']:g} J   /   gap {m['gap']} ms   /   combined residual {m['residuals'][1]:.2%}",17,amber if m['reasons'] else muted)
    yield "queue-meter",finish(p)


def prefix_cache():
    parts, label, box = canvas(
        "EP19    /    PROPOSED EXPERIMENT",
        "Same instructions, different invoices",
        "Count the first fill. Check the new answer, the wait for other requests and the energy of the whole batch.",
    )
    for x, heading in [(224, "Shared instructions"), (568, "New input"), (814, "Fresh answer")]:
        label(x, 126, heading, 16, muted)
    for i, (action, item, amount, color) in enumerate([
        ("Process rules", "Invoice A", "$120", blue),
        ("Process rules again", "Invoice B", "$85", blue),
        ("Reuse cached state", "Invoice B", "$85", mint),
    ]):
        y = 141 + i * 69
        label(36, y + 32, ["First request", "Without reuse", "With reuse"][i], 19, "white")
        for x, width, value, shade in [
            (224, 291, action, color), (568, 193, item, amber), (814, 190, amount, "white")
        ]:
            box(x, y, width, 48, "#203653")
            box(x, y, 5, 48, shade)
            label(x + 18, y + 31, value, 19, shade)
        for x in (528, 774):
            label(x, y + 32, "→", 23, muted)
    return finish(parts)


def paired_answers():
    """Illustrative outcomes only. Each column is the same task in both rows."""
    rows = ((True, True, False, True, True), (True, False, True, True, True))
    parts, label, box = canvas(
        "ENERGYEVAL    /    SYNTHETIC EXAMPLE",
        "Same score. Which answers changed?",
        "One answer regressed and another improved. Check each change before comparing speed or energy.",
    )
    for col, (old, new) in enumerate(zip(*rows)):
        x = 185 + col * 135
        label(x + 25, 132, f"Task {col + 1}", 18)
        for j, correct in enumerate((old, new)):
            y = 150 + j * 68
            box(x, y, 119, 54, "#144747" if correct else "#563222")
            label(x + 25, y + 34, "Correct" if correct else "Wrong", 18,
                  mint if correct else amber)
        change = "Same" if old == new else "Improved" if new else "Regressed"
        shade = muted if old == new else mint if new else amber
        label(x + (34 if old == new else 13), 311, change, 17, shade)
    label(876, 132, "Correct", 18)
    for j, row in enumerate(rows):
        y = 185 + j * 68
        label(36, y, ("Baseline", "Candidate")[j], 21, "white")
        label(874, y, f"{sum(row)} / {len(row)}", 25, "white")
    return finish(parts)


def latency_mix():
    from statistics import median

    parts, label, box = canvas(
        "SYNTHETIC EXAMPLE    /    10 REQUESTS PER SERVICE",
        "The median falls while the slowest replies get slower",
        "Each bar is one request. Both rows use the same scale. At a 100 ms deadline, A meets 10 of 10 and B meets 6 of 10.",
    )
    for row, (name, times) in enumerate((("A", [80] * 10), ("B", [5] * 6 + [120] * 4))):
        y = 122 + 122 * row
        label(36, y + 35, name, 24, "white")
        for i, latency in enumerate(times):
            x = 92 + i * 66
            box(x, y + 60 - latency / 2, 52, latency / 2, mint if latency <= 100 else amber)
            label(x + 5, y + 84, latency, 16)
        label(790, y + 24, f"Median  {median(times):g} ms", 20, "white")
        label(790, y + 55, f"Max       {max(times)} ms", 18)
    return finish(parts)


def deadline_comparison():
    """Illustrate the 500 ms fixture in tools/useful_work_demo.py."""
    rows = (("A", 120, 12), ("B", 96, 9))
    parts, label, box = canvas(
        "ENERGYEVAL     /     SYNTHETIC EXAMPLE     ·     500 ms DEADLINE",
        "Which service uses less energy per timely answer?",
        "Every answer is correct. A delivers all 12 on time. B spends less energy but misses three deadlines.",
    )
    for x, title in ((36, "Service"), (186, "Energy"), (356, "12 replies in arrival order"), (789, "J per timely answer")):
        label(x, 136, title, 19)
    for i, (name, joules, count) in enumerate(rows):
        y = 159 + 82 * i
        box(30, y, 980, 68, "#1b304a")
        label(64, y + 44, name, 29, "white")
        label(186, y + 44, f"{joules} J", 26, "white")
        for j in range(12):
            x = 356 + j * 31
            if j < count:
                box(x, y + 15, 23, 38, mint)
            else:
                box(x, y + 15, 23, 38, amber)
                parts.append(f'<path d="M{x+4} {y+47} l15 -26" stroke="{ink}" stroke-width="3"/>')
        label(834, y + 45, f"{joules / count:.2f}", 31, mint if i == 0 else "white")
    label(356, 338, "Solid = on time", 17, mint)
    label(535, 338, "Slashed = late", 17, amber)
    return finish(parts)


def memory_figures():
    parts, label, box = canvas(
        "MEMORY INTELLIGENCE   /   CONCEPTUAL ARCHITECTURE",
        "Where can a second trip be avoided?",
        "The path varies by device. A local hit can avoid an external read. Only a meter can tell us what happened to energy.",
    )
    box(300, 111, 704, 224, "#182c45")
    label(322, 139, "ACCELERATOR", 15, blue)
    for x, w, header, detail, color in [
        (36, 184, "Host or peer", "Source data", muted),
        (322, 192, "Device memory", "HBM or GDDR", blue),
        (586, 184, "On-chip storage", "Cache or SRAM", mint),
        (842, 140, "Compute", "Operations", mint),
    ]:
        box(x, 170, w, 92, "#203653")
        box(x, 170, w, 4, color)
        label(x + 12, 207, header, 19, "white")
        label(x + 12, 239, detail, 16, color)
    for x, end in [(220, 322), (514, 586), (770, 842)]:
        parts.append(
            f'<path d="M{x} 216H{end - 6}m-9 -7 9 7 -9 7" stroke="{blue}" stroke-width="3" fill="none"/>'
        )
    label(246, 201, "Link", 15)
    parts.append(
        f'<path d="M912 262V307H678V270l-7 9m7 -9 7 9" stroke="{mint}" stroke-width="3" fill="none"/>'
    )
    label(734, 296, "Local reuse", 17, mint)
    yield "memory-path", finish(parts)

    parts, label, box = canvas(
        "EP42   /   ILLUSTRATIVE EXAMPLE",
        "Same memory footprint, different traffic",
        "Each arrow represents one full read across the same interface in an equal time window. No energy is inferred.",
    )
    for i, (title, count, color) in enumerate([
        ("One read", 1, mint), ("Repeated reads", 4, amber)
    ]):
        x = 36 + 496 * i
        box(x, 110, 472, 222, "#203653")
        label(x + 22, 150, title, 24, color)
        label(x + 22, 183, "Memory holds one block", 18, "white")
        box(x + 24, 209, 80, 96, "#14273f")
        box(x + 37, 223, 54, 68, blue)
        label(x + 56, 266, "A", 24, ink)
        for j in range(count):
            y = 257 + 22 * j - 11 * (count - 1)
            parts.append(
                f'<path d="M{x + 113} {y}h148m-9 -6 9 6 -9 6" stroke="{color}" stroke-width="3" fill="none"/>'
            )
        label(x + 282, 249, f"{count} × block size", 21, color)
        label(x + 282, 278, "Bytes read", 17)
    yield "memory-traffic", finish(parts)


def coverage():
    """Plot published aggregate counts only. The underlying traces stay private."""
    import re

    lines = (DOC / "research-progress.md").read_text(encoding="utf8").splitlines()
    row, = (line.split("|")[1] for line in lines if line.startswith("| `burst_coverage`"))
    match = re.search(
        r"(\d+) repeats, (\d+) numeric targets per group per repeat. "
        r"Serial and selective timely counts on controls (\d+) and (\d+), reserved (\d+) and (\d+)\.",
        row,
    )
    if not match:
        raise ValueError("Review the burst coverage ledger entry")
    repeats, targets, a, b, c, d = map(int, match.groups())
    total = repeats * targets
    if not total or not (a < b <= total and c == d == 0):
        raise ValueError("Review the chart conclusion against the ledger")
    parts, label, box = canvas(
        "A100    /    TIMELY CORRECT NUMBERS    /    SINGLE DEVICE",
        "All of the extra answers came from controls",
        f"Each group repeats {targets} answerable records {repeats} times. Required reviews are excluded from the denominator.",
    )
    for col, (heading, counts) in enumerate([
        ("Designed controls", (a, b)), ("Reserved requests", (c, d))
    ]):
        x = 36 + col * 502
        box(x, 108, 466, 222, "#203653")
        label(x + 22, 145, heading, 22, "white")
        for j, (name, value, color) in enumerate(zip(("Serial", "Selective"), counts, (blue, mint))):
            y = 188 + 76 * j
            label(x + 22, y, name, 19)
            label(x + 339, y, f"{value} / {total}", 21, "white")
            box(x + 22, y + 13, 422, 16, "#455f7a")
            if value:
                box(x + 22, y + 13, round(422 * value / total, 2), 16, color)
    return finish(parts)


def paired_energy():
    """Read rounded paired reductions from the public results table."""
    import re
    from statistics import mean

    source = (DOC / "research-progress.md").read_text(encoding="utf8")
    rows = re.findall(
        r"^\| P(\d+) \| (Serial|Selective) \| (\d+\.\d{3})% \| (\d+\.\d{3})% \|$",
        source, re.M,
    )
    if [r[0] for r in rows] != list("12345678") or sum(r[1] == "Serial" for r in rows) != 4:
        raise ValueError("Check EP87 pair order and balance")
    series = [[float(r[i]) for r in rows] for i in (2, 3)]
    means = [f"{mean(values):.2f}%" for values in series]
    ledger, = (s for s in source.splitlines() if s.startswith("| `burst_coverage`"))
    if " and ".join(means) not in ledger or any(not 0 < v <= 10 for vs in series for v in vs):
        raise ValueError("Review EP87 chart scale, means and conclusion")
    parts, label, box = canvas(
        "INFERENCE    /    A100    /    QWEN3-4B    /    BOARD ENERGY SAVED VS SERIAL",
        "Selective serving used less energy in all eight pairs",
        "Same 16 requests repeated on one GPU. All extra correct answers came from controls. Host energy excluded.",
    )
    for tick in range(0, 11, 2):
        y = 302 - tick * 19
        label(30, y + 5, f"{tick}%", 15)
        parts.append(f'<path d="M73 {y}H747" stroke="#38516c"/>')
    box(769, 108, 237, 224, "#1c304b")
    label(791, 138, "MEAN REDUCTION", 15)
    for i, (values, color, name) in enumerate(zip(series, (mint, amber), ("● Energy counter", "◆ Integrated power"))):
        label(790, 184 + 87 * i, means[i], 35, color)
        label(791, 209 + 87 * i, name, 17)
        points = [(115 + j * 84, 302 - 19 * v) for j, v in enumerate(values)]
        coords = " ".join(f"{x},{y:.2f}" for x, y in points)
        parts.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="3"/>')
        for j, (x, y) in enumerate(points):
            title = f"<title>P{j+1} · {name} · {values[j]:.3f}%</title>"
            if i:
                parts.append(f'<path d="M{x} {y-7:.2f}l7 7 -7 7 -7 -7Z" fill="{color}">{title}</path>')
            else:
                parts.append(f'<circle cx="{x}" cy="{y:.2f}" r="5" fill="{color}">{title}</circle>')
                label(x - 11, 327, f"P{j+1}", 16)
    return finish(parts)


def study_charts():
    from statistics import median

    source = (DOC / "research-progress.md").read_text(encoding="utf8")

    def table(header, n):
        lines = source.split(header, 1)[1].splitlines()[2:]
        rows = [[c.strip() for c in line.strip("|").split("|")]
                for line in lines[:n]]
        if len(rows) != n or lines[n]:
            raise ValueError(header)
        return rows

    parts, label, box = canvas(
        "INFERENCE    /    QWEN3-4B    /    3,680 REQUESTS    /    2 SECOND DEADLINE",
        "All 92 late requests clustered in 7 of 230 windows",
        "One tile = 16 requests. Read each run from left to right. Workloads varied across runs. Timing only.",
    )
    for x, color, key in [(36, blue, "Serial · on time"), (245, mint, "Four in flight · on time"),
                          (528, amber, "Four in flight · misses")]:
        box(x, 103, 15, 15, color)
        label(x + 23, 116, key, 16)
    label(915, 116, "Late", 16)
    cells = []
    for i, (name, windows, late) in enumerate(table("| Allocation | Service windows in order", 7)):
        y = 139 + 29 * i
        label(36, y + 15, name, 16)
        label(919, y + 15, late, 17, amber if int(late) else muted)
        tokens = windows.split()
        if len(tokens) > 48 or sum(int(t) for t in tokens if t.isdigit()) != int(late):
            raise ValueError(name)
        for j, t in enumerate(tokens):
            box(201 + 14.5 * j, y, 12, 19, {"S": blue, "F": mint}.get(t, amber))
        cells.extend(tokens)
    if (len(cells), cells.count("S"), cells.count("F"), sum(int(t) for t in cells if t.isdigit())) != (230, 105, 118, 92):
        raise ValueError("Review window counts")
    yield "figures/inference-windows", finish(parts)

    rows = table("| Window | Service | Recovery | Combined |", 20)
    data = [[float(v) for v in row[1:]] for row in rows]
    if (any(a >= 0 or b <= 0 or max(abs(a), abs(b), abs(c)) > 150 for a, b, c in data)
            or abs(median(abs(c) for a, b, c in data) - 6.53) > .01):
        raise ValueError("Review phase differences")
    parts, label, box = canvas(
        "RTX 5090    /    INTEGRATED POWER MINUS BOARD COUNTER    /    JOULES",
        "The gap reversed during recovery in all 20 windows",
        "Each point compares two readings for one interval. The opposing gaps largely cancel. No savings claim.",
    )
    for tick in (150, 75, 0, -75, -150):
        y = 219 - tick * .67
        label(29, y + 5, str(tick), 15)
        parts.append(f'<path d="M75 {y}H790" stroke="#425671"/>')
    for i, (name, color) in enumerate([("Service", blue), ("Recovery", amber), ("Combined", mint)]):
        points = [(90 + j * 36, 219 - row[i] * .67) for j, row in enumerate(data)]
        coords = " ".join(f"{x},{y:.2f}" for x, y in points)
        parts.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="3"/>')
        for j, (x, y) in enumerate(points):
            parts.append(f'<circle cx="{x}" cy="{y:.2f}" r="4" fill="{color}"/>')
            if not i and (j == 0 or j % 5 == 4):
                label(x - 12, 343, rows[j][0], 14)
        label(804, points[-1][1] + 5, name, 18, color)
    yield "figures/phase-offset", finish(parts)

    parts, label, box = canvas(
        "CPU INFERENCE    /    20 CHALLENGE DOCUMENTS    /    12 NUMERIC TARGETS",
        "20 fallback calls added no verified answers",
        "Eight documents required review. The two checked paths found the same four numbers. No energy measured.",
    )
    for x, name in [(236, "Correct numbers"), (612, "On time"), (770, "Wrong"), (909, "Calls")]:
        label(x, 126, name, 16)
    records = table("| Method | Model calls | Correct numbers", 4)
    for i, (name, calls, correct, timely, wrong, reviews) in enumerate(records):
        y = 151 + i * 50
        label(36, y + 16, name, 18, "white")
        if int(correct) + int(wrong) + int(reviews) != 20 or int(timely) > int(correct):
            raise ValueError(name)
        for j in range(12):
            box(236 + j * 26, y, 22, 21, blue if j < int(correct) else "#304461")
        label(560, y + 17, correct, 19, blue)
        label(632, y + 17, timely, 19, mint if int(timely) else muted)
        label(789, y + 17, wrong, 19, amber if int(wrong) else muted)
        label(918, y + 17, calls, 19)
    if records[2][1:4] != ["20", "4", "0"] or records[3][1:4] != ["0", "4", "4"]:
        raise ValueError("Review fallback conclusion")
    yield "figures/fallback-value", finish(parts)


def power_and_dispatch():
    data = (DOC / "research-progress.md").read_text(encoding="utf8")
    lines = data.split("~~~text\nEP87 mean watts", 1)[1].splitlines()[1:3]
    parts, label, box = canvas(
        "A100    /    QWEN3-4B    /    MEAN BOARD POWER    /    8 RUNS PER POLICY",
        "Similar peaks, earlier drop with selective serving",
        "Time from burst start in seconds. Each point averages a 100 ms interval. This view omits startup and shutdown.",
    )
    box(241, 112, 152, 192, "#203653")
    for tick in (0, 50, 100, 150, 200):
        y = 304 - .96 * tick
        label(21, y + 5, f"{tick} W", 14)
        parts.append(f'<path d="M89 {y}H1001" stroke="#425671"/>')
    for sec in range(-1, 6):
        x = 241 + 152 * sec
        label(x - 6, 330, str(sec), 16)
        if sec == 0:
            parts.append(f'<path d="M{x} 112V304" stroke="{muted}" stroke-dasharray="4 4"/>')
            label(x - 117, 141, "Burst starts →", 15)
    for i, (name, color) in enumerate([("Serial", amber), ("Selective", mint)]):
        tag, *values = lines[i].split()
        watts = list(map(float, values))
        if tag != name or len(watts) != 60 or not all(0 <= w <= 200 for w in watts):
            raise ValueError("Check EP87 power series")
        coords = " ".join(f"{96.6 + j * 15.2:.1f},{304 - .96 * w:.2f}" for j, w in enumerate(watts))
        dash = ' stroke-dasharray="7 4"' if i else ""
        parts.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="3.5"{dash}/>')
        y = 142 + 34 * i
        parts.append(f'<path d="M658 {y}h38" stroke="{color}" stroke-width="4"{dash}/>')
        label(709, y + 5, f"{name}   /   {max(watts):.1f} W peak", 17, color)
    yield "figures/burst-power", finish(parts)

    roadmap = (DOC / "research-roadmap.md").read_text(encoding="utf8")
    table = roadmap.split("| Dispatch policy | Correct and timely out of 128 |", 1)[1]
    rows = [line.strip("|").split("|") for line in table.splitlines()[2:6]]
    parts, label, box = canvas(
        "A100    /    EP52    /    8 WINDOWS PER POLICY    /    128 REQUESTS EACH",
        "Always allowing four in flight cost 28 timely answers",
        "Board energy includes five seconds of recovery per window. One device, shared run history. Startup excluded.",
    )
    label(36, 125, "Dispatch policy", 16)
    label(368, 125, "Correct within deadline", 16)
    label(701, 125, "Board J per timely correct answer", 16)
    counts = []
    for i, (name, n, energy) in enumerate(rows):
        y = 150 + 49 * i
        counts.append(int(n))
        label(36, y + 16, name.strip(), 17, "white")
        box(368, y, 210, 19, "#304461")
        box(368, y, int(n) * 210 / 128, 19, mint)
        label(591, y + 16, str(int(n)), 17, mint)
        box(701, y, float(energy) * 2, 19, amber)
        label(927, y + 16, energy.strip(), 17, amber)
    if counts != [128, 128, 128, 100]:
        raise ValueError("Revisit EP52 headline")
    yield "figures/dispatch-outcomes", finish(parts)


def meter_checks():
    source = (DOC / "research-progress.md").read_text(encoding="utf8")

    def rows(header, count):
        body = source.split(header, 1)[1].splitlines()[2:]
        if body[count] or len(body[:count]) != count:
            raise ValueError(header)
        for line in body[:count]:
            yield [cell.strip() for cell in line.strip("|").split("|")]

    parts, label, box = canvas(
        "INFERENCE    /    FOUR GPU TYPES    /    SIX GROUPS OF SERVICE WINDOWS",
        "How often did the energy gap change sign?",
        "One row per study and device. A sign change says nothing about the size of the gap. Workloads differ.",
    )
    label(36, 120, "Study and GPU", 16)
    label(300, 120, "Median service", 16)
    label(477, 120, "Opposite signs in service and recovery", 16)
    for i, (name, duration, hits, total) in enumerate(rows("| Study and device | Median service (s)", 6)):
        rate = int(hits) / int(total)
        if not 0 < rate <= 1:
            raise ValueError(name)
        y = 136 + 34 * i
        label(36, y + 15, name, 17, "white")
        label(313, y + 15, duration + " s", 17)
        box(477, y, 352, 17, "#304461")
        box(477, y, round(352 * rate, 2), 17, blue)
        label(852, y + 15, f"{hits} / {total}   ({rate:.0%})", 17, blue)
    yield "figures/phase-cohorts", finish(parts)

    parts, label, box = canvas(
        "RTX 5090    /    MEMORY PULSES    /    METER CHECKS PASSED",
        "The total passed even when both phases failed",
        "The last row repeats the held-out half of the 600 ms trials. Onboard agreement cannot establish accuracy.",
    )
    label(36, 122, "Load duration", 16)
    for col, name in enumerate(("During load", "Following 5 s", "Combined")):
        label(265 + col * 255, 122, name, 16)
    data = list(rows("| Load | During | Following 5 s | Combined | Trials |", 5))
    if data[-1][1:] != ["0", "0", "6", "6"]:
        raise ValueError("Review held-out comparison")
    for i, (name, *values, total) in enumerate(data):
        y = 142 + 39 * i + (9 if i == 4 else 0)
        if i == 4:
            box(23, y - 11, 992, 42, "#203653")
        label(36, y + 15, name, 17, "white")
        for col, value in enumerate(values):
            n, count = int(value), int(total)
            if not 0 <= n <= count <= 12:
                raise ValueError(name)
            x = 265 + col * 255
            for j in range(count):
                box(x + 13 * j, y, 10, 18, mint if j < n else "#465972")
            label(x + 164, y + 15, f"{n}/{count}", 17, mint if n else amber)
    yield "figures/pulse-checks", finish(parts)


def monitoring_figures():
    source = (DOC / "research-progress.md").read_text(encoding="utf8")

    def table(header):
        lines = source.split(header, 1)[1].split("\n\n", 1)[0].splitlines()[2:]
        return [[c.strip() for c in line.strip("|").split("|")] for line in lines]

    parts, label, box = canvas(
        "RTX 5090    /    QWEN3-4B    /    ONE TILE PER 20 MS POWER SLOT",
        "Separate collection kept all scheduled power readings",
        "Amber = skipped. Each row starts at its own first tick. All three modes delivered 180 timely correct answers out of 216.",
    )
    rows = table("| Block | Inline slots |")
    for col, (title, color) in enumerate([("Inline", blue), ("Separate", mint)]):
        left = 71 + col * 475
        n = sum(int(row[1 + 2 * col]) for row in rows)
        lost = sum(int(row[2 + 2 * col]) for row in rows)
        if len(rows) != 6 or (n, lost) != [(214, 24), (212, 0)][col]:
            raise ValueError("Review the recorded power grids")
        label(left, 126, f"{title}   /   {lost} of {n} skipped", 19, color)
        for i, row in enumerate(rows):
            y = 146 + i * 33
            if not col:
                label(25, y + 15, f"B{row[0]}", 15)
            marks = range(1, int(row[1]), 10) if not col else ()
            if len(marks) != int(row[2 + 2 * col]):
                raise ValueError("Review skipped positions")
            for j in range(int(row[1 + 2 * col])):
                box(left + j * 11.5, y, 9.5, 20, amber if j in marks else color)
    yield "figures/monitor-grid", finish(parts)

    parts, label, box = canvas(
        "RTX 5090    /    DRIVER CALL TIMING    /    CONTROLLED MEMORY WRITES",
        "Two PCIe queries took the sampler past two ticks",
        "One tick every 20 ms. Each condition had 5,950 scheduled reads. A late start can still catch up before a skip.",
    )
    rows = table("| Calls in the sampling thread |")
    label(36, 124, "Query group", 16)
    label(302, 124, "Median duration", 16)
    label(914, 124, "Skips", 16)
    for tick in (20, 40):
        x = 302 + 11 * tick
        label(x - 22, 124, f"{tick} ms", 15)
        parts.append(f'<path d="M{x} 132V341" stroke="{muted}" stroke-dasharray="3 4"/>')
    for i, (name, duration, missed) in enumerate(rows):
        y = 149 + i * 42
        color = amber if int(missed) else blue
        label(36, y + 15, name, 17, "white")
        box(302, y, round(float(duration) * 11, 4), 18, color)
        label(783, y + 15, f"{duration} ms", 16, color)
        label(923, y + 15, missed, 17, color)
    yield "figures/monitor-cost", finish(parts)


def decision_checks():
    """Render two disjoint groups from the published EP107 outcome table."""
    header = "| Outcome across the same 18 documents | Rules | Model | Agreement |"
    source = (DOC / "research-progress.md").read_text(encoding="utf8")
    body = source.split(header, 1)[1].split("\n\n", 1)[0].splitlines()[2:]
    counts = {}
    for line in body:
        key, *fields = [s.strip() for s in line.strip("|").split("|")]
        values = [int(s) for s in fields]
        if len(values) != 3 or min(values) < 0:
            raise ValueError(line)
        counts[key] = values

    navy, muted, green = "#122e45", "#435e73", "#006e60"
    late, review, wrong, invalid = "#925300", "#335b9b", "#a2364c", "#596274"
    panels = [
        ("answer-check", 11, "Which answers made the deadline?", [
            ("Correct numbers on time", "correct on time", green),
            ("Correct numbers late", "correct late", late),
            ("Answerable cases sent to review", "referred", review),
            ("Wrong numbers on answerable cases", "wrong", wrong),
            ("Invalid outputs on answerable cases", "invalid", invalid),
        ]),
        ("review-check", 7, "Who caught the need for review?", [
            ("Required reviews recognized", "referred", green),
            ("Numbers given despite a required review", "wrong", wrong),
        ]),
    ]
    for name, total, title, groups in panels:
        labels = ("Rules", "Model", "Agreement")
        rows = []
        for i, label in enumerate(labels):
            items = [(counts[k][i], text, color) for k, text, color in groups if counts[k][i]]
            if sum(n for n, _, _ in items) != total:
                raise ValueError(label + " outcome total")
            rows.append((label, items))
        desc = ". ".join(label + " — " + ", ".join(f"{n} {t}" for n, t, _ in items)
                         for label, items in rows)
        parts = [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 430" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>',
            '<rect width="760" height="430" rx="18" fill="#f1f6fa"/>',
            '<g font-family="DejaVu Sans, sans-serif">',
        ]

        def label_at(x, y, text, size, color=navy, weight=400, anchor="start"):
            parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                         f'text-anchor="{anchor}" fill="{color}">{escape(text)}</text>')

        label_at(28, 37, "EP107   /   CPU INFERENCE   /   QWEN3-4B", 17, muted, 700)
        label_at(28, 78, title, 32, navy, 700)
        subtitle = ("11 numerical questions  ·  5-second deadline" if total == 11
                    else "7 cases required review  ·  Decision quality only")
        label_at(28, 112, subtitle, 22, muted)
        for j, (label, items) in enumerate(rows):
            y = 133 + j * 87
            parts.append(f'<rect x="19" y="{y}" width="722" height="79" rx="10" fill="white"/>')
            label_at(32, y + 47, label, 22, navy, 700)
            k = 0
            step = 544 // total
            for n, text, color in items:
                for _ in range(n):
                    x = 183 + k * step
                    parts.append(f'<rect x="{x}" y="{y+11}" width="{step-5}" height="26" rx="5" fill="{color}"/>')
                    k += 1
            label_at(183, y + 65, " · ".join(f"{n} {t}" for n, t, _ in items), 21, navy)
        label_at(28, 416, "One tile per document, grouped by outcome within each row.", 17, muted)
        parts.append("</g></svg>")
        yield "figures/" + name, "\n".join(parts) + "\n"


def outcome_charts():
    """Plot fractions within each row. Read all counts from the public tables."""
    source = (DOC / "research-progress.md").read_text(encoding="utf8")
    navy, slate = "#122e45", "#435e73"
    green, blue, red = "#006e60", "#365c99", "#a2364c"
    panels = [
        ("confirmation", "LAPTOP CPU   /   SYNTHETIC DOCUMENTS",
         "Did a second check prevent errors?",
         "| Method | Decisions | Correct within 5 s | Review | Unsafe number | Model calls |",
         ("Rules", "Rules with Qwen"),
         (("correct on time", green), ("to review", blue), ("unsafe", red)),
         "Same documents in two orders. Each bar shows all decisions."),
        ("recovery-shift", "GYM   /   SIMULATED RECOVERY",
         "What happened without spare memory?",
         "| Recovery policy | Scenarios | Passed | Duplicate effect | Unfinished |",
         ("Learned, development", "Learned, held out", "Repair rule, held out"),
         (("passed", green), ("duplicate effects", red), ("unfinished", blue)),
         "Only the held-out families lacked spare memory."),
    ]
    for name, tag, title, header, methods, keys, note in panels:
        if source.count(header) != 1:
            raise ValueError("Missing or repeated header " + header)
        lines = source.split(header)[1].split("\n\n", 1)[0].splitlines()[2:]
        rows = []
        descriptions = []
        cpu = name == "confirmation"
        for line in lines:
            label, *fields = [s.strip() for s in line.strip("|").split("|")]
            numbers = [int(s) for s in fields]
            total, *values = numbers
            if len(values) != 3 + int(cpu) or total <= 0 or min(values) < 0:
                raise ValueError(line)
            detail = f"{values.pop()} model calls" if cpu else f"{values[0]} / {total} passed"
            if sum(values) != total:
                raise ValueError("Outcomes must partition the total " + label)
            counts = "  ·  ".join(f"{n} {k}" for n, (k, _) in zip(values, keys) if n)
            descriptions.append(f"{label} — {detail}. {counts}.")
            rows.append((label, total, values, detail, counts))
        if tuple(row[0] for row in rows) != methods or rows[-1][1] != rows[-2][1]:
            raise ValueError("Expected matched comparison for " + name)

        h = 154 + 126 * len(rows)
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {h}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(" ".join(descriptions))}</desc>',
            f'<rect width="760" height="{h}" rx="18" fill="#f1f6fa"/>',
            '<g font-family="DejaVu Sans, sans-serif">',
        ]

        def label_at(x, y, text, size, color=navy, weight=400, anchor="start"):
            parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                         f'text-anchor="{anchor}" fill="{color}">{escape(text)}</text>')

        label_at(28, 36, tag, 17, slate, 700)
        label_at(28, 79, title, 30, navy, 700)
        for i, (label, total, values, detail, counts) in enumerate(rows):
            y = 101 + i * 126
            parts.append(f'<rect x="18" y="{y}" width="724" height="116" rx="10" fill="white"/>')
            label_at(34, y + 32, label, 22, navy, 700)
            label_at(726, y + 32, detail, 21, slate, 700, "end")
            used = 0
            for value, (_, color) in zip(values, keys):
                if value:
                    x = 34 + 692 * used / total
                    w = 692 * value / total
                    parts.append(f'<rect x="{x:.3f}" y="{y+46}" width="{w:.3f}" height="26" fill="{color}"/>')
                    used += value
            label_at(34, y + 101, counts, 20)
        label_at(28, h - 19, note, 18, slate)
        parts.append("</g></svg>")
        yield "figures/" + name, "\n".join(parts) + "\n"


def agent_wait_rows(source):
    """Read the two public comparisons separately. Counts use different denominators."""
    from math import isfinite

    header = ("| Run | Pairs | Requests each | Poll CPU ms | Wait CPU ms | "
              "Poll late | Wait late | Wait used less CPU |")
    if source.count(header) != 1:
        raise ValueError("Missing or duplicate wait study")
    lines = source.split(header)[1].split("\n\n", 1)[0].splitlines()[2:]
    rows = []
    for name, line in zip(("Main", "Repeat"), lines, strict=True):
        run, n, total, a, b, p, w, wins = (s.strip() for s in line.strip("|").split("|"))
        n, total, p, w, wins = map(int, (n, total, p, w, wins))
        a, b = float(a), float(b)
        if (run != name or n <= 0 or total != 24 * n or not 0 <= wins <= n
                or not 0 <= min(p, w) <= max(p, w) <= total
                or not all(isfinite(t) and t > 0 for t in (a, b))):
            raise ValueError("Invalid wait comparison for " + name)
        if b >= a or (p <= w if name == "Main" else p >= w):
            raise ValueError("Review CPU and deadline claims before plotting")
        rows.append((name, n, total, a, b, p, w, wins))
    return rows


def edge_tables(source):
    """Validate the published receipt, reuse and planning comparisons separately."""
    from math import isfinite

    def read(header, names):
        if source.count(header) != 1:
            raise ValueError("Missing or duplicate study " + header)
        lines = source.split(header)[1].split("\n\n", 1)[0].splitlines()[2:]
        for expected, line in zip(names, lines, strict=True):
            name, *cells = (s.strip() for s in line.strip("|").split("|"))
            if name != expected:
                raise ValueError("Unexpected row, expected " + expected)
            yield [name, *cells]

    receipt = []
    timing = ("| Input tokens | Pairs | Earlier | Later | FIFO median ms | "
              "New median ms | FIFO p95 ms | New p95 ms |")
    lengths = ("128", "512", "2048", "4096", "8192", "All")
    for name, count, early, late, *times in read(timing, lengths):
        n, e, l = map(int, (count, early, late))
        a, b, c, d = map(float, times)
        if (n <= 0 or min(e, l) < 0 or e + l != n or not 0 < a <= c
                or not 0 < b <= d or not all(map(isfinite, (c, d)))):
            raise ValueError("Invalid receipt comparison for " + name)
        receipt.append((name, n, e, l, a, b, c, d))
    total = receipt[-1]
    if (total[1] != 4 * 6 * 128 or any(
            total[i] != sum(row[i] for row in receipt[:-1]) for i in (1, 2, 3))):
        raise ValueError("Inconsistent request totals")
    if (total[4] <= total[5] or total[6] <= total[7] or receipt[-2][6] >= receipt[-2][7]
            or any((e <= l if int(name) < 2048 else e >= l)
                   for name, n, e, l, *_ in receipt[:-1])):
        raise ValueError("Review the delivery claims")

    cache = []
    budget = ("| KV per worker | Requests | Hits | Prompt tokens processed | "
              "Detailed median ms | Lighter median ms | Correct decisions |")
    for name, count, hits, processed, detailed, light, correct in read(
            budget, ("No retention", "512 KiB", "12 MiB")):
        n, h, t, k = map(int, (count, hits, processed, correct))
        a, b = float(detailed), float(light)
        if (n != 6 * 128 or not 0 <= h <= n or not 0 < k < n or t <= 0
                or not all(isfinite(v) and v > 0 for v in (a, b))):
            raise ValueError("Invalid cache comparison for " + name)
        cache.append((name, n, h, t, a, b, k))
    cold, small, large = cache
    if (not 0 == cold[2] < small[2] < large[2] or not cold[3] > small[3] > large[3]
            or not cold[6] == small[6] == large[6] or cold[3] * 4 != sum(
                int(name) * n for name, n, *_ in receipt[:-1])
            or max(large[4:6]) >= 1 or min(cold[4:6]) <= 1):
        raise ValueError("Review the prompt reuse claims")

    pressure = []
    completion = ("| Prompt tokens | Prompt KV MiB | Trials each | Capped RAM finished | "
                  "Capped file finished | RAM without cap ms | Capped file ms | File correct |")
    for name, *values in read(completion, ("32768", "65536", "131072")):
        size, n, ram, file, a, b, correct = map(int, values)
        if (int(name) != size * 4096 or n != 2 or ram != (n if size <= 12 else 0)
                or file != n or not 0 < a < b or correct != 0):
            raise ValueError("Review the memory limit comparison for " + name)
        pressure.append((int(name), size, n, ram, file, a, b, correct))

    scores = "| Planning rounds | Rule points | Model points | Model minus rule |"
    for name, rule, model, gap in read(scores, ("32", "64", "128")):
        delta = int(gap.replace("−", "-"))
        if int(model) - int(rule) != delta or (delta >= 0 if name == "32" else delta <= 0):
            raise ValueError("Review the ranking at " + name + " rounds")
    return receipt, cache, pressure


def cpu_figures():
    """Read the public CPU tables and check accounting before plotting."""
    from math import isfinite

    source = (DOC / "research-progress.md").read_text(encoding="utf8")
    ink, slate, line = "#102e44", "#405c71", "#d4e2eb"
    blue, mint, indigo, amber = "#235993", "#007769", "#675396", "#ad5006"

    def table(prefix, n, cols):
        if source.count(prefix) != 1:
            raise ValueError(prefix)
        raw = source.split(prefix, 1)[1].split("\n\n", 1)[0].splitlines()[2:]
        rows = []
        for row in raw:
            name, *data = (x.strip() for x in row.strip("|").split("|"))
            values = list(map(float, data))
            if len(data) != cols or not all(isfinite(v) and v >= 0 for v in values):
                raise ValueError(row)
            rows.append((name, *values))
        if len(rows) != n or len(set(r[0] for r in rows)) != n:
            raise ValueError("Unexpected row count or duplicate in " + prefix)
        return rows

    def rect(x, y, w, h, color, radius=0):
        parts.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" '
                     f'rx="{radius}" fill="{color}"/>')

    def label(x, y, text, size=19, color=ink, weight=400, anchor="start"):
        parts.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" '
                     f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(text))}</text>')

    def legend(x, y, color, text):
        rect(x, y - 14, 15, 15, color, 3)
        label(x + 23, y, text, 17, slate, 600)

    def panel(height, tag, title, description):
        parts.clear()
        parts.extend([
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
            '<g font-family="DejaVu Sans, sans-serif">',
        ])
        rect(0, 0, 800, height, "#f1f6fa", 18)
        rect(28, 23, 5, 18, mint, 2)
        label(44, 38, tag, 16, mint, 700)
        label(28, 81, title, 31, ink, 700)

    def finish():
        return "\n".join(parts + ["</g></svg>", ""])

    parts = []
    pairs = table("| Request group | Offered |", 2, 7)
    if [r[0] for r in pairs] != ["Priority", "Other"]:
        raise ValueError("Unknown admission groups")
    for _, n, both, gained, lost, neither, before, after in pairs:
        if (not all(v.is_integer() for v in (n, both, gained, lost, neither, before, after))
                or n != both + gained + lost + neither or before != gained + neither
                or after != lost + neither):
            raise ValueError("Inconsistent admissions")
    gains, losses = (int(sum(r[j] for r in pairs)) for j in (3, 4))
    delta = gains - losses
    if not (pairs[0][3] > pairs[0][4] and pairs[1][3] < pairs[1][4] and delta > 0):
        raise ValueError("Revisit queue tradeoff")
    panel(466, f"GRAVITON4   /   {int(sum(r[1] for r in pairs)):,} PAIRED OFFERS   /   SIMULATION",
          "Who gained a place in the queue?",
          f"{gains} gained admission and {losses} lost it. Net change +{delta}.")
    label(28, 117, "Shuffled order → longest wait first, then priority", 21, slate)
    rect(16, 142, 768, 228, "white", 12)
    label(36, 180, "Requests", 19, ink, 700)
    label(383, 180, "Lost", 19, amber, 700, "end")
    label(417, 180, "Gained", 19, mint, 700)
    label(749, 180, "Net", 19, ink, 700, "end")
    rect(399, 195, 2, 148, line)
    scale = 190 / max(max(r[3], r[4]) for r in pairs)
    for i, (name, _, _, won, lost, *rest) in enumerate(pairs):
        y = 218 + 75*i
        label(36, y + 21, name, 20, ink, 600)
        rect(397 - lost*scale, y, lost*scale, 30, amber, 3)
        rect(403, y, won*scale, 30, mint, 3)
        label(389 - lost*scale, y+21, int(lost), 18, amber, 700, "end")
        label(411 + won*scale, y+21, int(won), 18, mint, 700)
        label(749, y+21, f"{int(won-lost):+}", 21, ink, 700, "end")
    label(28, 410, f"{gains} gained a place. {losses} lost one. Net gain of {delta}.", 23, ink, 700)
    label(28, 444, "Synthetic CPU scheduling · No model or energy measurements", 17, slate)
    yield "figures/admission-tradeoff", finish()

    # A log axis preserves both endpoints without implying a training trajectory.
    import re
    from math import log10
    def pilot_pair(name):
        matches = re.findall(r"^\| " + re.escape(name) + r" \| ([\d.,]+) \| ([\d.,]+) \|$", source, re.M)
        if len(matches) != 1:
            raise ValueError("Missing Fireworks measure")
        return tuple(float(v.replace(",", "")) for v in matches[0])

    before, after = pilot_pair("Mean negative log likelihood, nats per target token")
    if (pilot_pair("Reference answers scored") != (128, 128)
            or pilot_pair("Target tokens scored") != (3184, 3184)
            or not .001 <= after < before <= 1
            or "All 128 reference answers became more probable, including 48 abstentions." not in source):
        raise ValueError("Invalid Fireworks comparison")
    panel(510, "FIREWORKS   /   INKLING 2 SMALL   /   SYNTHETIC REPORTS",
          "How did the reference scores change?",
          f"Loss fell from {before} to {after} nats per target token. All 128 reference "
          "answers became more probable. No answers were generated in this test.")
    label(28, 118, "Loss per target token in nats   ·   Lower is better   ·   Log scale", 19, slate)
    rect(24, 140, 752, 147, "white", 12)
    rect(72, 212, 654, 3, line)
    for i, tick in enumerate(("0.001", "0.01", "0.1", "1")):
        x = 72 + 218*i
        rect(x-1, 207, 2, 17, slate)
        label(x, 256, tick, 18, slate, 500, "middle")
    left, right = (726+218*log10(v) for v in (after, before))
    rect(left, 210, right-left, 6, line)
    for x, v, tag, color, pos, align in (
            (left, after, "After", mint, 50, "start"),
            (right, before, "Before", blue, 750, "end")):
        rect(x-10, 203, 20, 20, color, 10)
        label(pos, 184, f"{tag}   {v}", 23, color, 700, align)
    label(28, 329, "All 128 supplied answers became more probable", 23, ink, 700)
    for i in range(128):
        rect(30 + 13*(i%32), 353 + 14*(i//32), 10, 11, blue if i<80 else mint, 2)
    legend(480, 372, blue, "80 diagnoses")
    legend(480, 402, mint, "48 abstentions")
    label(28, 453, "Each step used the correct preceding tokens.", 20, ink, 600)
    label(28, 485, "Generated accuracy and energy use were not measured.", 19, slate)
    yield "figures/fireworks-pilot", finish()

    changes = table("| Comparison | Switches | Good switches |", 3, 4)
    if ([r[0] for r in changes] != ["Lower total energy", "Per good reply", "Separate ranges"]
            or any(not all(v.is_integer() for v in row[1:]) or row[1] != row[2]+row[3]
                   or row[2]+row[4] != 5592 or row[3] > 4408 for row in changes)):
        raise ValueError("Invalid switch counts")
    panel(455, "OFFLINE SIMULATION   /   10,000 COMPARISONS",
          "Which switches were worth making?",
          "Green counts good switches. Orange counts bad ones. Both use the same scale. "
          "The last column counts good opportunities missed.")
    label(28, 121, "Decision rule", 18, slate, 600)
    legend(240, 121, mint, "Good")
    legend(366, 121, amber, "Bad")
    label(760, 121, "Missed", 18, slate, 600, "end")
    for i, (name, _, good, bad, missed) in enumerate(changes):
        y = 157 + 73*i
        label(28, y+17, name, 18, ink, 600)
        rect(240, y, 400, 22, line, 3)
        rect(240, y, good/25, 22, mint)
        if bad:
            rect(240+good/25, y, bad/25, 22, amber)
        label(240, y+46, f"{int(good):,} good", 17, mint, 600)
        label(366, y+46, f"{int(bad):,} bad", 17, amber, 600)
        label(760, y+17, f"{int(missed):,}", 20, ink, 700, "end")
    label(28, 394, "Fewer errors come at the cost of missed opportunities.", 22, ink, 700)
    label(28, 429, "Meter error is bounded at 5% here. Gray shows decisions to stay put.", 18, slate)
    yield "figures/meter-uncertainty", finish()

    priority = table("| Review priority | Reviews |", 3, 5)
    if ([r[0] for r in priority] != ["File order", "Largest branch", "Expected reach"]
            or any(not all(v.is_integer() for v in row[1:]) or row[1:3] != (64, 143)
                   or row[3] > row[2] or not row[3] <= row[4] <= 256 or row[5] > 32
                   for row in priority)):
        raise ValueError("Invalid priority counts")
    panel(387, "SIMULATION   /   32 FILES   /   TWO PERFECT REVIEWS EACH",
          "Which requests should go first?",
          "Eligible approvals recovered out of 143. Each review reveals the correct local answer.")
    label(28, 119, "Eligible approvals recovered", 20, slate)
    for i, (name, _, eligible, recovered, _, _) in enumerate(priority):
        y = 169 + 56*i
        label(28, y, name, 19, ink, 600)
        rect(218, y-20, 403, 26, line, 4)
        rect(218, y-20, 403*recovered/eligible, 26, mint if i==1 else blue, 4)
        label(770, y, f"{int(recovered)} / {int(eligible)}", 20, ink, 700, "end")
    delta = int(priority[1][3] - priority[0][3])
    label(28, 336, f"Largest branch vs file order    {delta:+d} approvals", 22, ink, 700)
    label(28, 368, "The answer key supplied each review. No power was measured.", 17, slate)
    yield "figures/review-priority", finish()

    early = table("| Study | Visits | Proposal correct |", 2, 5)
    for _, total, proposed, final, agreed, wrong in early:
        if (not all(x.is_integer() for x in (total, proposed, final, agreed, wrong))
                or not agreed or wrong > agreed or final > total or agreed - wrong > proposed
                or wrong > total - proposed):
            raise ValueError("Invalid early review counts")
    agreed, wrong = (int(sum(r[j] for r in early)) for j in (4, 5))
    panel(374, "GRAVITON4   /   OFFLINE REPLAY   /   TWO STUDIES",
          "When four roles agreed, were they right?",
          f"{wrong} of {agreed} proposals with four matching choices were wrong.")
    legend(28, 126, mint, "Correct proposal")
    legend(272, 126, amber, "Incorrect proposal")
    for i, (name, _, _, _, n, errors) in enumerate(early):
        y = 179 + 58*i
        label(28, y, name, 18, ink, 600)
        width = 380 * (n-errors)/n
        rect(163, y-20, width, 25, mint)
        rect(163+width, y-20, 380-width, 25, amber)
        label(770, y, f"{int(errors)} of {int(n)} wrong", 19, ink, 600, "end")
    label(28, 304, f"{wrong} of {agreed} unanimous proposals were wrong.", 23, ink, 700)
    label(28, 342, "Only the first four roles count here. All four used the same model.", 18, slate)
    yield "figures/early-review", finish()

    routes = table("| Run | Pairs | Right twice |", 3, 6)
    for run, n, both, lost, gained, neither, kept in routes:
        if (not all(x.is_integer() for x in (n, both, lost, gained, neither, kept))
                or not n or both + lost + gained + neither != n or kept > n - both):
            raise ValueError("Invalid routing pairs")
    n, both, lost, gained, neither, kept = (int(sum(r[j] for r in routes)) for j in range(1, 7))
    panel(443, f"GRAVITON4   /   {n} PAIRED ROUTES   /   THREE TIMED RUNS",
          "Did the team adapt to a new best route?",
          f"Correct on both visits: {both}. First only: {lost}. Second only: {gained}. "
          f"Neither: {neither}. The optimal route always changed.")
    label(28, 116, "Every pair has a different cheapest eligible route on the second visit.", 19, slate)
    rect(20, 142, 760, 200, "white", 12)
    for i, (name, count, color) in enumerate([
            ("Correct twice", both, mint), ("First only", lost, blue),
            ("Second only", gained, indigo), ("Neither", neither, amber)]):
        y = 179 + 45 * i
        label(38, y, name, 19, ink, 600)
        rect(217, y - 17, 450, 19, line, 3)
        if count:
            rect(217, y - 17, 450 * count / n, 19, color, 3)
        label(753, y, count, 20, ink, 700, "end")
    label(28, 381, f"The team kept the same answer in {kept} of {n} pairs.", 22, ink, 700)
    label(28, 415, "Repeated synthetic cases · Labels and context changed together across runs", 17, slate)
    yield "figures/route-revision", finish()

    votes = table("| Decision | Cases | Proposal correct |", 5, 6)
    for _, n, p, q, won, lost, wrong in votes:
        if (not all(x.is_integer() for x in (n, p, q, won, lost, wrong))
                or q != p + won - lost or lost > p or won > n - p or wrong > n - p - won):
            raise ValueError("Inconsistent review totals")
    n, p, q, won, lost, wrong = (int(sum(r[j] for r in votes)) for j in range(1, 7))
    panel(510, "GRAVITON4   /   QWEN3 0.6B   /   SYNTHETIC DECISIONS",
          "Did a second look change the answer?",
          f"Of {n} decisions, {p} proposals and {q} final answers were correct. "
          f"All seven roles agreed on a wrong answer {wrong} times.")
    for i, (s, value, color) in enumerate([
            ("Correct both times", p - lost, mint), ("Became correct", won, blue),
            ("Became incorrect", lost, amber), ("Incorrect both times", n - p - won, indigo)]):
        x = 28 + i * 188
        rect(x, 105, 178, 86, "#ffffff", 8)
        label(x + 10, 146, value, 32, color, 700)
        label(x + 10, 174, s, 15, slate, 600)
    label(28, 229, "Wrong final answers", 20, ink, 700)
    legend(305, 229, amber, "All seven agreed")
    legend(542, 229, line, "Other incorrect")
    unit = 375 / max(r[1] for r in votes)
    for i, (s, count, _, right, _, _, agreed) in enumerate(votes):
        y = 269 + i * 39
        label(28, y, s, 18, ink, 600)
        rect(235, y - 17, (count - right) * unit, 19, line)
        rect(235, y - 17, agreed * unit, 19, amber)
        label(769, y, f"{int(count-right)} of {int(count)} wrong", 16, slate, 600, "end")
    label(28, 481, "Seven roles shared one model. Agreement is a weak test of correctness.", 18, ink, 600)
    yield "figures/team-review", finish()

    blocks = table("| Start (s) | Span (s) | Guest busy (%) |", 17, 4)
    if sum(r[3] for r in blocks) != 186 or any(float(name) != 30 * i or not 0 < span <= 30 or busy > 100
           or wait > span + .01 or not count.is_integer()
           for i, (name, span, busy, count, wait) in enumerate(blocks)):
        raise ValueError("Invalid time bin")
    panel(482, "ONE ARM GUEST   /   30-SECOND WINDOWS   /   LAST WINDOW TRIMMED",
          "When did the model go quiet?",
          "Guest CPU busy share and normal stops per interval. Shaded intervals overlap a larger request.")
    label(30, 125, "Guest CPU busy share", 18, ink, 700)
    legend(413, 125, "#efdbbe", "Larger request outstanding")
    label(30, 289, "Calls ending normally", 18, ink, 700)
    width = 700 / len(blocks)
    top = max(1, max(r[3] for r in blocks))
    for i, (name, span, busy, count, wait) in enumerate(blocks):
        x = 65 + width * i
        w = width * span / 30
        for y in [145, 309]:
            rect(x, y, w, 105, "#efdbbe" if wait > 0 else "#ffffff")
        rect(x + .15*w, 250 - busy*1.05, w*.7, busy*1.05, mint, 2)
        rect(x + .15*w, 414 - count*85/top, w*.7, count*85/top, blue, 2)
        label(x + w/2, 407 - count*85/top, int(count), 14, ink, 600, "middle")
        if i % 2 == 0:
            label(x, 440, f"{i//2}m", 15, slate, 600, "middle")
    label(56, 158, "100%", 14, slate, 500, "end")
    label(56, 250, "0%", 14, slate, 500, "end")
    label(65, 468, "Elapsed from first call. Guest activity includes other processes.", 16, slate)
    yield "figures/arm-timeline", finish()


    receipt, cache, pressure = edge_tables(source)
    overall, longest = receipt[-1], receipt[-2]
    desc = (f"Queue order then smaller estimated jobs first. Overall median receipt fell "
            f"from {overall[4]:.2f} to {overall[5]:.2f} ms. At 8,192 tokens the 95th "
            f"percentile rose from {longest[6]:,.2f} to {longest[7]:,.2f} ms. ")
    desc += " ".join(f"{int(name):,} tokens, {early:,} earlier and {late:,} later."
                     for name, n, early, late, *_ in receipt[:-1])
    panel(592, f"LOCAL CPU   /   {overall[1]:,} MATCHED PAIRS   /   SYNTHETIC REQUESTS",
          "Who waited longer for the first token?", desc)
    label(28, 118, "Shuffled queue order → least estimated work first", 22, slate)
    for x, heading, color, before, after in (
            (16, "All prompts  ·  Median", mint, *overall[4:6]),
            (406, "8,192 tokens  ·  95th percentile", amber, *longest[6:8])):
        rect(x, 140, 378, 96, "white", 12)
        label(x + 16, 173, heading, 20, ink, 600)
        label(x + 16, 213, f"{before:,.2f} → {after:,.2f} ms", 26, color, 700)

    rect(16, 250, 768, 287, "white", 12)
    label(32, 283, "Tokens", 20, slate, 600)
    label(212, 283, "Earlier", 20, mint, 700, "end")
    label(395, 283, "50%", 18, slate, 600, "middle")
    label(578, 283, "Later", 20, amber, 700)
    label(766, 283, "% later", 20, slate, 600, "end")
    for i, (name, n, early, late, *_) in enumerate(receipt[:-1]):
        y = 300 + 47 * i
        label(32, y + 22, f"{int(name):,}", 23, ink, 600)
        label(212, y + 22, f"{early:,}", 23, mint, 600, "end")
        split = 330 * early / n
        rect(230, y, split, 28, mint)
        rect(230 + split, y, 330 - split, 28, amber)
        rect(229 + split, y, 2, 28, "white")
        for step in range(0, 28, 7):
            rect(394, y + step, 2, 4, "white")
        label(578, y + 22, f"{late:,}", 23, amber, 600)
        label(766, y + 22, f"{late/n:.1%}", 23, ink, 700, "end")
    label(28, 573, f"At 8,192 tokens, {longest[3]} of {longest[1]} first tokens arrived later.", 22, ink, 600)
    yield "figures/first-token-receipt", finish()

    cold, _, large = cache
    saved = 1 - large[3] / cold[3]
    errors = cold[1] - cold[6]
    desc = " ".join(
        f"{name} per worker, {tokens:,} prompt tokens processed, {hits} hits. "
        f"Median to first token inside the worker, {a:.2f} ms with detailed logging "
        f"and {b:.2f} ms with lighter logging."
        for name, _, hits, tokens, a, b, _ in cache)
    desc += f" All settings missed the same {errors} decisions."
    panel(562, f"KV CACHE   /   {cold[1]} SYNTHETIC REQUESTS PER SETTING   /   CPU",
          f"{saved:.1%} fewer prompt tokens processed", desc)
    label(28, 118, "With 12 MiB per worker, the model reused most of the input.", 22, slate)
    rect(16, 142, 768, 193, "white", 12)
    label(32, 176, "Per worker", 20, slate, 600)
    label(220, 176, "Prompt tokens processed", 20, slate, 600)
    label(766, 176, "Cache hits", 20, slate, 600, "end")
    for i, (name, _, hits, tokens, *_) in enumerate(cache):
        y = 193 + 48 * i
        color = mint if i == 2 else blue
        label(32, y + 22, name, 22, ink, 600)
        rect(220, y, 265, 28, "#e4edf4")
        rect(220, y, 265 * tokens / cold[3], 28, color)
        label(622, y + 22, f"{tokens:,}", 22, color, 700, "end")
        label(766, y + 22, f"{hits}", 22, ink, 600, "end")

    rect(16, 350, 768, 150, "white", 12)
    label(32, 385, "Median to first token", 20, slate, 600)
    label(32, 433, "Detailed logging", 22, ink)
    label(32, 478, "Lighter logging", 22, ink)
    for i, (name, _, _, _, a, b, _) in enumerate(cache):
        x = 455 + 155 * i
        color = mint if i == 2 else ink
        label(x, 385, name, 20, slate, 600, "end")
        label(x, 433, f"{a:.2f} ms", 22, color, 700, "end")
        label(x, 478, f"{b:.2f} ms", 22, color, 700, "end")
    label(28, 540, f"The same {errors} errors persisted. Times exclude the queue.", 20, ink, 600)
    yield "figures/prompt-reuse", finish()

    count, ram_done, file_done = (sum(r[j] for r in pressure) for j in (2, 3, 4))
    desc = " ".join(
        f"{length:,} tokens, {size} MiB prompt KV. With 12 MiB extra address space, "
        f"{ram} of {n} finished in RAM and {file} of {n} with a file. Median time through "
        f"token 32 was {a:,} ms in RAM without the added cap and {b:,} ms with the capped file."
        for length, size, n, ram, file, a, b, _ in pressure)
    panel(632, "LONG PROMPTS   /   SINGLE-LAYER MODEL   /   SYNTHETIC CPU TEST",
          "All six runs finished with a file", desc + " All file decisions were wrong.")
    label(28, 118, "With 12 MiB of extra virtual address space per process", 22, slate)
    rect(16, 140, 768, 166, "white", 12)
    label(32, 175, "Runs finished", 21, ink, 700)
    for i, (length, size, n, ram, file, *_) in enumerate(pressure):
        x = 354 + 160 * i
        label(x, 175, f"{length//1024}K tokens", 20, slate, 600, "middle")
        for j, value in enumerate((ram, file)):
            color = mint if value == n else amber
            y = 192 + j * 51
            rect(x - 65, y, 130, 39, "#dcf3ef" if value == n else "#fbe9db", 6)
            label(x, y + 27, f"{value} of {n}", 22, color, 700, "middle")
    label(32, 219, f"RAM  ·  {ram_done} of {count}", 22, ink, 600)
    label(32, 270, f"File  ·  {file_done} of {count}", 22, ink, 600)

    rect(16, 320, 768, 249, "white", 12)
    label(32, 355, "Median time to the 32nd output token", 23, ink, 700)
    for x, color, text in ((32, blue, "RAM without the added cap"), (410, amber, "File with the cap")):
        rect(x, 377, 16, 16, color, 2)
        label(x + 25, 392, text, 20, color, 600)
    scale = 450 / max(row[6] for row in pressure)
    for i, (length, size, n, ram, file, a, b, _) in enumerate(pressure):
        y = 408 + 54 * i
        label(32, y + 30, f"{length//1024}K", 23, ink, 600)
        for j, (ms, color) in enumerate(((a, blue), (b, amber))):
            top = y + j * 22
            rect(130, top, ms * scale, 17, color)
            label(145 + ms * scale, top + 16, f"{ms:,} ms", 20, color, 700)
    label(28, 609, "The file matched RAM. All six decisions were wrong.", 21, ink, 600)
    yield "figures/context-limit", finish()

    rows = agent_wait_rows(source)
    desc = " ".join(
        f"{run}, polling then waiting. Mean CPU {a} and {b} ms per group. "
        f"Late replies {p} and {w} of {total} each. Waiting used less CPU in {wins} of {pairs} pairs."
        for run, pairs, total, a, b, p, w, wins in rows)
    panel(568, "SIX AGENTS    /    SYNTHETIC REQUESTS", "Two ways to wait for work", desc)
    label(29, 118, "CPU time fell in both runs. The deadline result changed direction.", 20, slate)
    label(169, 162, "CPU per 24 requests", 18, ink, 700)
    label(456, 162, "Replies over 30 ms", 18, ink, 700)
    cpu_scale = 146 / max(r[3] for r in rows)
    rate_scale = 146 / max(max(r[5], r[6]) / r[2] for r in rows)
    for i, (run, pairs, total, a, b, p, w, wins) in enumerate(rows):
        y = 179 + 170 * i
        rect(16, y, 768, 158, "white", 12)
        label(32, y + 30, run, 19, ink, 700)
        label(169, y + 30, f"{pairs} matched pairs", 17, slate)
        label(456, y + 30, f"{total:,} requests per method", 17, slate)
        for j, (method, color, cpu, late) in enumerate((
                ("Poll · 1 ms", blue, a, p), ("Wait", mint, b, w))):
            top = y + 45 + 36 * j
            label(32, top + 19, method, 19, color, 700)
            rect(169, top, cpu * cpu_scale, 23, color, 3)
            label(428, top + 19, f"{cpu:.1f} ms", 18, ink, 600, "end")
            rect(456, top, late / total * rate_scale, 23, color, 3)
            label(766, top + 19, f"{late} ({late/total:.2%})", 18, ink, 600, "end")
        label(32, y + 139, "Change", 18, slate, 600)
        label(169, y + 139, f"{1-b/a:.2%} less CPU time", 18, mint, 700)
        change = f"{p-w} fewer" if p > w else f"{w-p} more"
        label(456, y + 139, change + " late replies", 18, mint if p > w else amber, 700)
    label(28, 545, "Bars start at zero. The right bars show late rates. No electrical data was available.", 17, slate)
    yield "figures/agent-wait", finish()

    service = table("| Workers | Prepare s |", 4, 5)
    if [r[0] for r in service] != ["One", "Two", "Four", "Adaptive"]:
        raise ValueError("Check worker order")
    for name, prep, worker, verify, elapsed, cpu in service:
        if abs(prep + worker + verify - elapsed) > .002 or min(cpu, elapsed) <= 0:
            raise ValueError("Invalid service totals for " + name)
    one = service[0]
    outside = 100 * (one[1] + one[3]) / one[4]
    parts_desc = ". ".join(f"{r[0]} — {r[4]} s elapsed, {r[5]} CPU s" for r in service)
    panel(486, "EP114   /   01    SERVICE TIME     /     LAPTOP CPU", "Where did the time go?", parts_desc)
    label(28, 119, f"With one worker, preparation and checks took {outside:.1f}% of service time.", 20, slate)
    legend(29, 161, blue, "Prepare")
    legend(170, 161, mint, "Worker phase")
    legend(364, 161, indigo, "Verify")
    rect(16, 181, 768, 248, "white", 12)
    label(31, 211, "Workers", 17, slate, 700)
    label(150, 211, "Elapsed service time", 17, slate, 700)
    label(648, 211, "Elapsed", 17, slate, 700, "end")
    label(766, 211, "CPU time", 17, slate, 700, "end")
    scale = 385 / max(r[4] for r in service)
    for i, (name, prep, worker, verify, elapsed, cpu) in enumerate(service):
        y = 228 + i * 51
        label(31, y + 22, name, 20, ink, 700)
        x = 150
        for t, color in zip((prep, worker, verify), (blue, mint, indigo)):
            rect(x, y, t * scale, 30, color)
            x += t * scale
        label(648, y + 22, f"{elapsed:.2f} s", 20, ink, 600, "end")
        label(766, y + 22, f"{cpu:.2f} s", 20, ink, 600, "end")
    label(29, 464, "Bars share a zero baseline. CPU time adds work across threads.", 18, slate)
    yield "figures/worker-time", finish()

    outcomes = table("| Document family | Correct number |", 8, 4)
    if any(sum(r[1:]) != 512 or r[4] or any(v % 1 for v in r[1:]) for r in outcomes):
        raise ValueError("Revisit the chart for a changed family size or unsafe release")
    correct, needed, extra = (sum(r[k] for r in outcomes) for k in (1, 2, 3))
    panel(590, "EP114   /   02    DECISION QUALITY     /     SYNTHETIC DOCUMENTS",
          "Which cases went to review?",
          ". ".join(f"{n} — {a:g} correct numbers, {b:g} required reviews, {c:g} extra reviews"
                    for n, a, b, c, _ in outcomes))
    label(28, 119, f"{extra:,.0f} of {extra+correct:,.0f} answerable cases went to review. Each row covers 512 cases.", 19, slate)
    legend(28, 163, mint, "Correct number")
    legend(271, 163, blue, "Required review")
    legend(528, 163, amber, "Extra review")
    rect(16, 183, 768, 347, "white", 12)
    for i, (name, a, b, c, _) in enumerate(sorted(outcomes, key=lambda r: -r[3])):
        y = 198 + i * 41
        label(32, y + 22, name, 19, ink, 700 if c else 400)
        x = 251
        for value, color in zip((a, b, c), (mint, blue, amber)):
            if value:
                width = value * 515 / 512
                rect(x, y, width, 30, color)
                label(x + width / 2, y + 22, int(value), 18, "white", 700, "middle")
                x += width
    label(28, 564, f"{correct:,.0f} correct numbers    /    {needed:,.0f} required reviews    /    {extra:,.0f} extra reviews", 18, slate)
    yield "figures/worker-coverage", finish()

    windows = table("| Window | Intervals | Seconds |", 12, 5)
    seconds = sum(r[2] for r in windows)
    energy = sum(r[3] for r in windows)
    if abs(seconds - 354.001) > .001 or abs(energy - 3831.54) > .005:
        raise ValueError("Check package totals against published observation")
    mean = energy / seconds
    panel(500, "EP114   /   03    PACKAGE POWER     /     SHARED LAPTOP",
          "How much did package power vary?",
          f"Mean {mean:.2f} W. Window means in watts — " +
          ", ".join(f"{j / t:.2f}" for _, _, t, j, _, _ in windows))
    label(28, 119, f"{mean:.2f} W average over {seconds:.3f} seconds, including background work.", 20, slate)
    rect(16, 143, 768, 294, "white", 12)
    rect(37, 158, 10, 24, "#7b9fbf", 5)
    label(59, 177, "Interval range", 17, slate, 600)
    parts.append(f'<circle cx="262" cy="170" r="8" fill="{mint}"/>')
    label(278, 177, "Window mean", 17, slate, 600)
    parts.append(f'<path d="M534 170h40" stroke="{indigo}" stroke-width="2.5" stroke-dasharray="6 5"/>')
    label(759, 177, f"Full run   {mean:.2f} W", 17, indigo, 700, "end")

    def pos(w):
        return 392 - 12 * w

    for tick in range(0, 17, 4):
        label(80, pos(tick) + 6, f"{tick} W", 16, slate, 400, "end")
        rect(92, pos(tick), 668, 1, line)
    parts.append(f'<path d="M92 {pos(mean):.3f}h668" stroke="{indigo}" stroke-width="2.5" stroke-dasharray="6 5"/>')
    for i, (name, count, t, j, low, high) in enumerate(windows):
        if name != str(i+1) or count != (15 if i < 11 else 12) or not 0 <= low <= j/t <= high <= 16:
            raise ValueError("Unexpected power window " + name)
        x = 120 + i * 55.5
        rect(x-6, pos(high), 12, pos(low)-pos(high), "#7b9fbf", 6)
        parts.append(f'<circle cx="{x}" cy="{pos(j/t):.3f}" r="8" fill="{mint}" stroke="white" stroke-width="2"/>')
        label(x, 419, name, 17, slate, 600, "middle")
    label(28, 475, "Consecutive windows of about 30 seconds. The last spans about 24 seconds.", 18, slate)
    yield "figures/package-windows", finish()


def figures():
    yield from cpu_figures()
    yield from outcome_charts()
    yield from decision_checks()
    yield from monitoring_figures()
    yield from meter_checks()
    yield from power_and_dispatch()
    yield from study_charts()
    yield "figures/a100-paired-energy", paired_energy()
    yield "figures/coverage-by-group", coverage()
    yield from memory_figures()
    yield "figures/deadline-comparison", deadline_comparison()
    yield "figures/latency-mix", latency_mix()
    yield "paired-answers", paired_answers()
    yield "ep19-prefix-cache", prefix_cache()
    yield "hardware-advisor", tiles(
        "Which GPU fits this workload?",
        [
            (
                "01   Describe demand",
                "Model and context length",
                "Bursts and shared prefixes",
                "Quality and deadlines",
            ),
            (
                "02   Test configurations",
                "Replay matched requests",
                "Check memory and delays",
                "Verify energy readings",
            ),
            (
                "03   Compare options",
                "Capacity at tested loads",
                "Cost per qualified answer",
                "Uncertainty and limits",
            ),
        ],
        "Proposed advisor  /  Count correct, on-time answers. Leave energy unranked when meters disagree.",
    )
    p, label, box = canvas(
        "SYNTHETIC    /    ONE MATCHED REQUEST    /    MILLISECONDS",
        "The same work can start sooner",
        "Both runs take 40 ms to process the request. Only the time spent waiting changes.",
    )
    origin, scale, service = 220, 7, 40
    for t in range(0, 101, 20):
        x = origin + t * scale
        box(x, 130, 1, 175, "#49617e")
        label(x - 6, 119, t, 16)
    for y, wait in [(149, 60), (243, 10)]:
        start = origin + wait * scale
        end = wait + service
        label(36, y + 32, f"Reply at {end} ms", 18, "white")
        box(origin, y, start - origin, 50, amber)
        box(start, y, service * scale, 50, mint)
        label(origin + 12, y + 32, f"{wait} ms", 16, ink)
        label(start + 16, y + 32, f"{service} ms", 16, ink)
    for x, color, text in [(220, amber, "Queue wait"), (415, mint, "Service time")]:
        box(x, 321, 16, 16, color)
        label(x + 25, 335, text, 16)
    yield "queue-wait", finish(p)
    p, label, box = canvas(
        "SYNTHETIC    /    SOURCE IDENTITY    /    SAME QUESTION",
        "How much did the tutor receive?",
        "The correct answer stays 45. Choosing the first row changes the answer from 45 to 80.",
    )
    rows = [("Tutor", 45), ("Printer", 80)]
    for x, heading, entries in [(36, "Original order", rows), (538, "Reversed order", rows[::-1])]:
        label(x, 130, heading, 19, "white")
        for i, (recipient, amount) in enumerate(entries):
            y = 148 + 83 * i
            target = recipient == "Tutor"
            color = ink if target else muted
            box(x, y, 465, 70, mint if target else "#203653")
            label(x + 18, y + 43, f"Row {i + 1}", 16, color)
            label(x + 118, y + 43, recipient, 21, color)
            label(x + 402, y + 43, amount, 24, color)
    yield "row-order", finish(p)
    yield from operator_figures()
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
