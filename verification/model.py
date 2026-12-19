"""Exhaustive two-ID timed traces and regression witnesses. No solver needed."""

from collections import deque
from pathlib import Path
from itertools import product
import json, runpy

ROOT = Path(__file__).resolve().parent
ref = runpy.run_path(str(ROOT / "reference.py"))
NEXT = {
    "scheduled": ("admit", "unserved", "canceled"),
    "admit": ("dispatch",),
    "dispatch": ("first",),
    "first": ("right", "wrong"),
}
ACTIONS = ("admit", "dispatch", "first", "right", "wrong", "unserved", "canceled")


def require(ok, path):
    if not ok:
        raise AssertionError(path)


def step(state, i, event, t):
    last = max((h[-1][1] for h in state if h), default=0)
    h = state[i]
    stage = h[-1][0] if h else "scheduled"
    if t < last or event not in NEXT.get(stage, ()):
        return None
    result = list(state)
    result[i] = h + ((event, t),)
    return tuple(result)


def projection(state, path):
    rows = []
    count = 0
    for i, h in enumerate(state):
        if not h:
            continue
        events = [e for e, t in h]
        terminal, t = h[-1]
        require(sum(e in ACTIONS[3:] for e in events) <= 1, path)
        if terminal in ("right", "wrong"):
            require(events[:3] == ["admit", "dispatch", "first"] and len(h) == 4, path)
            a, d, f, e = [time for event, time in h]
            rows.append(
                dict(
                    id=str(i),
                    status="returned",
                    admit=a,
                    dispatch=d,
                    first=f,
                    end=e,
                    answer=int(terminal == "right"),
                )
            )
            count += int(terminal == "right" and t in (0, 1))
        elif terminal in ("unserved", "canceled"):
            require(len(h) == 1, path)
            rows.append(dict(id=str(i), status=terminal, end=t))
    w = dict(
        offset=0,
        config="A",
        contract=dict(
            task="plus-one/1",
            clock="origin-ms",
            scope="simulation",
            meter="interval-mJ/1",
            roster=[dict(id=str(i), input=0, due=0) for i in range(2)],
            deadline=1,
            ttft=1,
            horizon=2,
        ),
        rows=rows,
        energy=[dict(start=0, stop=2, mj=1000)],
    )
    try:
        result = ref["window"](w)
    except ValueError as e:
        raise AssertionError(path) from e
    verdict = "FAIL" if count < len(rows) else "PASS" if len(rows) == 2 else "UNKNOWN"
    require(
        result["service"] == verdict
        and result["qualified"] == count
        and result["unobserved"] == 2 - len(rows)
        and result["jqa"] == ([1, count] if count and len(rows) == 2 else None),
        path,
    )
    return verdict


def explore():
    start = ((), ())
    queue = deque([(start, ())])
    seen = {start}
    legal = rejected = depth = 0
    totals = dict(PASS=0, FAIL=0, UNKNOWN=0)
    while queue:
        state, path = queue.popleft()
        totals[projection(state, path)] += 1
        depth = max(depth, len(path))
        for edge in product(range(2), ACTIONS, range(3)):
            child = step(state, *edge)
            if child is None:
                rejected += 1
            else:
                legal += 1
                if child not in seen:
                    seen.add(child)
                    queue.append((child, path + (edge,)))
    require(min(totals.values()) > 0 and depth == 8 and rejected > 0, totals)
    return dict(
        states=len(seen),
        legal=legal,
        rejected=rejected,
        max_depth=depth,
        service=totals,
    )


def mutants():
    def windows(name):
        return json.loads((ROOT / "cases" / (name + ".json")).read_bytes())["windows"]

    killed = {}
    for name, mutation in [("boundary", lambda t: t < 4), ("late", lambda t: t <= 5)]:
        w = windows(name)[0]
        t = w["rows"][0]["end"] - w["contract"]["roster"][0]["due"]
        require(mutation(t) != ref["window"](w)["qualified"], name)
        killed[name] = t
    w = windows("lost-id")[0]
    require(len(w["rows"]) == len(w["contract"]["roster"]), "count")
    try:
        ref["window"](w)
    except ValueError as e:
        require(str(e) == "ROSTER", e)
    else:
        raise AssertionError("lost-id")
    killed["lost-id"] = [r["id"] for r in w["rows"]]
    ws = windows("weighted")
    reports = list(map(ref["window"], ws))
    naive = sum(r["gross_mj"] // r["qualified"] for r in reports) // 2
    pool = ref["combine"]("pool", ws, reports)[1]
    require(naive * pool["qualified"] != pool["gross_mj"], "weighted")
    killed["weighted"] = naive
    return killed


if __name__ == "__main__":
    print(json.dumps(dict(bfs=explore(), mutants=mutants()), sort_keys=True))
