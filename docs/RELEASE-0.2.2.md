# v0.2.2 · Qualified work, failure accounting and research evidence

AI Inference Power & Energy Lab measures what it costs to deliver a correct answer on time. This source release adds a standalone failure audit and a guided route from the CPU benchmark to the limits of the hardware evidence.

## Changes since v0.2.1

- **Failure accounting (#36).** Replay three synthetic attempts with a pinned, standalone checker. A startup failure and a late retry consume 70 seconds combined. Only one has a usage record. The audit separates estimated compute cost from recorded charges and leaves total failed-attempt energy unknown. The traffic workflow now checks documentation links and the failure example.
- **Quickstart (#37).** The README connects model evaluation, infrastructure operations and accelerator design to runnable examples. The display name now includes Power. The repository slug, Python distribution and CLI names are unchanged.
- **Research evidence (#38).** Five case studies cover scheduling, numerical divergence, prefill versus fixed-depth decode, host-buffer preparation and a stopped measurement. The inventory distinguishes GPU leases, windows, requests and CPU processes. Its six leases are a selected subset. The historical hardware studies cannot be independently replayed with the synthetic fixtures.
- **Architecture and contributions (#39).** The diagrams and capability map distinguish verified CPU operations, limited hardware validation, research prototypes and future systems. The roadmap describes which evidence would justify a model release, scheduler change or hardware hypothesis. The contributor guide includes CPU tests and sensor error cases.

## Reproduce the release

Use a fresh Python 3.10+ virtual environment in the root of the v0.2.2 source checkout. Keep the examples and audit scripts alongside the installed packages. Choose unused output paths.

~~~sh
python -m pip install . ./tools/gpu-dvfs-observatory
python -m pip check
energy-bench freeze bursts plan.json
energy-bench run plan.json bundle
energy-verify bundle --pin f64f0549d052f1355d1f03ddafc7af7a60beaccb9fbb4af9def6ba695c6ecd83
python -I tools/audit_traffic.py bundle
python -I tools/audit_failure.py
python -I -m gpu_dvfs.cli coverage tools/gpu-dvfs-observatory/synthetic.jsonl
python -m unittest discover -s tests
python -m unittest discover -s tools/gpu-dvfs-observatory
~~~

Set the environment variable `TRAFFIC_WALL=1` before running the tests to include the optional 54-second scheduler exercise. See [contributor instructions](../CONTRIBUTING.md).

**Expected result.** All nine simulated requests complete. Three qualify, five miss only the deadline and one is both late and incorrect. The 18-second window includes 48 simulated joules in the idle tail. The full 180 simulated joules divided by three qualifying answers gives 60 simulated J per qualified answer. The service and correctness failures are intentional. The independent auditor verifies the accounting.

## Compatibility and scientific limits

The CPU path needs no GPU, model weights or account. The optional Qwen path still requires compatible NVIDIA hardware and the [pinned Linux environment](../README.md#run-on-an-nvidia-gpu). NVIDIA and AMD Observatory sensor availability varies by device and driver. One synthetic observation cannot establish sampling continuity or usable energy.

No scoring thresholds, arrival rules, inference kernels or historical verdicts changed. Replaying a digest verifies consistency with the pinned artifact. It does not calibrate a physical meter. No private traces, trained policy, autonomous device control or new GPU measurement ship here.

[Research progress](research-progress.md) · [Capability evidence](product-capabilities.md) · [Previous release](RELEASE-0.2.1.md)
