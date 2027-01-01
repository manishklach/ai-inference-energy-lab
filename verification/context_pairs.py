"""Context pairs v1. Offline teaching fixture, no model or hardware required."""

import json
import runpy
from pathlib import Path

meter = runpy.run_path(str(Path(__file__).with_name("paired.py")))["meter"]

# Courier names are stable. A and B belong only to one displayed order.
DAYS = {"Finch": 1, "Wren": 3}
GOALS = {"faster": "Finch", "slower": "Wren"}
ORDERS = (("Finch", "Wren"), ("Wren", "Finch"))
PLAN = [(goal, order) for goal in GOALS for order in ORDERS]


def prompt(goal, order, full):
    old = "slower" if goal == "faster" else "faster"
    history = f"Expired request: choose the {old} courier.\n" if full else ""
    options = " | ".join(
        f"{label} {name} ({DAYS[name]} d)" for label, name in zip("AB", order)
    )
    return f"{history}Current request: choose the {goal} courier. {options}. Reply A or B."


def fixture():
    def arm(letters, elapsed, gap):
        return dict(
            responses=[
                dict(goal=g, order=list(o), reply=r, elapsed_ms=t)
                for (g, o), r, t in zip(PLAN, letters, elapsed)
            ],
            closed=True,
            loaded=True,
            gpu_execution=True,
            placement_verified=True,
            meter=dict(
                mj=[1000, 31000, 41000],
                watts=[[t, 50] for t in range(0, 801, 100) if t != gap],
            ),
        )

    return dict(
        full=arm("AABA", [80, 75, 100, 90], None),
        isolated=arm("ABBA", [70, 65, 101, 85], 400),
    )


def grade(run, full):
    rows = []
    events = run["responses"]
    if len(events) > len(PLAN):
        raise ValueError("extra response")
    for (goal, order), event in zip(PLAN, events):
        if (event["goal"], tuple(event["order"])) != (goal, order):
            raise ValueError("unexpected goal or order")
        reply, elapsed = event["reply"], event["elapsed_ms"]
        if type(elapsed) is not int or not 0 <= elapsed <= 150:
            raise ValueError("response outside its slot")
        chosen = dict(zip("AB", order)).get(reply)
        correct = chosen == GOALS[goal]
        rows.append(dict(
            prompt=prompt(goal, order, full), expected=GOALS[goal], reply=reply,
            chosen=chosen, correct=correct, elapsed_ms=elapsed,
            qualified=correct and elapsed <= 100,
        ))

    complete = run["closed"] is True and len(rows) == len(PLAN)
    resident = all(run[k] is True for k in ("loaded", "gpu_execution", "placement_verified"))
    data = run["meter"]
    evidence = None
    if data and data.get("mj") is not None:
        evidence = meter(dict(mj=data["mj"], watts=data.get("watts") or []))
    holds = []
    if not complete:
        holds.append("incomplete window")
    if not resident:
        holds.append("GPU residency unverified")
    holds.extend(evidence["reasons"] if evidence else ["missing counter"])
    q = sum(r["qualified"] for r in rows) if complete else None
    return dict(
        offered=len(PLAN), observed=len(rows), complete=complete, rows=rows,
        correct=sum(r["correct"] for r in rows) if complete else None,
        Q=q, meter=evidence, holds=holds,
        gpu_JQA=evidence["whole"] / q if q and not holds else None,
    )


def compare(data):
    a, b = grade(data["full"], True), grade(data["isolated"], False)
    changes = None
    if a["complete"] and b["complete"]:
        changes = [
            int(y["qualified"]) - int(x["qualified"])
            for x, y in zip(a["rows"], b["rows"])
        ]
    return dict(full=a, isolated=b, qualification_changes=changes)


if __name__ == "__main__":
    print(json.dumps(compare(fixture()), indent=2))
