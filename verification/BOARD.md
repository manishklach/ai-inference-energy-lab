# Audit a board-energy window offline

[Python](board.py) and [C++17](cpp/board.cpp) independently reconstruct the same narrow measurement from counter endpoints and timestamped power samples. The input profile **ev-board/1** is separate from [ev-open/1](SPEC.md). It can carry physical observations. The included [example](board-example.json) and all new tests use **synthetic data**.

## Run a pencil check

From the checkout root use Python 3.10+ or compile the native reader with the [existing C++ prerequisites](cpp/README.md) and Boost.Multiprecision headers. No hardware, Python packages or solver are needed for standalone replay.

~~~sh
pin=7fd1bd68cb1660b08d4d584a7f3d1926b1d53722a6bf7896fffe625cc430aff7
python3 -I verification/board.py verification/board-example.json --pin "$pin"
out=$(mktemp -d)
g++ -std=c++17 -Wall -Wextra -Werror -pedantic verification/cpp/board.cpp -lcrypto -o "$out/ev-board"
"$out/ev-board" verification/board-example.json --pin "$pin"
ENERGYEVAL_BOARD_BIN="$out/ev-board" python3 -B -m unittest discover -s tests -p test_board_profile.py -v
~~~

The last command exercises both languages and the installed or checkout [traffic screen](../energybench/verify.py). Without the environment variable it tests Python only. The pin above is specific to the checked-in fixture.

| Quantity | Independent calculation |
|---|---|
| Gross counter | 1,234,571,890 − 1,234,567,890 = 4,000 mJ |
| Sample integral | Interpolate to 8 W and 12 W at the boundaries. Mean 10 W × 0.4 s = 4 J |
| Tail inside gross | Mean of 11 W and 12 W × 0.1 s = 1.15 J |
| Result | CONSISTENT, absolute relative error 0. Calibration UNASSESSED |

Never add the tail or sample integral to the counter. The tail is the interval after the recorded final request, without an assumption of electrical idle.

## What can happen between samples?

![Synthetic board test. A 15 W sample between 9 and 11 W raises the integral from 4 to 4.5 J. The counter stays at 4 J.](../docs/figures/board-midpoint.svg)

In the [original example](board-example.json), the line from 9 W at 100 ms to 11 W at 300 ms passes through 10 W at 200 ms. Insert one synthetic sample of 15 W there. The area added is a triangle, ½ × 0.2 s × 5 W = 0.5 J. The unchanged 4 J counter and 4.5 J integral now disagree by 12.5%. Both series respect the 250 ms cadence limit. A passing cadence check alone cannot rule out a missed transient.

The [paired conformance test](../tests/test_board_profile.py) also tries 14 W (exactly 10%, eligible for consistency) and 14.001 W (10.0025%, ineligible). Reproduce it with the commands above. Only the midpoint changes. The tail stays at 1.15 J. The test asks what a reader can establish from its inputs, without assuming either channel is a calibrated reference.

## Use existing serial evidence

For an authorized local [traffic bundle](../docs/traffic.md), install the public package first. Use its independently retained manifest pin. The following shell variables denote your own paths and values. The extraction contains device identity and telemetry. Keep it under the same access controls as its source.

~~~sh
python3 -I tools/extract_board.py "$folder" "$out/board.json" --source physical --pin "$manifest_pin"
~~~

The [extractor](../tools/extract_board.py) verifies the original plan, trace and report, rechecks the source hashes and writes a new file exclusively. Retain its manifest_pin and board_pin receipt separately. Verify the projection with each standalone reader using that board_pin. Keep the original evidence for service, task and scientific verdicts. Extracting a meter never overrides an overrun, failed run, unqualified response or original exclusion. The original report remains authoritative for whether its board observation may enter JQA.

Choose synthetic for simulated controls. A declared physical extraction requires the Qwen runtime. A runtime label cannot establish provenance independently. A meter error maps to null. Older records without per-read bounds cannot supply this profile. Extraction never fabricates them. For other sources construct the exact envelope below and freeze its pin independently at collection.

## Wire rules and limits

Use closed UTF-8 JSON objects, no duplicate keys, maximum 1 MiB, unsigned integer fields up to 2^63 − 1, no floats or booleans for numbers. No unknown fields or unit conversions. The C++ parser caps nesting at 32, above all defined structures. Only a lowercase external SHA-256 over the exact bytes is accepted. Both readers use the following fields.

| Object | Required fields |
|---|---|
| Envelope | profile ev-board/1, source synthetic or physical, scope board, clock monotonic_ns, device, origin_ns, stop_ns, tail_ns, meter |
| Device binding | device is the expected runtime identifier. meter.uuid must match exactly. Each allows 1–128 ASCII letters, digits, hyphens and underscores |
| Service interval | origin_ns < stop_ns, with tail_ns between them inclusive. For serial traces use the last request end and actual stop |
| Meter | null if unavailable, otherwise uuid, start_ns, end_ns, start_mj, end_mj, samples in observed order |
| Sample | entry_ns, monotonic_ns, exit_ns, status, power_mw. Nonzero status or null or zero power invalidates the meter |

The inputs use the [public collector](../board_energy.py) units. No summary is trusted. All timestamps must share a monotonic clock. No counter reset, wrap reconstruction, idle subtraction, multi-board summation or smoothing is supported.

1. Require a positive counter delta. Enclose the service interval and allow at most 2% combined edge overhead relative to meter duration.
2. Each sample must represent a successful positive reading at the integer floor of its call midpoint. Require samples bracketing the meter interval and at least two samples inside, endpoints included. Times strictly increase, with every gap at most 250 ms.
3. Integrate the piecewise linear power function on the clipped counter interval and separately on [tail_ns, stop_ns]. One mW·ns is 10^-12 J. Python integrates a linear polynomial with Fraction. C++ sums clipped trapezoids with arbitrary-precision rationals.
4. Require 10 × |sampled J − counter J| ≤ counter J. Exactly 10% passes. Use the counter delta once as gross_mj only on consistency. Sampled and tail joules and the absolute relative error are reduced [numerator, denominator] decimal **strings** to preserve exactness. Read large integer inputs and outputs losslessly.

Exit 0 reports a decision. Check status before use. UNAVAILABLE means MISSING. INELIGIBLE gives IDENTITY, COUNTER, BOUNDARY, SAMPLE, READ_BOUNDS, COVERAGE, CADENCE or DISAGREEMENT. Both withhold gross_mj. DISAGREEMENT retains both quantities for diagnosis. Exit 1 rejects integrity or structural errors. Exit 2 indicates usage, size or read failure. Rejects can stop at the first violation.

## What remains unknown

A consistent window establishes agreement under the declared interpolation rule. Shared sensor bias, asynchronous reporting, missed transients, instrument resolution, observer effects and device provenance remain unverified. No physical accuracy, per-kernel attribution, useful-work qualification or savings claim follows. Compare against an [independent electrical reference](../docs/board-power-validation.md) before estimating accuracy.

[Regression cases](../tests/test_board_profile.py) cover interpolation, descending power, exact and just-outside limits, duplicate time, tampering, a missing meter, stalled or reversed counters, large clocks and a pinned serial projection. The public synthetic serial control uses explicitly scripted read bounds for this test alone. Existing saved fixtures are unchanged.

## When does stopping at the final reply pick the wrong winner?

Run this from the repository root with Python 3.10+. It needs no installation, network or GPU.

~~~sh
python -I verification/recovery.py
~~~

![Synthetic ten-second board energy. Service A uses 40 J before and 49 J after the last reply. B uses 48 J before and 17 J after. B wins over the whole window.](../docs/figures/response-tail.svg)

| Synthetic service | Through 4 s | 4–5 s ramp | 5–10 s | Tail included | Gross | Qualified | Gross J/answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 40 J | 9 J | 40 J | 49 J | 89 J | 2 | 44.5 |
| B | 48 J | 7 J | 10 J | 17 J | 65 J | 2 | 32.5 |

Both services answer the same two plus-one questions at 2 and 4 seconds. A draws 10 W until 4 s, ramps linearly to 8 W in one second and stays there. B draws 12 W, ramps to 2 W and holds. Each ramp costs its mean watts times one second. At the last reply A leads by 8 J. At the common stop B leads by 24 J. Count the tail once, inside gross. The example proves a ranking reversal for these invented inputs only. The stop time says nothing about a board having recovered.

[The example](recovery.py) generates synthetic board records at quarter-second intervals, including support outside both edges. Its fixed SHA-256 pins apply to the exact emitted bytes. The separate ev-open/1 window checker grades the answers and deadlines with energy absent. The example joins on service identity, the fixed task contract, aligned origin, final reply and common horizon. The board profile supplies no correctness verdict. This pencil check requires exact integral and counter agreement. Keep the readers’ general measurement rules unchanged. Zero qualified work gives undefined JQA. Failed service cannot support a deployment recommendation.

To inspect inputs and compare the Python and native reports, first build the board reader above. Use a new directory each time.

~~~sh
python3 -I verification/recovery.py --out "$out/inputs"
ENERGYEVAL_BOARD_BIN="$out/ev-board" python3 -B -m unittest discover -s tests -p test_recovery.py -v
~~~

The tests compare complete reports and changed-byte rejection. Reader agreement checks the arithmetic. Physical calibration requires [independent instrumentation](../docs/board-power-validation.md).

To vary the cutoff without running either reader, try the [standalone arithmetic sweep](../docs/horizon-sweep.md). It assumes qualification and uses separate synthetic inputs.
