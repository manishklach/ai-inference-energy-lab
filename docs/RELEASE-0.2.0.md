# Public benchmark 0.2.0

**Source release for CPU replay.** Install from the v0.2.0 tag. No PyPI upload is required. The public reference bundle is virtual. No result in it measures accelerator performance.

## Install and inspect

Use a fresh Python 3.10+ virtual environment from a trusted checkout at tag v0.2.0. POSIX example from the repository root.

~~~sh
python -m venv .venv
. .venv/bin/activate
python -m pip install .
python -m unittest discover -s tests -v
energy-bench freeze bursts plan.json
energy-bench run plan.json trial
energy-verify trial --pin f64f0549d052f1355d1f03ddafc7af7a60beaccb9fbb4af9def6ba695c6ecd83
python -I tools/audit_traffic.py trial
~~~

On Windows use the virtual environment's Scripts directory. No GPU packages are imported for these commands. TRAFFIC_WALL=1 enables an additional 54-second wall-clock integration test. The [protocol](traffic.md) defines all deadlines, arrival rules and measurement exclusions. Outputs require fresh paths. Preserve the reported pin separately.

## Changes to measurement and verification

The CLI supports open-loop burst and evenly spaced schedules plus a closed-loop back-to-back control. It retains queue time, drain behavior and idle-tail costs. Request-level results separate correctness from service. See the [worked example](../README.md#run-the-cpu-benchmark).

The inclusive 10% agreement check now uses rational arithmetic before rounding the displayed integral. A 162 J counter and 178.2 J integral pass at the limit. Reducing the counter by 1 mJ must fail. The Observatory checker requires an integer native success code. Boolean false and floating zero cannot establish a valid reading.

Run the optional integration check and the separate Observatory suite from the same checkout. Install both distributions into a fresh environment and run the console tools outside the source directory as a packaging check.

~~~sh
TRAFFIC_WALL=1 python -m unittest discover -s tests -v
python -m pip install ./tools/gpu-dvfs-observatory
python -m unittest discover -s tools/gpu-dvfs-observatory -v
~~~

## Changes and compatibility

* EnergyEval has an executable one-digit task with a frozen input order, token oracle and service rules. Inspect each request in the report. A correct but late result does not qualify. Worker failure cancels the remaining queue, retains partial outputs and invalidates efficiency.
* The evidence path writes canonical workload, trace, decision and hash manifest files. The installed verifier reconstructs decisions. A separate standard-library program checks the published example with a fixed digest and independent arithmetic.
* Legacy input remains one prompt per line through qwen-burst or harness.py. Optional --prefix-length and --prefix-capacity enable the bounded engine-local cache. Reset by creating a new process. Compare token parity and finish flags before accepting a cache change. Cache use is disabled for the traffic protocol. Optional fine decode buckets and fused graph capture now select the requested graphs. Default decoding is unchanged. Internal indexed prefill, packed upload, early budget, tail projection, fused update and fast-store branches remain experimental. They are outside the new protocol.
* --device selects a visible CUDA ordinal. The metered CLI resolves NVML by UUID. NVML shutdown and sampler cleanup run on errors. Legacy counter fields remain descriptive. The traffic command separately checks sampled power. The legacy raw board observation now records power with call timing and status. For clocks, limits and temperature use [Observatory](../tools/gpu-dvfs-observatory/README.md). Its explicit capability snapshots add native energy counter status without adding counter reads to the monitoring loop.

| Path | Compatibility | Evidence in this version |
|---|---|---|
| CPU fixture and replay | Python 3.10+, standard library after install | Local Windows CPU installation and test. Linux CI defined |
| Qwen GPU | [Pinned Linux CPython 3.12 CUDA 12.8 setup](../README.md#run-on-an-nvidia-gpu), dedicated full NVIDIA device | Prospective. No GPU run of the new CLI |
| NVIDIA and AMD Observatory | Linux with matching vendor bindings | CPU-injected API tests. [Bounded hardware protocol](../tools/gpu-dvfs-observatory/VALIDATION.md) pending |
| AMD model execution | Requires a separately validated ROCm runtime | Unsupported by this Qwen path |

For GPU installation keep the pinned FlashAttention wheel matched to Python, PyTorch, CUDA and ABI. The qwen extra alone does not install that binary. Do not substitute another ABI to bypass an import error. The board meter is optional and cannot measure host or facility energy.

## Validation and remaining hardware work

Local CPU checks covered the traffic harness, injected Observatory interfaces, clean installation and independent fixture replay. Hosted CI was not run for this integration. The bundled example has 3 qualified requests, 5 late only and 1 both late and incorrect. The 180 simulated joules include 48 during the idle tail.

Run a separately authorized physical pilot before making any GPU compatibility or efficiency claims about the new path. Keep runs private until distribution rights, provenance, prompts, outputs, machine identifiers and research IP have been reviewed. The earlier traffic case study remains a summary without a public raw bundle.

The digital twin, EnergyPilot, memory and storage methods are research directions. This package neither learns a policy nor changes hardware settings. Prioritize a reproducible measured bundle before expanding the publication catalog.

Optional [offline kernel census](kernel.md) with source pinning and overlap accounting. No GPU validation or phase attribution is implied.

## Offline diagnosis

[Diagnose the bundled example](autonomous-research.md) with a trusted manifest pin. This optional offline command returns traffic-diagnosis/1 with disjoint failure counts and follow-up questions. It makes no hardware changes. The [architecture](platform-architecture.md) and [workstream review](product-roadmap.md) distinguish public tools from research directions. No hosted coordinator, production recommendations or hardware measurements are included.
