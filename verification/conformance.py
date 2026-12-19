"""Check the local reference or an external mapping of case IDs to reports."""

import argparse, json, runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ref = runpy.run_path(str(ROOT / "reference.py"))


def results():
    expected = json.loads((ROOT / "expected.json").read_bytes())
    return {
        f.stem: ref["audit"](f.read_bytes(), expected[f.stem]["expected"])
        for f in sorted((ROOT / "cases").glob("*.json"))
    }


def check(actual):
    expected = json.loads((ROOT / "expected.json").read_bytes())
    if type(actual) is not dict:
        raise ValueError("expected object")
    problems = [
        k
        for k in sorted(actual.keys() | expected.keys())
        if k not in actual
        or k not in expected
        or json.dumps(actual[k], sort_keys=True)
        != json.dumps(expected[k], sort_keys=True)
    ]
    if problems:
        raise ValueError("mismatch " + ", ".join(repr(k) for k in problems))
    return len(expected)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group()
    group.add_argument("--check", type=Path)
    group.add_argument(
        "--mutant", action="store_true", help="negative control, expected exit 1"
    )
    try:
        args = p.parse_args()
        if args.check:
            with args.check.open("rb") as f:
                actual = ref["decode"](f.read(ref["LIMIT"] + 1))
        else:
            actual = results()
        if args.mutant:
            actual["boundary"]["windows"][0]["qualified"] = 0
        print(f"PASS {check(actual)} ev-open/1 cases")
    except (OSError, ValueError) as exc:
        p.exit(1, f"FAIL {exc}\n")
