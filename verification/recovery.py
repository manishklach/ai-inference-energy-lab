"""Two invented services, one common energy boundary. Standard library only."""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
board = runpy.run_path(str(HERE / "board.py"))
service = board["base"]["window"]
PINS = {
    "A": "55e9213403d03acae8815bab30e1a0620fe87a06ceffbcb74c337153a9a24c93",
    "B": "337f7cd0cd1fefcc55ebf8fdcb31ba9d07c649d0cfa25ee82226bbeb5505aadc",
}
NS = 10**9


def example(name):
    """Quarter-second samples, with one extra point on each side."""
    active, resting = {"A": (10, 8), "B": (12, 2)}[name]
    start = NS
    samples = []
    for tick in range(-1, 42):
        t = start + tick * NS // 4
        mw = active * 1000 + (resting - active) * 250 * min(4, max(0, tick - 16))
        samples.append(
            dict(entry_ns=t - 10, monotonic_ns=t, exit_ns=t + 10, power_mw=mw, status=0)
        )
    gross = {"A": 89000, "B": 65000}[name]
    meter = dict(
        uuid=name,
        start_ns=start,
        end_ns=start + 10 * NS,
        start_mj=700,
        end_mj=700 + gross,
        samples=samples,
    )
    return dict(
        profile="ev-board/1",
        scope="board",
        clock="monotonic_ns",
        source="synthetic",
        device=name,
        origin_ns=start,
        stop_ns=start + 10 * NS,
        tail_ns=start + 4 * NS,
        meter=meter,
    )


def work(name):
    roster = [dict(id=str(i), due=i * 2000, input=i) for i in range(2)]
    contract = dict(
        task="plus-one/1",
        clock="origin-ms",
        scope="simulation",
        meter="interval-mJ/1",
        ttft=1500,
        deadline=2000,
        horizon=10000,
        roster=roster,
    )
    rows = [
        dict(
            id=r["id"],
            status="returned",
            admit=r["due"],
            dispatch=r["due"],
            first=r["due"] + 1000,
            end=r["due"] + 2000,
            answer=r["input"] + 1,
        )
        for r in roster
    ]
    return dict(config=name, offset=0, contract=contract, rows=rows, energy=None)


def encode(data):
    return (json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n").encode()


def join(raw, pin, window):
    reading = board["audit"](raw, pin)
    if reading.get("status") != "CONSISTENT" or reading.get("source") != "synthetic":
        raise ValueError(reading.get("reason", reading.get("error", "unsupported")))
    data = json.loads(raw)
    if window["energy"] is not None:
        raise ValueError("duplicate energy")
    result = service(window)
    origin = data["origin_ns"]
    final = max(
        (r["end"] for r in window["rows"] if r["status"] == "returned"), default=None
    )
    if (
        window["config"] != data["device"]
        or window["offset"] != 0
        or window["contract"] != work(data["device"])["contract"]
        or data["stop_ns"] - origin != window["contract"]["horizon"] * 10**6
        or final is None
        or data["tail_ns"] - origin != final * 10**6
    ):
        raise ValueError("unmatched boundaries")
    gross = Fraction(reading["gross_mj"], 1000)
    tail = Fraction(*map(int, reading["tail_j"]))
    sampled = Fraction(*map(int, reading["sampled_j"]))
    if sampled != gross:
        raise ValueError("synthetic paths must agree exactly")
    q = result["qualified"]
    return dict(
        service=result["service"],
        qualified=q,
        early=sampled - tail,
        tail=tail,
        gross=gross,
        jqa=gross / q if q and result["trace"] == "COMPLETE" else None,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out", type=Path, help="create a new directory of synthetic board inputs"
    )
    out = parser.parse_args().out
    if out:
        out.mkdir()
    print(
        "Synthetic | through last reply J | tail J | gross J | qualified | gross J/answer"
    )
    for name, pin in PINS.items():
        raw = encode(example(name))
        row = join(raw, pin, work(name))
        if out:
            (out / (name + ".json")).write_bytes(raw)
        print(
            name,
            row["early"],
            row["tail"],
            row["gross"],
            row["qualified"],
            float(row["jqa"]),
            sep=" | ",
        )
    print(
        "Lower energy through last reply: A. Lower gross J/answer: B. Calibration unassessed."
    )


if __name__ == "__main__":
    main()
