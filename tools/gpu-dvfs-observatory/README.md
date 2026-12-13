# GPU DVFS Observatory

[Electrical and thermal observability](OPERATING.md) includes offline fixtures and read-only diagnostics. Next gate is matched hardware validation of sensor scope, cadence and overhead.

Inspect clocks, operating state, power and sensor availability for a selected GPU. Python 3.10+, MIT license. From the repository root, install with `python -m pip install './tools/gpu-dvfs-observatory[nvidia]'` for NVIDIA. For AMD, install AMD SMI using the instructions for the installed ROCm release and install `./tools/gpu-dvfs-observatory` in the same Python environment. The supported research target is a Linux host with vendor drivers. CPU tests require neither binding.

    gpu-dvfs inspect --vendor nvidia --device 0
    gpu-dvfs capabilities --vendor amd --device 0 --format json
    gpu-dvfs monitor --vendor nvidia --device 0 --interval-ms 100 --duration-s 10 > trace.jsonl
    gpu-dvfs export trace.jsonl validated.jsonl --format jsonl

Run a smoke test on any CPU using `gpu-dvfs export tools/gpu-dvfs-observatory/synthetic.jsonl sample-copy.jsonl`. The destination must be new. Export validates each record and reports the output byte hash. The included [synthetic capture](synthetic.jsonl) includes a successful zero clock and unavailable sensors. [Schema](gpu_dvfs/sample.schema.json) · [Research guide and troubleshooting](../../docs/gpu-dvfs-observatory.md).

For contributors, run `python -m unittest discover -s tools/gpu-dvfs-observatory -v` from the root. Add a native call, documented unit and scope, then test success, zero and a vendor error using an injected binding. Keep exports compatible or introduce a new schema version. Submit hardware validation with driver, library and device scope, after redacting identifying data.

[Bounded validation, endpoint counters and polling overhead](VALIDATION.md)

## Offline coverage

From this directory with the package installed, run

    python -m gpu_dvfs.cli coverage synthetic.jsonl

The synthetic example has one observation spanning three illustrative nanoseconds. Its largest gap is null because there is no second start. The JSON includes the normalized export SHA-256 and per-field status counts. A successful zero value counts as a reading. Unsupported and absent fields remain separate.

Supply one sequential capture from one device and one host boot. Validation rejects overlapping rows and changes in recorded boot ID, vendor, device index or recorded UUID. Missing boot IDs cannot prove clock continuity. An unavailable UUID cannot establish physical identity. The span runs from the first call start to the final exit. A long interval may contain missing observations. Without a target cadence, workload boundaries and an independent energy check, energy eligibility remains null.
