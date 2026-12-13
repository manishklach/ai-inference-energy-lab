# Read-only operating state

Use the existing gpu-dvfs/1 schema. An available query on one driver and UUID does not establish support on another. The examples below use only synthetic or locally authorized inputs.

## Offline reproduction

From the repository root with Python 3.10 or later, install the Observatory and inspect the synthetic fixtures.

~~~sh
python -m pip install ./tools/gpu-dvfs-observatory
gpu-dvfs operating tools/gpu-dvfs-observatory/synthetic-amd.jsonl
gpu-dvfs operating tools/gpu-dvfs-observatory/synthetic-nvidia.jsonl
~~~

The AMD mock returns 700 mV on VDDGFX and lacks a current sensor. The NVIDIA mock returns a cumulative 18,000 mJ. A single counter value gives no interval energy. Neither fixture characterizes hardware.

## Discovery on an authorized Linux host

Use the [vendor installation instructions](README.md). Substitute amd for nvidia on ROCm. Run discovery outside scored work. Keep the resulting files private since they contain hardware identifiers.

~~~sh
gpu-dvfs capabilities --vendor nvidia --device 0 --format json > probe.jsonl
gpu-dvfs monitor --vendor nvidia --device 0 --duration-s 10 --interval-ms 100 > ordinary.jsonl
gpu-dvfs operating ordinary.jsonl --probe probe.jsonl
gpu-dvfs monitor --vendor nvidia --device 0 --diagnostic --duration-s 10 --interval-ms 250 > diagnostics.jsonl
gpu-dvfs operating diagnostics.jsonl
~~~

The optional probe must be one earlier snapshot on the same boot, vendor, index, UUID, driver, device name and library value. Preserve firmware from the capability record. Collect again after resets or driver changes. The summary retains input SHA-256, native call maxima, start gaps, status counts, and counter warnings. Unavailable identity limits interpretation. Do not join wall time across hosts without measured alignment.

## Sensor matrix

| Observation | NVIDIA NVML | AMD SMI |
|---|---|---|
| Device context | UUID, driver, NVML, optional VBIOS | Device UUID, driver, library, optional VBIOS |
| Temperature | GPU °C and optional memory field with per-field status | Edge, optional hotspot and memory in °C. A missing edge reading stays missing |
| Frequency | SM, memory and optional graphics MHz | Graphics and memory MHz. Min/max are limits |
| Limits and activity | Configured mW cap, performance state and clock event mask | Mode-dependent cap, performance level, optional metrics throttle mask when returned. Unknown cap units prohibit conversion |
| Power | Device mW. Ampere except GA100 and newer can report a one-second average | Current and average socket W separately. Neither establishes whole-system demand |
| Energy | Optional device mJ counter | Accumulator counts times reported µJ/count. Retain native timestamp |
| Voltage | No portable query bound for RTX, Hopper or Blackwell in this adapter | Probe VDDGFX and VDDBOARD mV independently. AMD documents board sensing for MI300+ where supported |
| Current | No generic rail-current query bound | No generic rail-current query bound. CURRENT selects a present voltage reading, not amperes |

See [NVML device queries](https://docs.nvidia.com/deploy/nvml-api/latest/api/group__nvmlDeviceQueries.html), [NVML field IDs](https://docs.nvidia.com/deploy/nvml-api/latest/api/group__nvmlFieldValueEnums.html), [AMD SMI Python API](https://rocm.docs.amd.com/projects/amdsmi/en/docs-7.0.1/reference/amdsmi-py-api.html) and [Linux AMDGPU monitoring](https://docs.kernel.org/gpu/amdgpu/thermal.html). A switch voltage, requested voltage curve, power limit and GPU core voltage describe different quantities. No supported current measurement is established here for a specific board. Never divide board watts by an unrelated rail voltage.

## Interpretation and controls

Each [field](gpu_dvfs/sample.schema.json) retains its binding, raw value, unit, sensor scope, entry/exit nanoseconds, status and error detail. Missing values are null. A native success is a reported value, including a possible zero. In the summary, measured denotes successful reads. Supported but uncollected requires a matching successful probe and absence from the entire trace. Native unsupported and permission denied remain distinct. Missing bindings, absent APIs and errors leave support unknown. A disabled setting or permission failure is not permission to elevate privileges.

Units express encoding. Physical resolution, accuracy and internal update period remain unknown unless separately established. Preserve repeated values. Reject counter decreases for energy arithmetic until rollover or reset is resolved. The summary never grants energy eligibility. A clock decline alone cannot diagnose throttling. Require aligned reason transitions, temperature and power limits, matched work, kernel boundaries and timing controls.

For each vendor run three separate four-pair AB/BA contrasts with [overhead.py](overhead.py). Compare no observer against standard power, standard against expanded diagnostics, then expanded against detailed profiling. Freeze output, request schedule, runtime, hardware, warmup, start conditions and duration. Keep failures. Compare maximum query time and sampling gaps to scheduled deadlines alongside paired elapsed time, qualification and independent energy evidence. A slow call can coincide with a gap without causing it. Never insert the diagnostic counter loop into a scored power-only window. Use a separate unscored run for diagnostics whenever observer interference is possible. Validate against [the existing hardware protocol](VALIDATION.md) before recommending collection settings.
