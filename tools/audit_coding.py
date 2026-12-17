"""Offline verifier for a single synthetic repair. Never execute artifact code."""
import argparse
import hashlib
import json
from pathlib import Path

STEPS = "spec read propose edit fail diagnose repair apply test verify terminal".split()
SOURCE = ["return x == 1", "return x > 0", "return x >= 0"]
CASES = [-1, 0, 1]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def correct(source, cases):
    ops = dict(zip(SOURCE, (lambda x: x == 1, lambda x: x > 0, lambda x: x >= 0)))
    return all(ops[source](x) == (x >= 0) for x in cases)


def replay(trace):
    require(trace["schema"] == "coding/1" and trace["task"] == "nonnegative"
            and trace["cases"] == CASES and trace["synthetic"] is True, "contract")
    events = trace["events"]
    require([e["id"] for e in events] == STEPS, "missing, duplicate or reordered step")
    end = 0
    for i, e in enumerate(events):
        require(e["parents"] == STEPS[max(0, i-1):i], "dependency")
        start, stop = e["ms"]
        require(type(start) is type(stop) is int and end <= start < stop, "clock")
        end = stop
        rev = int(i >= 3) + int(i >= 7)
        require(e["revision"] == rev, "revision")
    by = {e["id"]: e for e in events}
    require(by["spec"]["ms"][0] == 0 and by["read"]["file"] == "predicate.py"
            and by["diagnose"]["case"] == 0, "tool evidence")
    require(len(trace["artifacts"]) == 3, "revision count")
    for item, src in zip(trace["artifacts"], SOURCE):
        require(item["source"] == src and
                item["sha256"] == hashlib.sha256(src.encode()).hexdigest(), "artifact")
    for key, edit, rev in [("propose", "edit", 1), ("repair", "apply", 2)]:
        require(by[key]["request"] == f"model-{rev}" and by[key]["output"] == SOURCE[rev]
                and by[edit]["from_request"] == by[key]["request"], "model linkage")
    require(not correct(SOURCE[1], CASES) and by["fail"]["error"] == "zero excluded"
            and by["fail"]["pass"] is False and by["test"]["pass"] is True
            and correct(SOURCE[2], CASES), "test history")
    ok = correct(trace["artifacts"][-1]["source"], range(-7, 8))
    require(ok and by["verify"]["pass"] is True and by["terminal"]["qualified"] is True
            and end <= 100, "terminal verdict")
    board = trace["gpu"]
    require(board == [{"request": by[k]["request"], "ms": by[k]["ms"], "joules": j}
                      for k, j in [("propose", 2), ("repair", 3)]], "board coverage")
    require(trace["system"] == {"ms": [0, end], "joules": 8}, "task coverage")
    return {"qualified_tasks": 1, "simulated_board_j": sum(g["joules"] for g in board),
            "simulated_whole_task_jqt": trace["system"]["joules"], "physical_claim": False}


def figure(events):
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 500" '
             'font-family="sans-serif" fill="#17324d"><rect width="880" height="500" fill="#f6f9fb"/>',
             '<text x="26" y="36" font-size="22">One synthetic repair · two attempts</text>',
             '<text x="26" y="64">Elapsed ms · blue tools and actions / purple model + GPU / red failure</text>']
    for i, e in enumerate(events):
        a, b = e["ms"]
        y = 84 + 33*i
        color = {"propose": "#6846ab", "repair": "#6846ab", "fail": "#b43425"}.get(e["id"], "#12658a")
        lines.append(f'<text x="26" y="{y+15}">{e["id"]} · v{e["revision"]}</text>'
                     f'<rect x="{155+a*6}" y="{y}" width="{6*(b-a)}" height="18" rx="3" fill="{color}"/>'
                     f'<text x="{165+b*6}" y="{y+15}">{a}–{b}</text>')
    lines.append('<text x="26" y="476">System boundary includes both attempts and waits. GPU intervals are nested.</text></svg>')
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--svg", type=Path)
    args = parser.parse_args()
    task = json.loads(args.fixture.read_bytes())
    print(json.dumps(replay(task)))
    if args.svg:
        args.svg.write_bytes(figure(task["events"]).encode())
