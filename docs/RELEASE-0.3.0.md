# v0.3.0 · Qualified answers, independent replay and board-power validation

**AI Inference Power & Energy Lab · More Intelligence per Watt**

How much energy does it take to deliver a correct answer on time? This release makes that question testable on a CPU, adds versioned GPU study tools and explains what evidence a physical efficiency comparison requires.

## Try the benchmark

Use Python 3.10 or newer in an activated virtual environment. The demonstration needs no GPU, model weights, cloud account or telemetry credentials.

~~~sh
git clone --branch v0.3.0 --depth 1 https://github.com/manishklach/ai-inference-energy-lab.git
cd ai-inference-energy-lab
python -m pip install .
python -I tools/demo.py trial
python -I tools/audit_traffic.py trial
~~~

Use a fresh directory name in place of `trial` for each new run. The [walkthrough](../tools/demo.py) freezes three bursts of three requests, executes them with a virtual clock and checks a separate copy for tampering. Inspect the plan, trace, report and manifest in the original directory.

| Expected result | Interpretation |
|---|---|
| 3 of 9 qualified | Five answers were correct but late. One was wrong and late. |
| 180 simulated J | The entire 18-second window counts, including 48 J of idle tail. |
| 60 simulated J per qualified answer | Divide gross energy by three. All nine requests contributed to the workload. |
| Service and correctness fail, replay succeeds | The evidence faithfully records a failing service. Both verifiers reject the changed copy. |

These are deterministic **synthetic** results. They demonstrate the accounting and verification rules. They do not measure a physical GPU.

## Changes since v0.2.2

### Benchmark and qualification

- The [traffic contract](traffic.md) supports scheduled bursts, evenly spaced requests, simultaneous arrivals and a closed-loop back-to-back control. Service timing starts at the due time, so waiting counts.
- [RTX-PUBLIC-01 and RTX-PUBLIC-02](rtx-public-01.md) freeze separate prompt formats. The second supplies an equation prefix and includes a CPU prompt check. Both require the correct single digit followed by EOS, a first token within 500 ms and completion within 1,000 ms.
- A zero qualification count leaves joules per qualified answer undefined. Missing or invalid energy evidence cannot support an efficiency result. The existing burst harness still reports energy per **completed** answer. Those denominators are different.

### Verification and failure preservation

The [standalone CPU audit](../tools/audit_traffic.py) reconstructs deadlines, exact answers and the power integral without importing the inference engine. For an independent replay, use a trusted checkout on a second machine and transfer the bundle separately. The synthetic burst manifest SHA-256 remains:

~~~text
f64f0549d052f1355d1f03ddafc7af7a60beaccb9fbb4af9def6ba695c6ecd83
~~~

The [RTX auditor](../tools/audit_rtx3090.py) separately checks versioned workload and token pins, window ordering, request records, board-counter deltas and integrated samples. Retain failed attempts. A trusted digest detects changed bytes. It cannot establish who collected them or calibrate a sensor.

### Post-window diagnostics

[RTX-PUBLIC-03](rtx-public-03.md) adds an optional `--guard` to the metered second protocol. It keeps the scored 18 seconds fixed and continues observing power for four seconds. Counter checks at +0.5, +1, +2 and +4 seconds test whether cumulative disagreement shrinks after work stops.

The [guard replay](../tools/replay_guard.py) checks a separate inventory pin and recomputes diagnostics using the capture analysis code. Guard energy never enters the primary score. A delayed reading cannot rescue an invalid window.

## Board-power research roadmap

[BOARD-REF-01 · Detailed experiment and equipment shortlist](board-power-validation.md) asks three questions independently.

1. **Internal validity.** Are workload, qualification, timing, coverage and energy arithmetic consistent?
2. **Physical accuracy.** How close is each estimate to a separate calibrated measurement of every slot and auxiliary power input?
3. **Decision precision.** Is uncertainty small enough to rank two policies while preserving answer quality and deadlines?

The proposed comparison examines Quarch QTL2312 with QTL2983, Powenetics V2, NVIDIA PCAT and a lab-based Yokogawa WT5000 setup. The protocol covers connector compatibility, synchronized voltage and current, reference uncertainty, polling overhead and conditions for withholding a claim. This work is unfunded. No equipment has been selected and this release includes no external calibration result.

## Scope and upgrade

- Existing CLI names and the original synthetic fixture remain compatible. Reinstall from the tagged checkout to use the new tools. Keep original study pins with their matching protocol.
- Physical capture requires a compatible NVIDIA environment and separate authorization. Follow the [GPU prerequisites](rtx-public-01.md). The [read-only Observatory](gpu-dvfs-observatory.md) has separate NVIDIA and AMD adapters. The RTX capture protocol does not validate AMD hardware.
- [Historical research summaries](research-progress.md) distinguish restricted observations from runnable examples. No private capture, customer trace, model weight or commercial dataset is bundled.
- See the [architecture](platform-architecture.md), [roadmap](product-roadmap.md) and [contributor checks](../CONTRIBUTING.md). Include the release, workload, boundary and public digest when reporting a discrepancy.

[Compare v0.2.2 with v0.3.0](https://github.com/manishklach/ai-inference-energy-lab/compare/v0.2.2...v0.3.0)