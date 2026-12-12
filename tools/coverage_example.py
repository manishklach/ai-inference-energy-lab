"""Synthetic only. Run with Python 3.10+. No download or telemetry."""
from collections import Counter
import json


def evaluate(rows):
    seen = set()
    groups = {}
    cells = Counter()
    for row in rows:
        if row["id"] in seen:
            raise ValueError("duplicate")
        seen.add(row["id"])
        for key in ("board", "prompt_family", "lease"):
            name = (key, row[key])
            if not name[1] or groups.setdefault(name, row["fold"]) != row["fold"]:
                raise ValueError("group overlap or missing identity")
        cells[(row["context"], row["concurrency"])] += 1
    design = [(c, n) for c in (128, 512) for n in (1, 4)]
    return dict(coverage=sum(bool(cells[k]) for k in design) / len(design),
                missing=[k for k in design if not cells[k]],
                attempts=len(rows), qualified=sum(r["qualified"] for r in rows),
                independent_energy_label=None, training="requires review")


if __name__ == "__main__":
    data = [dict(id=i, context=c, concurrency=n, board=g, lease=g,
                 prompt_family=g, fold=g, qualified=i != 2)
            for i, (c, n, g) in enumerate([(128, 1, "train"), (128, 1, "train"),
                                           (128, 4, "train"), (512, 1, "test")])]
    result = evaluate(data)
    assert result["coverage"] == 0.75 and result["qualified"] == 3
    for key in ("prompt_family", "board", "lease", "id"):
        try:
            evaluate(data[:-1] + [dict(data[-1], **{key: data[0][key]})])
        except ValueError:
            continue
        raise AssertionError("accepted overlap")
    print(json.dumps(result))
