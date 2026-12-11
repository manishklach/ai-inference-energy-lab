# GPU DVFS Observatory

Inspect clocks, operating state, power and sensor availability for a selected GPU. Python 3.10+, MIT license. From the repository root, install with `python -m pip install './tools/gpu-dvfs-observatory[nvidia]'` for NVIDIA. For AMD, install AMD SMI using the instructions for the installed ROCm release and install `./tools/gpu-dvfs-observatory` in the same Python environment. The supported research target is a Linux host with vendor drivers. CPU tests require neither binding.

    gpu-dvfs inspect --vendor nvidia --device 0
    gpu-dvfs capabilities --vendor amd --device 0 --format json
    gpu-dvfs monitor --vendor nvidia --device 0 --interval-ms 100 --duration-s 10 > trace.jsonl
    gpu-dvfs export trace.jsonl validated.jsonl --format jsonl

Run a smoke test on any CPU using `gpu-dvfs export tools/gpu-dvfs-observatory/synthetic.jsonl sample-copy.jsonl`. The destination must be new. Export validates each record and reports the output byte hash. The included [synthetic capture](synthetic.jsonl) includes a successful zero clock and unavailable sensors. [Schema](gpu_dvfs/sample.schema.json) · [Research guide and troubleshooting](../../docs/gpu-dvfs-observatory.md).

For contributors, run `python -m unittest discover -s tools/gpu-dvfs-observatory -v` from the root. Add a native call, documented unit and scope, then test success, zero and a vendor error using an injected binding. Keep exports compatible or introduce a new schema version. Submit hardware validation with driver, library and device scope, after redacting identifying data.

Capability snapshots can query supported AMD VDDGFX and VDDBOARD voltage metrics. Each optional field carries its native status, units, timing and rail. A missing reading leaves voltage unknown. The standard monitoring path retains its existing call schedule. Record operator-requested ranges in the experiment configuration; observed clocks may differ under firmware policy. A reported power-limit range describes capability. Setting or restoring a limit is a separately authorized experiment on an exclusive device. [Low-power measurement methods](../../docs/publications/low-power-inference.md)
