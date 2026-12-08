# How long does a GPU energy measurement need to be?

A benchmark can time a short operation precisely and still have little idea how much energy it consumed. The relevant question is whether the meter can distinguish energy delivered inside the chosen window from energy delivered just outside it.

## Two ways to measure a window

For a cumulative counter reporting millijoules, board energy in joules is $(C_1-C_0)/1000$. For timestamped power in watts, estimate joules by integrating power over seconds. A trapezoidal estimate weights each adjacent pair by its *actual* time separation. Clip the first and last segments to the counter boundaries by interpolation. A large gap at peak power can dominate the error even when the mean polling interval looks good.

| Observation | What it establishes | What remains unknown |
|---|---|---|
| Identical counter values at two reads | No visible advance between receipts | Energy consumed since the last internal update |
| Power and counter estimates agree | Two API paths are consistent over this window | Absolute accuracy if they share a sensor |
| A call returns quickly | Host-side query latency is small | Age and averaging interval of the device reading |

NVML specifies the counter's units and reset boundary. Its power query has device-dependent averaging behavior. The local reader requests samples about every 20 ms; thread scheduling and query time affect their actual spacing. Its clock records host observation time. The public CLI emits burst aggregates; analysis of individual polls requires retaining the reader's samples separately. [NVML device queries](https://docs.nvidia.com/deploy/nvml-api/latest/api/group__nvmlDeviceQueries.html) · [Public meter implementation](../../board_energy.py)

## An experiment that isolates the meter

Start with a quiet board, apply a sustained constant-shape load, and finish with another idle interval. Record device identity, driver, clocks, temperature, both sides of each host read, and synchronization points. Count distinct positive counter changes. Repeat with slower polling and several acquisition lengths. A backward counter step or a driver restart invalidates the affected difference. Treat an unsupported sensor as missing data.

For each duration, compare counter joules against the clipped integral, inspect thermal drift, and repeat the acquisition independently. Decide the acceptable disagreement and precision **before** choosing a duration. Compare endpoint-only acquisition against dense polling on the same workload to estimate observer overhead. An apparent lag after switching loads includes both the board's physical response and telemetry filtering; identifying either separately takes another reference.

## What would change a benchmark design?

A stable whole-window reading can support joules per batch while leaving kernel attribution unresolved. Extending the window is inexpensive when identical work can be repeated. An external synchronized meter becomes valuable when the research question concerns unobserved transitions or host power. Accelerator telemetry designers can make both tasks easier by exposing a device timestamp, integration period, energy domain, and reset semantics alongside each value.

**Open question.** Across workloads with similar mean watts but different burstiness, does the shortest acceptable window change? Test that before reusing a steady-load calibration for inference. [Related: attributing prefill and decode](phase-energy.md)
