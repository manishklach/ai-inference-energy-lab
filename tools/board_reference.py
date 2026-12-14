"""BOARD-REF-01 synthetic teaching example. No physical input or device access."""

import argparse
import json
import math
import statistics
from pathlib import Path

from energybench.verify import measurement

LABEL = "Synthetic demonstration — not a completed physical calibration."
# Hypothetical fixture with five synchronous, disjoint input channels.
VOLTS = {"slot12": 12, "slot3": 3.3, "standby": 3.3, "auxA": 12, "auxB": 12}
SECOND = 10**9
END = 18 * SECOND
MARGIN = 3.0
ORDER = ("AB", "BA", "BA", "AB", "BA", "AB", "AB", "BA", "AB", "BA", "BA", "AB")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def synthetic(block, arm):
    # Mean of the triangular component is 12 W. Counter and sample biases
    # differ by schedule. All values are invented, including task outcomes.
    mean = 100 + block + (0 if arm == "A" else -2 + block % 3 - 1)
    counter = mean + (0 if arm == "A" else -3)
    samples = mean + (0 if arm == "A" else 4)
    raw, points = [], []
    for i in range(181):
        ripple = 12 - abs(i - 90) * 24 / 90
        watts = mean + ripple
        rails = {
            name: [v, watts * fraction / v]
            for (name, v), fraction in zip(
                VOLTS.items(), (0.18, 0.015, 0.005, 0.4, 0.4)
            )
        }
        raw.append([5000 + 101 * i, rails])
        points.append(
            dict(
                monotonic_ns=i * SECOND // 10,
                power_mw=round((samples + ripple) * 1000),
                status=0,
            )
        )
    return dict(
        label=LABEL,
        block=block,
        arm=arm,
        qualified=[True] * 9,
        markers=[[5000, 0], [14090, END // 2], [23180, END]],
        external=raw,
        meter=dict(
            start_ns=0,
            end_ns=END,
            uuid="synthetic",
            start_mj=1000,
            end_mj=1000 + 18000 * counter,
            samples=points,
        ),
    )


def reference(row):
    # Anchor the affine map on the outer markers. Check the withheld middle one.
    (a, start), (b, mid), (c, end) = row["markers"]
    require(a < b < c and (start, mid, end) == (0, END // 2, END), "markers")
    slope = END / (c - a)
    require(abs((b - a) * slope - mid) <= 10**6, "clock residual")
    times, powers = [], []
    for tick, rails in row["external"]:
        require(set(rails) == set(VOLTS), "incomplete rail inventory")
        times.append((tick - a) * slope / SECOND)
        total = 0
        for v, current in rails.values():
            require(all(math.isfinite(x) and x > 0 for x in (v, current)), "channel")
            total += v * current
        powers.append(total)
    require(times and times[0] == 0 and times[-1] == 18, "coverage")
    energy = 0
    for i, t in enumerate(times[1:]):
        dt = t - times[i]
        require(0 < dt <= 0.101, "external cadence")
        energy += dt * (powers[i] + powers[i + 1]) / 2
    # Illustrative aggregate chain bound plus 1 ms per edge at a 150 W bound.
    require(max(powers) <= 150, "fixture envelope")
    return energy, 0.01 * energy + 2 * 0.001 * 150


def window(row):
    require(row["label"] == LABEL, "synthetic only")
    require(
        len(row["qualified"]) == 9 and all(x is True for x in row["qualified"]),
        "quality",
    )
    meter = row["meter"]
    require((meter["start_ns"], meter["end_ns"]) == (0, END), "different boundary")
    check = measurement(
        dict(
            meter=meter,
            meter_error=None,
            origin_ns=0,
            end_ns=END,
            runtime=dict(uuid="synthetic", kind="synthetic"),
            requests=[dict(end_ns=END)],
        )
    )
    require(check["status"] == "CONSISTENT", "GPU meter gate")
    ref, bound = reference(row)
    values = dict(reference=ref, counter=check["joules"], sampled=check["integrated_j"])
    return dict(
        joules=values,
        qualified=9,
        j_per_qualified={k: v / 9 for k, v in values.items()},
        error_pct={
            k: 100 * (v / ref - 1) for k, v in values.items() if k != "reference"
        },
        reference_bound_j=bound,
    )


def compare(rows):
    try:
        require(len(rows) == 24, "incomplete study")
        windows, low, high = [], [], []
        contrasts = {k: [] for k in ("reference", "counter", "sampled")}
        for i, order in enumerate(ORDER):
            pair = {}
            for j, arm in enumerate(order):
                row = rows[i * 2 + j]
                require((row["block"], row["arm"]) == (i, arm), "block order")
                pair[arm] = window(row)
            windows.append(pair)
            a, b = pair["A"], pair["B"]
            for k in contrasts:
                contrasts[k].append(
                    100 * (b["j_per_qualified"][k] / a["j_per_qualified"][k] - 1)
                )
            x, y = a["joules"]["reference"], b["joules"]["reference"]
            u, v = a["reference_bound_j"], b["reference_bound_j"]
            require(x > u and y > v, "unresolved reference")
            low.append(100 * ((y - v) / (x + u) - 1))
            high.append(100 * ((y + v) / (x - u) - 1))
        interval = [sorted(low)[2], sorted(high)[9]]
        return dict(
            label=LABEL,
            windows=windows,
            median_change_pct={k: statistics.median(v) for k, v in contrasts.items()},
            reference_interval_pct=interval,
            decision=(
                "IMPROVEMENT_SUPPORTED"
                if interval[1] < -MARGIN
                else "IMPROVEMENT_NOT_ESTABLISHED"
            ),
        )
    except (ValueError, TypeError, KeyError, ArithmeticError, IndexError) as exc:
        return dict(label=LABEL, decision="INSUFFICIENT_OR_INVALID", reason=str(exc))


def main():
    parser = argparse.ArgumentParser(description=LABEL)
    parser.add_argument(
        "--export", type=Path, help="create a new synthetic example file"
    )
    args = parser.parse_args()
    rows = [synthetic(i, arm) for i, order in enumerate(ORDER) for arm in order]
    result = compare(rows)
    if args.export:
        with args.export.open("x", encoding="utf-8") as f:
            json.dump(
                dict(label=LABEL, inputs=rows, analysis=result), f, allow_nan=False
            )
    windows = result.pop("windows", [])
    if windows:
        result["example_pair"] = windows[0]
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(not windows)


if __name__ == "__main__":
    raise SystemExit(main())
