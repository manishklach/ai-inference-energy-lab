# Measurement qualification and AMD cross-vendor readiness

**Public methods update · 21 December 2026.** This is a research plan and disclosure boundary, **not a verified physical energy-saving result**. See the [claim ledger](research-progress.md#public-claim-ledger) for published evidence. Private traces, proprietary datasets, provider receipts, and unpublished experiment outcomes are not included.

## Measurement before optimization

A lower reading from a power sensor does not establish lower inference energy. Before accepting a comparison, separately validate sampled-power integration, device energy counters, sample coverage, polling interference, clock alignment, thermal and P-state stability, and energy-window boundaries including idle tails.

Use matched workloads and balanced order, with same-policy repeats to quantify noise. Keep quality, signed-number correctness, negative controls, first-token and completion deadlines, and peer queue effects fixed. Report **gross joules per qualified answer** only when both meter and qualification gates pass. If the denominator is zero or energy is invalid, withhold JQA. Never turn an invalid window into a positive claim by relaxing thresholds retrospectively.

## Research questions

| Track | Question | Evidence needed |
|---|---|---|
| Instrumentation | Does monitoring itself affect latency or energy readings? | Baseline, wake-only, and sensor-polling controls; matched repeats |
| Idle and transitions | Where is energy spent across warmup, prefill, decode, queue gaps, and tails? | Aligned device/service boundaries and whole-window accounting |
| Phase-aware power | Can supported clock or power settings reduce energy without hurting service? | Measured transition overhead, valid controls, quality and deadline gates |
| Scheduling | Can batching or admission decisions improve useful work per joule? | Whole-queue results, including isolated requests and affected peers |
| Cross-vendor | Can identical evaluation contracts run on NVIDIA and AMD? | Explicit device capabilities, equivalent workload definitions, telemetry validation |

These are hypotheses, not product capabilities or validated savings. A negative or inconclusive result is a valid outcome.

## AMD readiness

Prepare ROCm-compatible harnesses and telemetry capability checks while AMD Instinct hardware is unavailable. MI300X and MI325X are relevant targets for modern data-center inference. MI250X or MI210 may be useful for compatibility smoke tests, **not as substitutes for MI300X performance**. A provider listing is not proof of actual provisioning. Do not claim an NVIDIA-versus-AMD efficiency ranking until independently qualified physical evidence exists on both devices.

## Claim and privacy boundary

Classify findings as **verified**, **promising but unconfirmed**, **inconclusive/withheld**, **rejected**, **synthetic**, or **not tested**. Publish only reviewed methods, code, schemas, and synthetic demonstrations. Keep physical raw data, device fingerprints, private workloads, and unpublished optimization strategies private. Removing a release asset does not retroactively erase previously disclosed material.

This update introduces **zero new public physical measurements** and makes **no numerical energy-saving, cost-saving, or learned-controller claim**.

Further reading: [verification](../verification/README.md), [evaluation methodology](evaluation-methodology.md), [physical disclosure rules](physical-review.md), and [research progress](research-progress.md).
