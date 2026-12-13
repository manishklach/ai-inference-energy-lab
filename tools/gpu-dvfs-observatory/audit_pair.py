"""Check two explicit capability snapshots and a separately captured monitor stream."""

import argparse, json, tempfile
from pathlib import Path
from math import isfinite
from gpu_dvfs.cli import export


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def delta(a, b):
    def field(r, key, unit):
        v = r["fields"][key]
        check(
            v["status"] == "ok"
            and type(v["native_status"]) is int
            and v["native_status"] == 0 and v["unit"] == unit,
            "unavailable " + key,
        )
        value = v["value"]
        check(
            type(value) in (int, float) and isfinite(value) and value >= 0,
            "invalid " + key,
        )
        return value

    if a["vendor"] == "nvidia":
        diff = field(b, "energy_mj", "mJ") - field(a, "energy_mj", "mJ")
        scale = 1 / 1000
    else:
        x, y = (field(r, "energy_counter_resolution", "uJ/count") for r in (a, b))
        check(x == y and x > 0, "resolution")
        diff = field(b, "energy_accumulator", "count") - field(
            a, "energy_accumulator", "count"
        )
        scale = x / 1e6
    check(diff > 0, "reset or unresolved")
    return diff * scale


def audit(a, rows, b):
    check(rows and a["boot_id"], "missing capture")

    def identity(r):
        u = r["fields"]["uuid"]
        check(u["status"] == "ok" and u["value"], "uuid")
        return r["vendor"], r["boot_id"], r["device_index"], u["value"]

    key = identity(a)
    last = a
    gaps = []
    for r in [*rows, b]:
        check(
            identity(r) == key
            and last["end_ns"] <= r["monotonic_ns"]
            and last["monotonic_ns"] < r["monotonic_ns"],
            "mixed device, boot or time",
        )
        gaps.append(r["monotonic_ns"] - last["monotonic_ns"])
        last = r
    try:
        joules = delta(a, b)
        reason = None
    except (KeyError, ValueError) as exc:
        joules = None
        reason = str(exc)
    sensor = "power" if key[0] == "nvidia" else "current_socket_power"
    return dict(
        samples=len(rows),
        max_start_gap_ns=max(gaps),
        vendor=key[0],
        counter_delta_j=joules,
        counter_error=reason,
        available_power_samples=sum(
            r["fields"][sensor]["status"] == "ok" for r in rows
        ),
        calibrated=False,
        eligible_j=None,
    )


def load(path):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "validated"
        export(path, p)
        return list(map(json.loads, p.read_bytes().splitlines()))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("before", type=Path)
    p.add_argument("stream", type=Path)
    p.add_argument("after", type=Path)
    args = p.parse_args()
    (a,) = load(args.before)
    (b,) = load(args.after)
    print(json.dumps(audit(a, load(args.stream), b), allow_nan=False))
