"""Synthetic cache admission lab. No model, GPU, network or measured joules."""
import argparse
import json
from itertools import product
from pathlib import Path

DEADLINES = (80, 100, 150, 200, 300, 600)
PAUSES = (50, 200, 400)
# Synthetic incremental costs above one shared base load.
COST = {"base_w": 12, "window_ms": 1000, "parent_j": 4, "peer_j": 2, "replay_j": 4}


def compare(peers=3, slots=3, deadline=150, pause=400):
    """One returning parent and a simultaneous burst, with parallel service slots."""
    for value, choices in ((peers, range(1, 7)), (slots, range(2, 7)),
                           (deadline, DEADLINES), (pause, PAUSES)):
        if type(value) is not int or value not in choices:
            raise ValueError("outside the published scenario grid")
    rows = []
    for keep in (True, False):
        # Time zero is the start of the tool wait. Prefill is outside the window.
        free = [0] * slots
        if keep:
            free[0] = pause + 40
        requests = []
        for i in range(peers):
            slot = free.index(min(free))
            start = free[slot]
            free[slot] += 100
            requests.append(dict(task=f"peer-{i+1}", slot=slot, due=0, start=start,
                                 end=free[slot], deadline=deadline))
        # At equal arrival time peers are indexed in FIFO order. On release the
        # returning parent queues behind every earlier arrival.
        slot = 0 if keep else free.index(min(free))
        start = pause if keep else max(pause, free[slot])
        requests.append(dict(task="parent", slot=slot, due=pause, start=start,
                             end=start + (40 if keep else 120), deadline=150))
        for r in requests:
            if r["end"] > COST["window_ms"]:
                raise ValueError("undrained window")
            r["timely"] = r["end"] - r["due"] <= r["deadline"]
        q = sum(r["timely"] for r in requests)
        gross = (COST["base_w"] * COST["window_ms"] / 1000 + COST["parent_j"]
                 + peers * COST["peer_j"] + (0 if keep else COST["replay_j"]))
        rows.append(dict(policy="Retain" if keep else "Rebuild", requests=requests,
                         qualified=q, last_peer_ms=requests[-2]["end"],
                         simulated_j=gross, simulated_j_per_qualified=gross/q if q else None))
    return dict(schema="memory-lab/1", synthetic=True, physical_energy_eligible=False,
                correctness="assumed correct", peers=peers, slots=slots,
                peer_deadline_ms=deadline, pause_ms=pause, assumptions=dict(COST), rows=rows)


def grid_summary():
    """Compare exact ratios before rounding. Never rank an undefined ratio."""
    counts = dict(retain_lower=0, rebuild_lower=0, equal=0, undefined=0)
    for args in product(range(1, 7), range(2, 7), DEADLINES, PAUSES):
        a, b = compare(*args)["rows"]
        if not a["qualified"] or not b["qualified"]:
            counts["undefined"] += 1
            continue
        delta = a["simulated_j"] * b["qualified"] - b["simulated_j"] * a["qualified"]
        counts["retain_lower" if delta < 0 else "rebuild_lower" if delta > 0 else "equal"] += 1
    return counts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--peers", type=int, choices=range(1,7), default=3)
    p.add_argument("--slots", type=int, choices=range(2,7), default=3)
    p.add_argument("--deadline", type=int, choices=DEADLINES, default=150)
    p.add_argument("--pause", type=int, choices=PAUSES, default=400)
    p.add_argument("--export", type=Path, help="new directory for offline explorer and SVGs")
    p.add_argument("--sweep", action="store_true", help="include full grid counts regardless of selected scenario")
    args = p.parse_args()
    report = compare(args.peers, args.slots, args.deadline, args.pause)
    if args.sweep:
        report["grid_j_per_qualified"] = grid_summary()
    if args.export:
        from .memory_view import export
        export(report, args.export)
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
