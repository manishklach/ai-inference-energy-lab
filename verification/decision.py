"""Independent synthetic profile join, local only."""

import argparse, json, runpy, sys, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
service = runpy.run_path(str(HERE / "reference.py"))
board = runpy.run_path(str(HERE / "board.py"))
check, fields = service["require"], service["fields"]
MS = 10**6


def example():
    def side(config, events, power):
        roster = [
            dict(id=k, due=d, input=v)
            for k, d, v in [("early", 100, 6), ("peer", 160, 11)]
        ]
        contract = dict(
            task="plus-one/1",
            clock="origin-ms",
            meter="interval-mJ/1",
            scope="simulation",
            ttft=310,
            deadline=450,
            horizon=1000,
            roster=roster,
        )
        rows = [
            dict(
                id=q["id"],
                status="returned",
                admit=q["due"],
                dispatch=d,
                first=f,
                end=e,
                answer=q["input"] + 1,
            )
            for q, (_, d, f, e) in zip(roster, events)
        ]
        samples = [
            dict(
                entry_ns=i * 200 * MS,
                monotonic_ns=i * 200 * MS,
                exit_ns=i * 200 * MS,
                status=0,
                power_mw=p * 1000,
            )
            for i, p in enumerate(power)
        ]
        mj = 100 * sum(a + b for a, b in zip(power, power[1:]))
        meter = dict(
            uuid="example",
            start_ns=0,
            end_ns=1000 * MS,
            start_mj=1000,
            end_mj=1000 + mj,
            samples=samples,
        )
        trace = dict(
            profile="ev-board/1",
            device="example",
            clock="monotonic_ns",
            source="synthetic",
            scope="board",
            origin_ns=0,
            stop_ns=1000 * MS,
            tail_ns=max(r["end"] for r in rows) * MS,
            meter=meter,
        )
        w = dict(
            config=config,
            offset=0,
            contract=contract,
            rows=rows,
            energy=[dict(start=0, stop=1000, mj=mj)],
        )
        return dict(
            service=dict(profile="ev-open/1", op="single", windows=[w]),
            board=trace,
            cutoffs=[v[0] for v in events],
        )

    return dict(
        schema="decision/1",
        A=side(
            "A", [(180, 220, 330, 470), (210, 260, 350, 500)], [18, 42, 62, 36, 21, 20]
        ),
        B=side(
            "B", [(110, 120, 245, 400), (260, 330, 445, 575)], [18, 44, 49, 33, 30, 20]
        ),
        controls_mj=[[35000, 37300], [35600, 34900]],
        seconds=[60, 60],
        cents_per_hour=120,
    )


def stats(values):
    v = sorted(values)
    n = len(v)
    return (
        dict(n=n, p50=v[(n - 1) // 2], p95=v[(95 * n - 1) // 100], maximum=v[-1])
        if n
        else None
    )


def one(side):
    fields(side, "service board cutoffs")
    s = side["service"]
    t = side["board"]
    check(
        s["profile"] == "ev-open/1" and s["op"] == "single" and len(s["windows"]) == 1
    )
    service["evaluate"](s)
    w = s["windows"][0]
    c = w["contract"]
    check(
        t["source"] == "synthetic"
        and t["origin_ns"] == w["offset"] == 0
        and t["stop_ns"] == c["horizon"] * MS
    )
    check(len(w["rows"]) == len(c["roster"]) == len(side["cutoffs"]))
    a = service["window"](w)
    b = board["evaluate"](t)
    check(b["gross_mj"] is None or a["gross_mj"] == b["gross_mj"], "METER_JOIN")
    check(t["tail_ns"] == max(r["end"] for r in w["rows"]) * MS)
    trace = {}
    for i, (task, r, cut) in enumerate(zip(c["roster"], w["rows"], side["cutoffs"])):
        check(task["id"] == r["id"])
        d = task["due"]
        v = dict(row=i, due=d, status=r["status"], end=r["end"], qualified=False)
        if r["status"] == "returned":
            check(type(cut) == int and r["admit"] <= cut <= r["dispatch"])
            v.update(
                cutoff=cut,
                hold=cut - r["admit"],
                queue=r["dispatch"] - cut,
                dispatch=r["dispatch"],
                first=r["first"],
                ttft=r["first"] - d,
                completion=r["end"] - d,
                qualified=r["answer"] == task["input"] + 1
                and r["first"] - d <= c["ttft"]
                and r["end"] - d <= c["deadline"],
            )
        else:
            check(cut is None)
        trace[r["id"]] = v
    q = a["qualified"]
    g = b["gross_mj"]
    return dict(
        trace=trace,
        service=a["service"],
        offered=a["offered"],
        qualified=q,
        deadline_misses=sum(
            x.get("ttft", 0) > c["ttft"] or x.get("completion", 0) > c["deadline"]
            for x in trace.values()
        ),
        failure_rate=(a["offered"] - q) / a["offered"],
        meter=b,
        goodput=q * 1000 / c["horizon"],
        jqa=g / (1000 * q) if g and q else None,
        per_J=q * 1000 / g if g else None,
        reason="ZERO" if not q else b["reason"],
        ttft_ms=stats([x["ttft"] for x in trace.values() if "ttft" in x]),
        completion_ms=stats(
            [x["completion"] for x in trace.values() if "completion" in x]
        ),
    )


def credible_effect(pairs, controls, *, practical, bounds, independent=False):
    """One endpoint in integer ticks. Positive = reference minus candidate.
    Equal-tail nonparametric interval for the median of independent paired
    differences, widened for a uniform additive differential error bound.
    """
    from math import comb

    check(type(pairs) is list and 1 <= len(pairs) <= 512)
    check(type(controls) is list and 1 <= len(controls) <= 512)
    check(type(practical) is int and practical >= 0 and type(independent) is bool)
    check(all(type(x) is int for x in pairs + controls))
    fields(bounds, "bias resolution integration boundary observer")
    check(all(v is None or type(v) is int and v >= 0 for v in bounds.values()))
    n = len(pairs)
    # Each tail has mass <= 1/40. Retain an infinite interval if too few pairs.
    count = k = 0
    if independent:
        while 40 * (count + comb(n, k)) <= 2**n:
            count += comb(n, k)
            k += 1
    noise = max(map(abs, controls))
    missing = [key for key, v in bounds.items() if v is None]
    error = None if missing else sum(bounds.values())
    target = None if missing else max(noise, practical) + error
    interval = None
    verdict = "WITHHOLD"
    if k and target is not None:
        ordered = sorted(pairs)
        low, high = ordered[k - 1], ordered[-k]
        interval = [low - error, high + error]
        if low > target:
            verdict = "LOWER"
        if high < -target:
            verdict = "HIGHER"
    return dict(
        pairs=n,
        sham=noise,
        missing=missing,
        independent=independent,
        minimum_observed_ticks=None if target is None else target + 1,
        median_interval_ticks=interval,
        order=k,
        verdict=verdict,
    )


def analyze(x):
    fields(x, "schema A B controls_mj seconds cents_per_hour")
    check(x["schema"] == "decision/1")
    a, b = one(x["A"]), one(x["B"])
    wa, wb = [x[k]["service"]["windows"][0] for k in "AB"]
    check(
        wa["contract"] == wb["contract"]
        and wa["config"] != wb["config"]
        and x["A"]["board"]["device"] == x["B"]["board"]["device"],
        "MATCH",
    )
    check(
        type(x["controls_mj"]) == list
        and 2 <= len(x["controls_mj"]) <= 100
        and all(
            type(p) == list and len(p) == 2 and all(type(v) == int and v > 0 for v in p)
            for p in x["controls_mj"]
        )
    )
    band = max(abs(y - z) for z, y in x["controls_mj"])
    check(
        type(x["cents_per_hour"]) == int
        and x["cents_per_hour"] > 0
        and type(x["seconds"]) == list
        and len(x["seconds"]) == 2
        and all(
            type(t) == int and t * 1000 >= wa["contract"]["horizon"]
            for t in x["seconds"]
        )
    )
    for side, s in zip([a, b], x["seconds"]):
        side["modeled_cents"] = s * x["cents_per_hour"] / 3600
        side["modeled_cents_per_qualified"] = (
            side["modeled_cents"] / side["qualified"] if side["qualified"] else None
        )
    delta = {
        k: (
            b["trace"][k]["completion"] - v["completion"]
            if "completion" in v and "completion" in b["trace"][k]
            else None
        )
        for k, v in a["trace"].items()
    }
    g, h = a["meter"]["gross_mj"], b["meter"]["gross_mj"]
    effect = h - g if g and h else None
    gates = []
    if effect is None:
        gates.append("METER")
    elif abs(effect) <= band:
        gates.append("NOISE")
    if (
        a["service"] != "PASS"
        or b["service"] != "PASS"
        or a["qualified"] != b["qualified"]
    ):
        gates.append("SERVICE")
    if any(v is not None and v > 0 for v in delta.values()):
        gates.append("PEER")
    return dict(
        schema="decision-report/1",
        scope="synthetic",
        A=a,
        B=b,
        delta_ms=delta,
        effect_mj=effect,
        control_mj=band,
        credibility_mj=(
            credible_effect(
                [g - h],
                [v - u for u, v in x["controls_mj"]],
                practical=0,
                bounds=dict(
                    bias=None,
                    resolution=None,
                    integration=None,
                    boundary=None,
                    observer=None,
                ),
            )
            if effect is not None
            else None
        ),
        invoice_savings=None,
        gates=gates,
        status="WITHHOLD" if gates else "COMPARABLE",
        action=(
            "repeat matched controls" if gates else "inspect direction and replicate"
        ),
        unknown=[
            "kernel stalls",
            "transfer necessity",
            "recovery overhead",
            "observer CPU",
            "calibration",
            "realized savings",
        ],
    )


def ledger(regions, qualified, events):
    """Non-overlapping direct counters on a shared clock. Caller supplies a
    reviewed set of atomic domains. Overlapping diagnostic events are links only."""
    from fractions import Fraction

    check(type(qualified) is int and qualified >= 0 and regions)
    accounted = []
    gross = 0
    for domains, lo, hi, mj in regions:
        check(
            type(domains) is frozenset
            and domains
            and all(type(x) is str and x for x in domains)
        )
        check(all(type(x) is int for x in (lo, hi, mj)) and 0 <= lo < hi and mj > 0)
        for previous, a, b in accounted:
            check(
                not (previous & domains and max(a, lo) < min(b, hi)),
                "overlapping energy",
            )
        accounted.append((domains, lo, hi))
        gross += mj
    links = {}
    for label, domain, start, end in events:
        check(
            type(label) is str and label and label not in links and type(domain) is str
        )
        check(type(start) is type(end) is int and 0 <= start < end)
        ids = [
            i
            for i, (domains, lo, hi) in enumerate(accounted)
            if domain in domains and max(lo, start) < min(hi, end)
        ]
        covered = sum(
            min(accounted[i][2], end) - max(accounted[i][1], start) for i in ids
        )
        check(covered == end - start, "uncovered interval")
        links[label] = dict(regions=ids, component_mj=None)
    return dict(
        gross_mj=gross,
        j_per_qualified=str(Fraction(gross, 1000 * qualified)) if qualified else None,
        links=links,
    )


def locality(external_bytes, local_bytes, external_pj, local_pj, other_pj):
    """Counterfactual only. No defaults for missing costs."""
    values = (external_bytes, local_bytes, external_pj, local_pj, other_pj)
    check(all(v is None or type(v) is int and v >= 0 for v in values))
    if None in values:
        return None
    return external_bytes * external_pj - local_bytes * local_pj - other_pj


def lifecycle():
    """Synthetic worked examples. Energy and billed cost use distinct boundaries."""
    from fractions import Fraction as F

    runs = [("Base", 200, 50), ("Lower watts", 180, 60), ("Reuse", 210, 45)]
    rows = []
    for name, w, t in runs:
        ratio = F(w * t, 1000)
        delta = (10 - ratio) * F(10**6, 3600000)
        rows.append(
            f"| {name} | {w} W | {t} s | {float(ratio):.2f} | {float(delta):+.3f} |"
        )
    events = [
        ("offer", "cpu", 0, 10),
        ("prefill", "gpu", 10, 20),
        ("tile", "gpu", 12, 17),
        ("read", "gpu", 14, 16),
        ("decode", "gpu", 20, 44),
        ("delivery", "cpu", 43, 45),
        ("recovery", "gpu", 45, 50),
    ]
    parts = [
        (frozenset({"cpu", "gpu"}), 0, 45, 210 * 45 * 1000),
        (frozenset({"cpu", "gpu"}), 45, 50, 120 * 5 * 1000),
    ]
    return dict(
        source="SYNTHETIC",
        modeled_pj=locality(1000, 2000, 10, 2, 3000),
        rows=rows,
        common_horizon=ledger(parts, 1000, events),
        extra_j=120 * 5,
        break_even_time_ratio=str(F(200, 180)),
        million_offered=dict(
            energy_j=9450000, qualified=900000, j_per_qualified=str(F(9450000, 900000))
        ),
        invoice=None,
    )


def verify_math():
    """Bind rendered examples and the directed service sequence to the executable example."""
    page = (HERE.parent / "docs/playbook/accelerators.md").read_text("utf8")
    diagram = (HERE.parent / "docs/silicon-intelligence.md").read_text("utf8")
    data = lifecycle()
    for row in data["rows"]:
        check(page.count(row) == 1, "stale numerical example")
    for label in [
        str(data["modeled_pj"]) + " pJ",
        str(data["extra_j"]) + " J",
        str(data["common_horizon"]["j_per_qualified"]) + " J/qualified",
        data["break_even_time_ratio"],
        data["million_offered"]["j_per_qualified"] + " J/qualified",
    ]:
        check(label in page, "stale boundary calculation")
    lanes = [
        "A[Offer and queue]",
        "B[Prefill]",
        "C[Decode and KV reuse]",
        "D[Delivery and retries]",
        "E[Return to readiness]",
    ]
    flow = "flowchart LR\n" + "\n".join(
        "    " + (l if i == 0 else l[0]) + " --> " + r
        for i, (l, r) in enumerate(zip(lanes, lanes[1:]))
    )
    check(flow + "\n~~~" in diagram, "lifecycle diagram drift")
    routing = runpy.run_path(str(HERE / "routing.py"))
    result = routing["verify"]()
    for label in ("baseline", "candidate"):
        arm = result[label]
        check(f"{arm['mj']//1000} J / {arm['q']} = {arm['jqa']} J" in diagram)
    check("4, 2, 2, 0" in diagram and "2.828" in diagram)
    return data


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "operation",
        nargs="?",
        choices=["report", "compare", "validate", "explain", "fixture", "math"],
        default="report",
    )
    p.add_argument("--file", type=Path)
    p.add_argument("--pin")
    p.add_argument("--request", default="peer")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    try:
        if args.operation == "math":
            check(not args.file and not args.pin and args.request == "peer")
            print(json.dumps(verify_math(), indent=2))
            return 0
        if args.operation == "fixture":
            print(json.dumps(example(), indent=2))
            return 0
        if args.file:
            with args.file.open("rb") as f:
                raw = f.read(1048577)
            check(len(raw) <= 1048576, "SIZE")
            check(hashlib.sha256(raw).hexdigest() == args.pin, "PIN")
            x = service["decode"](raw, 2**63 - 1)
        else:
            x = example()
        y = analyze(x)
        if args.operation == "explain":
            print(json.dumps({k: y[k]["trace"][args.request] for k in "AB"}))
        elif args.json:
            print(json.dumps(y, sort_keys=True, allow_nan=False))
        else:
            print(y["status"], y["gates"], "| synthetic B minus A")
            print(
                "Completion change (ms)",
                y["delta_ms"],
                "| energy (mJ)",
                y["effect_mj"],
                "| control envelope (mJ)",
                y["control_mj"],
            )
            for k in "AB":
                r = y[k]
                print(
                    k,
                    r["qualified"],
                    "qualified",
                    r["jqa"],
                    "J/qualified",
                    r["modeled_cents"],
                    "modeled cents",
                )
            print("Unknown:", ", ".join(y["unknown"]), "| Next:", y["action"])
        return 0 if args.operation in ["validate", "explain"] or not y["gates"] else 2
    except (
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        OSError,
        ArithmeticError,
        AttributeError,
        RecursionError,
    ):
        print("INVALID", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
