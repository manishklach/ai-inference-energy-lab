"""Run the native reader out of process against the published kit and Python."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import runpy
import subprocess
import tempfile

V = Path(__file__).resolve().parents[1]


def synthetic():
    raw = (V / "cases/boundary.json").read_bytes()
    for value in (
        b"true",
        b"null",
        b"-0",
        b"-1",
        b"1e0",
        b"NaN",
        b"1.0",
        b"1000000001",
        rb'1,"\u0064ue":1',
    ):
        yield "lexical " + repr(value), raw.replace(b'"due":1', b'"due":' + value)
    for name, payload in (
        ("bom", b"\xef\xbb\xbf" + raw),
        ("nul", raw + b"\x00"),
        ("depth", b"[" * 5000),
        ("utf8", b"\xff"),
        ("garbage", raw + b"x"),
    ):
        yield name, payload

    def pack(*ws, op="single"):
        return json.dumps(dict(profile="ev-open/1", op=op, windows=ws)).encode()

    def fresh():
        return json.loads(raw)["windows"][0]

    for f, e, answer, meter in itertools.product(
        (2, 3, 4), (4, 5, 6), (0, 1), (None, 0, 2345)
    ):
        w = fresh()
        w["rows"][0].update(first=f, end=e, answer=answer)
        w["energy"] = (
            None
            if meter is None
            else [dict(start=0, stop=1, mj=0), dict(start=1, stop=10, mj=meter)]
        )
        yield f"event {f}/{e}/{answer}/{meter}", pack(w)
    for field, new in (
        ("deadline", 5),
        ("clock", "wall"),
        ("scope", "board"),
        ("ttft", 5),
    ):
        w = fresh()
        w["contract"][field] = new
        yield field, pack(fresh(), w, op="compare")
    for kind in ("partial", "fail", "missing", "gap", "config", "summary", "overlap"):
        w = fresh()
        w["offset"] = 10
        if kind == "partial":
            w["rows"] = []
        if kind == "fail":
            w["rows"][0]["answer"] = 0
        if kind == "missing":
            w["energy"] = None
        if kind == "gap":
            w["energy"][0]["start"] = 1
        if kind == "config":
            w["config"] = "B"
        if kind == "summary":
            w["summary"] = dict(qualified=1, gross_mj=1000)
        if kind == "overlap":
            w["offset"] = 9
        for op in ("compare", "pool"):
            yield f"{kind}/{op}", pack(w, fresh(), op=op)
    windows = [fresh() for _ in range(32)]
    for i, w in enumerate(windows):
        w["offset"] = 10 * i
        w["energy"][0]["mj"] = 10**9
    yield "32 billion mJ", pack(*windows, op="pool")
    w = fresh()
    r = w["rows"][0]
    c = w["contract"]
    w["rows"] = [dict(r, id=str(i)) for i in reversed(range(1024))]
    c["roster"] = [dict(c["roster"][0], id=str(i)) for i in range(1024)]
    yield "reversed full roster", pack(w)
    yield "byte limit", raw.ljust(1 << 20)
    yield "over limit", raw.ljust((1 << 20) + 1)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("binary", type=Path)
    p.add_argument(
        "output", type=Path, help="fresh output file for conformance.py --check"
    )
    args = p.parse_args()
    kit = runpy.run_path(str(V / "conformance.py"))
    pins = json.loads((V / "expected.json").read_bytes())
    ref = kit["ref"]

    def run(name, path, pin):
        proc = subprocess.run(
            [str(args.binary.resolve()), str(path), "--pin", pin],
            capture_output=True,
            timeout=10,
        )
        raw = path.read_bytes()
        if len(raw) > ref["LIMIT"]:
            if proc.returncode != 2 or proc.stdout:
                raise ValueError("unsafe size handling")
            return
        expected = ref["audit"](raw, pin)
        actual = json.loads(proc.stdout, object_pairs_hook=ref["unique"])
        if proc.returncode != int("error" in expected) or json.dumps(
            expected, sort_keys=True
        ) != json.dumps(actual, sort_keys=True):
            raise ValueError((name, expected, actual, proc.returncode))
        return actual

    reports = {
        k: run(k, V / "cases" / (k + ".json"), v["expected"]) for k, v in pins.items()
    }
    print(f"PASS {kit['check'](reports)} pinned reports vs manifest and Python")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "test.json"
        for n, (name, data) in enumerate(synthetic(), 1):
            path.write_bytes(data)
            # Fresh pins exercise semantics independently of the tamper case.
            run(name, path, hashlib.sha256(data).hexdigest())
    print(f"PASS {n} additional input checks")
    with args.output.open("x", encoding="utf8") as f:
        json.dump(reports, f, sort_keys=True, indent=2)


if __name__ == "__main__":
    main()
