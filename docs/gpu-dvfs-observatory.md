# GPU DVFS Observatory research guide

Offline from the root, install `python -m pip install ./tools/gpu-dvfs-observatory` for jsonschema, then run `python -m unittest discover -s tools/gpu-dvfs-observatory`. Check the interpreter if schema imports fail. [Interpret cadence, overhead and gaps](../verification/README.md#trace-to-decision) before considering live collection.

[Electrical and thermal observability](../tools/gpu-dvfs-observatory/OPERATING.md) includes offline fixtures and read-only diagnostics. Next gate is matched hardware validation of sensor scope, cadence and overhead.

[Install and run](../tools/gpu-dvfs-observatory/README.md). Select a vendor-visible device index and record its UUID. In shared or partitioned deployments, document which device, partition or socket a sensor covers.

| Field | NVIDIA NVML | AMD SMI |
|---|---|---|
| Identity | Name, UUID, driver, NVML version | ASIC name, UUID, driver, AMD SMI version |
| Frequency | SM and memory MHz; supported graphics clocks by memory clock | GFX and MEM MHz; reported domain minima and maxima |
| Operating state | P-state and limiting reason bitmask | GPU performance level |
| Power | Device power and configured cap in mW; cap range | Current and average socket W separately; cap unit from reported mode (bare metal uW, virtualization host W, otherwise unknown) |
| Temperature, load and memory | GPU degC, utilization %, VRAM bytes | Edge degC, graphics activity %, VRAM in vendor MB |

A successful call records native status 0. A vendor N/A or absent response field can leave the sensor missing despite native success. A missing binding entry has null native status. Permission and hardware errors preserve available numeric codes and diagnostics. Advertised clock ranges describe capability. Checking access for a setting requires separate authorization and device validation. VM guests can lack clock queries available to a host. [AMD SMI Python reference](https://rocm.docs.amd.com/projects/amdsmi/en/latest/reference/amdsmi-py-api.html) · [NVML device queries](https://docs.nvidia.com/deploy/nvml-api/latest/api/group__nvmlDeviceQueries.html)

## Cadence and overhead

Each snapshot includes UTC, host-monotonic start and end, and a read interval per query. Fields obtained from a common response share the same interval. Monitoring schedules absolute deadlines and skips missed slots. A blocking driver call can extend past the requested duration. Compare actual intervals, repeated readings and a workload control with monitoring disabled. A short requested interval cannot increase the physical sensor update rate.

## Optional inference comparison

Use an authorized exclusive NVIDIA device with the public engine installed. Keep the model, prompts, driver, repository revision, host boot and capture options fixed. The 0.6B checkpoint is pinned in engine_types.py. Start the monitor before the workload and keep it running through completion. Run each arm using the same input file:

    python harness.py --model-size 0.6B --capacity 4 --max-tokens 64 --capture-outputs < prompts.txt > arm.json
    python tools/gpu-dvfs-observatory/compare.py default.json default.jsonl alternative.json alternative.jsonl

The recorded tokens and finish flags support exact answer parity. Absolute correctness requires a trusted reference. Results contain TTFT, p99 streaming gap, throughput and monotonic bounds. The comparator uses complete snapshots inside each interval and summarizes each successful numeric field separately. Use the raw trace to inspect missing readings. Label arms using independently recorded configuration evidence; filenames cannot establish a policy change. Collect balanced AB/BA pairs, starting temperatures and idle tails. Report each paired difference and the number of independent blocks. Energy eligibility requires additional metering evidence.

## Restoration and troubleshooting

The simulator tests the authorization, capture, range, interruption, restore and readback sequence. There are no live setters. A real experiment requires exclusive access, documented permission, a verified original configuration, a durable external recovery mechanism and verified restoration under that driver. A process-local finally block cannot recover a lost host. Keep hardware mutation disabled until those controls are demonstrated.

On initialization failure check driver, installed binding and visible devices within the same environment. On permission errors check provider policy. On missing fields keep the native status and library version. An interrupted stream may have a partial line; keep the original and document any derivative. Redact device identifiers and review exported traces before sharing.
