"""Independent service replay. No producer, model, or device imports."""

import argparse, hashlib, json, re, runpy
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
B = runpy.run_path(str(HERE / "board.py"))
PIN = "0bb5a3710059db93d3e941069a0c1d61fbfc977ff9af91ba37447244f3b2fede"
FILES = {
    "owned.json",
    "service.json",
    "board.json",
    "result.json",
    "README.txt",
    "timeline.svg",
}
MS = 10**6


def check(ok, reason="schema"):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def wire(x):
    return (
        json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
    ).encode()


def plan():
    raw = (HERE / "owned.json").read_bytes()
    check(digest(raw) == PIN, "plan pin")
    return json.loads(raw)


def task_hash(t):
    return digest(wire(t))


def grade(t, r, origin, deadline):
    i = t["id"]
    check(
        set(r)
        == set(
            "id logical pair variant input due enqueue dispatch batch slot tokens done status retry correct timely".split()
        )
    )
    due = origin + t["arrival_ms"] * MS
    check(
        wire([r[k] for k in "id logical pair variant input due retry".split()])
        == wire([i, i, i, "base", task_hash(t), due, None]),
        "lineage",
    )
    status = r["status"]
    check(status in ("ok", "failed", "dropped", "cancelled", "pending", "rejected"))
    tokens = r["tokens"]
    check(type(tokens) == list and len(tokens) <= 128)
    prev = due
    dispatch = r["dispatch"]
    if dispatch is None:
        check(
            status in ("dropped", "pending", "cancelled", "rejected")
            and not tokens
            and r["slot"] is None
            and r["batch"] is None
        )
        if r["enqueue"] is not None:
            check(B["integer"](r["enqueue"]) >= due)
    else:
        check(
            due <= B["integer"](r["enqueue"]) <= B["integer"](dispatch)
            and wire([r["batch"], r["slot"]]) == wire([i, 0]),
            "dispatch",
        )
        prev = dispatch
    eos = (151643, 151645)
    for j, (time, token) in enumerate(tokens):
        check(
            B["integer"](time) >= prev
            and B["integer"](token) < 151936
            and (j == len(tokens) - 1 or token not in eos),
            "token",
        )
        prev = time
    check(
        status != "ok"
        or (
            tokens
            and (tokens[-1][1] in eos or len(tokens) == 128)
            and r["done"] >= prev
        )
    )
    if status == "pending":
        check(r["done"] is None)
    else:
        check(B["integer"](r["done"]) >= max(prev, r["enqueue"] or due))
    a, b = map(int, re.fullmatch(r"Calculate (\d)\+(\d)\.", t["prompt"]).groups())
    correct = (
        status == "ok"
        and len(tokens) == 2
        and tokens[0][1] == 15 + a + b
        and tokens[1][1] in eos
    )

    def on(ms):
        return (
            status == "ok"
            and tokens[0][0] - due <= 500 * MS
            and r["done"] - due <= ms * MS
        )

    check(correct is r["correct"] and on(1000) is r["timely"], "producer verdict")
    return correct and on(deadline)


def compute(s, b, deadline=1000):
    check(type(deadline) == int and 0 <= deadline <= 18000)
    check(
        set(s)
        == set(
            "source profile device plan origin stop rows states brackets poll_cpu_ns cleanup".split()
        )
    )
    check(
        s["plan"] == PIN
        and s["profile"] == "owned/2"
        and s["source"] in ("synthetic", "physical")
    )
    check(
        re.fullmatch(
            ("sim" if s["source"] == "synthetic" else "run") + "-[a-f0-9]{16}",
            s["device"],
        )
    )
    origin = B["integer"](s["origin"])
    stop = B["integer"](s["stop"])
    check(stop == origin + 18000 * MS and s["cleanup"] == "drained", "horizon")
    rows = s["rows"]
    check(len(rows) == 9)
    q = 0
    last = origin
    for t, r in zip(plan()["requests"], rows, strict=True):
        q += grade(t, r, origin, deadline)
        if r["dispatch"] is not None:
            check(r["dispatch"] >= last, "overlap")
        last = max(last, r["done"] if r["done"] is not None else stop)
        check(
            last <= stop
            and all(
                v <= stop
                for v in (
                    r["enqueue"] or 0,
                    r["dispatch"] or 0,
                    *[x[0] for x in r["tokens"]],
                )
            )
        )
    check(
        (s["source"], s["device"], origin, stop, last)
        == tuple(b[k] for k in ("source", "device", "origin_ns", "stop_ns", "tail_ns")),
        "join",
    )
    m = b["meter"]
    check(type(s["brackets"]) is list and len(s["brackets"]) == 2)
    check(m["start_mj"] == 0 and type(m["start_mj"]) is int, "counter origin")
    if m["samples"]:
        check(m["samples"][0]["entry_ns"] == 0, "clock origin")
    if s["source"] == "physical":
        check(
            s["poll_cpu_ns"] > 0 and s["brackets"][0][0] >= m["samples"][0]["exit_ns"],
            "physical read",
        )
    for (lo, hi), key in zip(s["brackets"], ("start_ns", "end_ns")):
        check(B["integer"](lo) <= B["integer"](hi) and m[key] == hi, "counter read")
    check(
        s["brackets"][1][0] >= stop
        and B["integer"](s["poll_cpu_ns"]) <= m["end_ns"] - m["start_ns"] + MS * 100
    )
    states = s["states"]
    check(len(states) == 4 and all(type(v) == list for v in states))
    for c, p, u, h in states:
        check(0 < B["integer"](c) < 100 and B["integer"](p) <= 15)
        check(u is None or B["integer"](u) <= 100)
        if h is not None:
            B["integer"](h)
    check(
        all(v[0] < 85 for v in states[:3])
        and len({v[1] for v in states[:3]}) == 1
        and max(v[0] for v in states[:3]) - min(v[0] for v in states[:3]) <= 2,
        "starting state",
    )
    raw = wire(b)
    a = B["audit"](raw, digest(raw))
    check("error" not in a, "board format")
    times = [x["monotonic_ns"] for x in m["samples"]]
    gaps = [y - x for x, y in zip(times, times[1:])]
    offsets = [origin - m["start_ns"], m["end_ns"] - stop]
    gross = a["gross_mj"]
    sensitivity = None
    if gross:
        pts = [(z["monotonic_ns"], z["power_mw"]) for z in m["samples"]]

        def area(points):
            return B["integrate"](points, m["start_ns"], m["end_ns"])

        spread = max(
            abs(area(pts) - area([pts[0], *pts[1 + j : -1 : 2], pts[-1]]))
            for j in (0, 1)
        )
        sensitivity = dict(
            decimation_j=B["rational"](spread),
            read_span_ns=sum(hi - lo for lo, hi in s["brackets"]),
            uncalibrated=True,
            ranking="WITHHOLD",
        )
    return dict(
        sensitivity=sensitivity,
        board=a,
        qualified=q,
        offered=9,
        correct=sum(r["correct"] for r in rows),
        timely=(
            sum(r["timely"] for r in rows)
            if deadline == 1000
            else sum(
                r["status"] == "ok"
                and r["tokens"][0][0] - r["due"] <= 500 * MS
                and r["done"] - r["due"] <= deadline * MS
                for r in rows
            )
        ),
        deadline_ms=deadline,
        service="FAIL" if not q else "PARTIAL" if q < 9 else "PASS",
        calls=len(times),
        max_gap_ns=max(gaps, default=None),
        offset_ns=offsets,
        tail_ns=stop - last,
        ratio_j=B["rational"](Fraction(gross, 1000 * q)) if gross and q else None,
        verdict="DESCRIPTIVE" if gross and q else "ABSTAIN",
        comparison="WITHHOLD",
        release="WITHHOLD",
    )


def assets(s, result):
    label = s["source"].upper()
    note = f"""{label} | OWNED-BOARD-01 v2 | WITHHOLD
No redistribution license. Replay from the matching EnergyEval checkout
python -I verification/owned.py DIRECTORY --pin TRUSTED_MANIFEST_SHA256
Environment, input and grading contract in owned.json. Synthetic replaces the runtime.
service.json and board.json share relative monotonic ns on one whole board.
States in C, P-state, utilization %, throttle mask. Null optional fields unavailable.
Counter mJ, samples mW, rational J pairs. No calibration or comparative inference.
No owner identifiers, absolute clocks, credentials, driver inventory or kernel traces.
Result and timeline are regenerated from the records. See docs/physical-review.md.
"""
    bars = "".join(
        f'<rect x="{30+35*i}" y="68" width="8" height="14" fill="#155e75"/>'
        for i in range(9)
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 145" role="img">
<title>{label} scheduled offers and gross observation</title>
<rect width="360" height="145" fill="white"/>
<g font-family="sans-serif" font-size="13" fill="#142846">
<text x="14" y="22">{label} | {result['qualified']}/9 qualified | {result['verdict']}</text>
<text x="14" y="48">Board counter encloses the full service window</text>
<path d="M20 88V60H348V88" stroke="#b45309" fill="none"/>{bars}
<text x="22" y="104">0 s</text><text x="130" y="104">2 s between offers</text><text x="310" y="104">18 s</text>
<text x="14" y="132">Padding exaggerated. Tail included once.</text></g></svg>
"""
    return {"README.txt": note.encode(), "timeline.svg": svg.encode()}


def replay(root, pin, deadline=1000):
    check(
        not root.is_symlink()
        and {f.name for f in root.iterdir()} == FILES | {"manifest.json"},
        "inventory",
    )
    for f in root.iterdir():
        check(f.is_file() and not f.is_symlink() and f.stat().st_size < 2**20, "file")
    raw = (root / "manifest.json").read_bytes()
    check(digest(raw) == pin, "pin")
    files = {k: (root / k).read_bytes() for k in FILES}
    check(raw == wire({k: digest(v) for k, v in files.items()}), "manifest")
    check(digest(files["owned.json"]) == PIN)
    s, b = [json.loads(files[k]) for k in ("service.json", "board.json")]
    check(wire(s) == files["service.json"] and wire(b) == files["board.json"])
    r = compute(s, b)
    check(
        wire(r) == files["result.json"]
        and all(files[k] == v for k, v in assets(s, r).items()),
        "reported result",
    )
    return r if deadline == 1000 else compute(s, b, deadline)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--pin", required=True)
    p.add_argument("--deadline-ms", type=int, default=1000)
    args = p.parse_args()
    try:
        result = replay(args.root, args.pin, args.deadline_ms)
        print(wire(result).decode())
        raise SystemExit(2 if result["verdict"] == "ABSTAIN" else 0)
    except (ValueError, TypeError, KeyError, IndexError, OSError, RecursionError):
        raise SystemExit("INVALID evidence")
