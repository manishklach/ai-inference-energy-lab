"""Independent typed oracle and synthetic fault/scheduling replay."""

import json, re, math
from collections import Counter
from fractions import Fraction


def oracle(text):
    s = " ".join(text.lower().split())
    s = re.sub(r"^plea(?:se|es) ", "", s).rstrip(".")
    if m := re.fullmatch(r"add (\d+) and (\d+)", s):
        return int(m[1]) + int(m[2])
    if m := re.fullmatch(
        r"(\w+) passed (\d+) crates to (\w+)\. \3 sent (\d+) away\. how many of these did \3 keep\?",
        s,
    ):
        if int(m[2]) < int(m[4]):
            return None
        if m[1] != m[3]:
            return int(m[2]) - int(m[4])
    if m := re.fullmatch(r'extract count from (\{"tag":"[a-z0-9]+","count":\d+\})', s):
        try:
            return json.loads(m[1])["count"]
        except ValueError:
            return None
    return None


def match(answer, label):
    return type(label) is int and type(answer) is int and answer == label


def simulate(tasks, scenario):
    # Discrete synthetic server, 4 ms inclusive cutoff. Units ms.
    rows = []
    stress = scenario == "combined"
    busy = 0
    for i, item in enumerate(tasks):
        family, text, label = item["family"], item["text"], item["label"]
        due = (
            i // 3 * 240 + [0, 4, 8][i % 3]
            if scenario in ("burst", "jitter") or stress
            else i * 100
        )
        if scenario == "jitter" or stress:
            due += (-1, 0, 1)[(i // 3) % 3] if i % 3 == 1 else 0
        priority = (scenario == "priority" or stress) and i % 5 == 0
        cancel = (scenario == "cancel" or stress) and i % 11 == 0
        fault = item.get("fault")
        invalid = label is None
        parsed = oracle(text)
        attempt = not (parsed is None or cancel or fault == "overload")
        recovery = 20 if fault == "timeout" else 0
        start = max(busy, due + (0 if priority else 4))
        work = 20 + (item["tokens"] if scenario == "length" or stress else 0)
        end = start + work + recovery
        if attempt:
            busy = end
        done = attempt and fault != "oom"
        answer = parsed if done else None
        correct = match(answer, label)
        late = done and end - due > 45
        rows.append(
            dict(
                id=item["id"],
                family=family,
                due=due,
                dispatch=start if attempt else None,
                priority=priority,
                cancelled=cancel,
                reason=fault
                or ("invalid" if parsed is None else "cancelled" if cancel else "ok"),
                accepted=attempt,
                invalid=invalid,
                answer=answer,
                correct=correct,
                late=late,
                timely=done and not late,
                qualified=correct and not late,
                failed=attempt and not done,
                recovered=bool(recovery and done),
                recovery_ms=recovery,
                abandoned=cancel or fault in ("overload", "oom"),
                ttft=start + work // 2 + recovery - due if done else None,
                completion=end - due if done else None,
            )
        )
    return rows


def report(rows):
    n = len(rows)
    if not n or len(set(r["id"] for r in rows)) != n:
        raise ValueError("duplicate or empty")
    counts = {
        k: sum(r[k] for r in rows)
        for k in "accepted correct timely qualified late invalid failed recovered abandoned recovery_ms".split()
    }

    def quantiles(k):
        values = sorted(r[k] for r in rows if r[k] != None)
        return (
            [values[math.ceil(len(values) * p / 100) - 1] for p in (50, 95, 100)]
            if values
            else None
        )

    groups = {
        f: [r for r in rows if r["family"] == f and not r["invalid"]]
        for f in sorted(set(r["family"] for r in rows))
    }
    worst = min(
        (Fraction(sum(r["qualified"] for r in g), len(g)), f)
        for f, g in groups.items()
        if g
    )
    invalid = counts["invalid"]
    completed = counts["late"] + counts["timely"]
    refused = sum(r["invalid"] and not r["accepted"] for r in rows)
    return dict(
        **counts,
        offered=n,
        rate=[counts["qualified"], n],
        quality=[counts["correct"], completed],
        rejection=[refused, invalid],
        false_acceptance=[invalid - refused, invalid],
        worst=[worst[1], str(worst[0])],
        goodput_per_s=str(
            Fraction(
                1000 * counts["qualified"],
                max(
                    rows[-1]["due"] + 100,
                    max(r["due"] + (r["completion"] or 0) for r in rows),
                ),
            )
        ),
        ttft_ms=quantiles("ttft"),
        completion_ms=quantiles("completion"),
        itl=None,
        observer_cpu=None,
        j_per_qualified=None,
    )


def paired(a, b):
    left, right = ({r["id"]: r for r in x} for x in (a, b))
    if len(a) != len(left) or len(b) != len(right):
        raise ValueError("duplicate")
    losses = Counter()
    gains = Counter()
    for k in left.keys() & right.keys():
        f = left[k]["family"]
        d = int(right[k]["qualified"]) - int(left[k]["qualified"])
        losses[f] += max(0, -d)
        gains[f] += max(0, d)
    return dict(
        missing=sorted(left.keys() ^ right.keys()),
        losses=dict(sorted(losses.items())),
        gains=dict(sorted(gains.items())),
    )


def mix(a, b, weight):
    if not 0 <= weight <= 1:
        raise ValueError("weight")
    e, q = [weight * x + (1 - weight) * y for x, y in zip(a, b, strict=True)]
    return str(Fraction(e, q)) if q else None
