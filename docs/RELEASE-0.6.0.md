# v0.6.0 · EnergyEval independent verification

How much energy bought a correct, on-time answer? This release adds a second implementation of the scoring rules and a separate check for the board-energy measurement itself. Both can run without a GPU.

## Start with the measurement boundary

Run these commands from the checkout root using Python 3.10 or later.

~~~sh
python -I verification/recovery.py
python -IB tools/horizon_sweep.py 2 4 5.25 6 8 10
python -I verification/board.py verification/board-example.json --pin 7fd1bd68cb1660b08d4d584a7f3d1926b1d53722a6bf7896fffe625cc430aff7
~~~

The horizon sweep uses two synthetic services that deliver the same two timely answers. A uses 12 J versus B’s 18 J at two seconds. At ten seconds B leads by 7 J. Changing the observation horizon changes the decision. Freeze the boundary before collecting results. The recovery demo is a separate synthetic control.

## Changes since v0.5.0

- #65 and #66 document queue deadlines and introduce the draft ev-open/1 profile, a Python reference reader, expected reports, conformance inputs and an executable mathematical model. Inspect the assumptions in [model coverage](../verification/MODEL.md).
- #67 adds an independent C++17 reader and differential tests. See [native build instructions](../verification/cpp/README.md) for dependencies.
- #68 adds ev-board/1 for timestamped sampled power and energy counters. [Board replay](../verification/BOARD.md) keeps meter agreement separate from task qualification.
- #69 and #70 add the [horizon sweep](horizon-sweep.md) and the recovery comparison. Inspect the full window before claiming an efficiency gain.
- #71 through #74 update the [vision](vision.md), research priorities and [Silicon Intelligence roadmap](silicon-intelligence.md). The roadmap now includes measurement overhead and scheduling decisions. Hardware diagnostics and economic validation remain research directions.

## Compatibility and limits

Existing benchmark commands remain available. Use a source checkout for the verification kit and examples. The two draft profiles have different inputs. A board record alone cannot certify application correctness. Reader agreement tests reproducibility under declared assumptions. It cannot authenticate an untrusted input, calibrate a physical meter or establish deployment savings. The new demonstrations contain no physical hardware measurements.
