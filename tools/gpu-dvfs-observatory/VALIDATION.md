# Read-only vendor validation | prospective protocol v1

**No hardware result is included.** Limit each study to one exclusive RTX 3090 or MI300X, at most 20 minutes including setup and deletion, no paid retries. No allocation is authorized by this document. Obtain a fresh price, explicit all-in cap and independent cleanup controls before renting. Abort on unexpected identity, access or time limits. No clock or cap writes.

From this directory after [installation](README.md), use a new private folder. On Linux use the native ordinal matching the runtime UUID and PCI address. Example for an idle window with NVIDIA (use amd for AMD).

~~~sh
mkdir capture
gpu-dvfs capabilities --format json --vendor nvidia --device 0 > capture/start.json
gpu-dvfs monitor --vendor nvidia --device 0 --interval-ms 100 --duration-s 10 > capture/stream.jsonl
gpu-dvfs capabilities --format json --vendor nvidia --device 0 > capture/end.json
python audit_pair.py capture/start.json capture/stream.jsonl capture/end.json
~~~

1. Record OS boot, driver, library version, device partition, power cap and permissions. At idle and again under sustained load, compare units, identity, availability and clock ranges with separately timestamped nvidia-smi or amd-smi readings. Save raw outputs, native errors and SHA-256 pins. Compare only overlapping intervals with the same sensor semantics. Two interfaces may share the same underlying sensor.
2. Inspect maximum spacing and missing fields. The auditor schema-checks all rows and requires ordered, same-device snapshots. Endpoint calls include command startup and teardown. Their diagnostic delta cannot qualify task energy. Missing fields, resets, zero deltas and changed resolution produce no counter estimate. Inspect mismatched or unsupported sensor domains before proceeding. Do not interpolate across long gaps.
3. For overhead, use a warmed, fixed-work driver with a pinned model, runtime and repeatable token outputs. Use identical fixed request counts and measure from admission to synchronized last response, excluding idle padding. Do not use a fixed 18-second denominator. NVIDIA can use the legacy harness with --capture-outputs, board polling off and its start_ns and end_ns. AMD requires a separately qualified ROCm workload. The public Qwen runtime has no AMD validation. Compare A (no monitor) and B (100 ms monitor bracketing the same work, separate process). No second counter reader. Use four pairs AB, BA, AB, BA. Retain every failure and observer CPU time. Do not replace failed pairs.
4. Run `python overhead.py rows.json` on an eight-row JSON array in execution order. Each record needs arm, zero-based block, device UUID in device, runtime, workload_sha256, output_sha256, ok and integer elapsed_ns. Hash canonical token and completion sequences excluding timestamps. On a separate machine independently derive rows from the original logs and compare pins. Require identical outputs, complete sensor coverage and absolute time changes at most 5% in every pair for this screening protocol. Four pairs cannot establish general overhead or physical accuracy.

Counter definitions follow [NVML device queries](https://docs.nvidia.com/deploy/nvml-api/latest/api/group__nvmlDeviceQueries.html) and the [AMD SMI Python reference](https://rocm.docs.amd.com/projects/amdsmi/en/docs-6.3.2/reference/amdsmi-py-api.html). The latter documents accumulator times resolution in microjoules. Confirm applicability to the installed binding and SKU before interpreting a delta. Retain the native timestamp without assuming its unit.
