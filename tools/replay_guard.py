"""Replay a private RTX-PUBLIC-03 export using a separately retained inventory pin."""

import json
import sys
import runpy
from pathlib import Path
from statistics import median
from energybench.guard import analyze
from energybench.protocol import require, sha, encode
from energybench.verify import verify


def replay(root, pin):
    raw = (root / "inventory.json").read_bytes()
    require(sha(raw) == pin, "inventory pin")
    inventory = json.loads(raw)
    require(
        inventory
        == {
            p.relative_to(root).as_posix(): sha(p.read_bytes())
            for p in root.rglob("*")
            if p.is_file() and p != root / "inventory.json"
        },
        "inventory",
    )

    def load(name):
        return json.loads((root / name).read_bytes())

    audit = runpy.run_path(str(Path(__file__).with_name("audit_rtx3090.py")))
    require(load("review/index.json")["protocol"] == "RTX-PUBLIC-02", "base protocol")
    score = audit["audit"](root / "review", inventory["review/index.json"])
    require(score == load("audit.json"), "score")
    board = load("environment.json")["board"]["uuid"]
    groups = {}
    previous = 0
    for i, schedule in enumerate(audit["SEQUENCE"]):
        receipt = load(f"{i}/receipt.json")
        require(
            verify(root / str(i) / "raw", receipt["original"])
            == verify(root / "review" / str(i), receipt["review"]),
            "raw/review mismatch",
        )
        trace = load(f"{i}/raw/trace.json")
        guard = load(f"{i}/raw/guard.json")
        require(
            trace["meter"]["uuid"] == board
            and trace["meter"]["start_ns"] > previous
            and load(f"{i}/raw/plan.json") == load(f"review/{i}/plan.json"),
            "window binding",
        )
        result = analyze(trace, guard)
        previous = guard["samples"][-1]["exit_ns"]
        require(encode(result) == encode(load(f"{i}/diagnostic.json")), "guard drift")
        groups.setdefault(schedule, []).append(
            result["diagnostics"][-1]["absolute_reduction_j"]
        )
    return {s: dict(reductions_j=v, median_j=median(v)) for s, v in groups.items()}


if __name__ == "__main__":
    print(json.dumps(replay(Path(sys.argv[1]), sys.argv[2]), indent=2))
