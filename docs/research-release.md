# From useful answers to energy decisions

Public methods · December 2026

**More Intelligence per Watt — measured, verified, and continuously improved.** The 100× vision is a research target. A defensible multiplier requires matching task difficulty, quality, deadlines and energy boundaries across independently repeated workloads. We have no 100× result to announce.

## Run the decision exercise

From the repository root with Python 3.11, run `python tools/release_example.py`. It uses the standard library and synthetic inputs. In a matched 100-task example the candidate draws 10% fewer joules. Only 85 tasks qualify against a floor of 95, so the service gate blocks it. The ratio moves from 10.53 to 10.59 J per qualified answer. A separate example with incomplete coverage returns null for the candidate ratio. No hardware is involved.

Then [install the read-only Observatory and check a capture](platform.md#reproduce-one-boundary-on-cpu). The coverage check detects inconsistent boot identities. A continuous clock does not independently establish sensor accuracy. The [inference harness](../README.md) and Observatory are the runnable public tools. The research components below describe evaluation methods. There is no public production optimizer or hosted evaluation service in this release.

|Research area|Decision|Next reading|
|---|---|---|
|EnergyEval|Does the change preserve exact or rubric-qualified work within its service envelope?|[Release gate](publications/release-gate.md)|
|Memory Intelligence|Was data allocated, copied, cached or actually transferred across a measured boundary?|[From NAND to GPU compute](publications/storage-to-silicon.md)|
|Research Intelligence|Which evidence supports a finding and which competing explanations survive?|[Knowledge and provenance](publications/scientific-knowledge.md)|
|Digital Twin|Does the new workload have independent support for a prediction interval?|[Prediction limits](publications/prediction-boundaries.md)|
|EnergyPilot|Would a fixed alternative have met every constraint on held-out work?|[Policy limits](publications/decision-intelligence.md)|

## Verify the cheaper answer

A service needs exactly one integer count. You see 7 W at the start of a two-second request. The reference used 20 J for a correct response. Would you change the serving policy?

![Three synthetic trials. Reject a string value, abstain on missing power coverage, and replicate only the correct integer with both samples.](figures/answer-gates.svg)

Run `python tools/discovery_example.py` from the checkout root with Python 3.11. This [standard-library exercise](../tools/discovery_example.py) produces three JSON records. Every record keeps deployment disabled.

| Response | Endpoints in W | Gross energy | J per qualified answer | Next step |
|---|---|---:|---:|---|
| `{"count":"12"}` | 7, 7 | 14 J | Undefined | **REJECT** the response. An integer is required. |
| `{"count":12}` | 7, missing | Unknown | Unknown | **ABSTAIN** on energy. Restore endpoint coverage. |
| `{"count":12}` | 7, 7 | 14 J | 14 | **REPLICATE** with both serving orders on independent installations. |

For this constant-power fixture, the trapezoid is `E = (P₀ + P₁) × Δt / 2`, where each power is in watts, elapsed time is in seconds and energy is in joules. The candidate’s `(7 + 7) × 2 / 2 = 14 J` is 6 J below the reference. A tie or increase returns `NO_GAIN`. A known wrong answer still fails when the meter is incomplete.

For a batch, divide **all** window joules by the count of qualified answers. Include failed attempts in the numerator. With zero successes the ratio is undefined. With a missing endpoint, do not extrapolate the first sample. Real traces also need a bound on interior gaps, a known sensor scope and calibration. This example checks fixed control tokens and JSON separately. A deployed evaluator needs to bind both to the same response and enforce deadlines.

### Where did the time go?

When a cache restore gets faster, trace the read, host allocation, first write, device copy, wait and decode. A shorter queue alone can improve first-token latency. Compare resident state, a host copy and a storage-backed restore with matched arrivals and thread budgets. Record faults, copy events and synchronization. Logical cache size alone cannot establish link traffic or host energy.

Suppose preparing the buffer pool costs 600 ms and each reuse saves 40 ms. The first break-even occurs at `ceil(600 / 40) = 15` reuses. The first strict gain is at **16**. This assumes a constant positive saving without evictions. Recheck under contention and measure host and accelerator energy before claiming system savings.

[Review phase boundaries](publications/phase-energy.md) · [Trace storage and memory](publications/storage-to-silicon.md) · [Verify the evidence](publications/verification.md) · [Try a recorded example](evaluation-methodology.md#outcome-lab)

## Changes and adoption

* A [methods map](platform.md) connects qualified work, architecture, telemetry and inference traces. The [publication index](publications/README.md) remains the canonical catalog.
* The [architecture exercise](publications/architecture-aware-efficiency.md) separates model compatibility from performance. The [trace exercise](publications/execution-traces.md) keeps failures and retries inside the measurement boundary.
* The [memory exercise](publications/memory-boundaries.md) distinguishes logical KV bytes from device traffic. Follow it with the three storage exercises before estimating a residency crossover.
* Keep original sample files when upgrading. A cross-boot capture can now be rejected. Split only at documented measurement boundaries and preserve the rejected input. Never discard failed windows to improve an aggregate.

## Release limits

Use synthetic examples to check arithmetic. Validate workloads, rights, meter calibration and policy support independently before acting on any recommendation. No private trace bundles, deployment credentials, firmware controls or rights to third-party weights are included. The [dataset guide](research-datasets.md) describes evidence boundaries. The [roadmap](research-roadmap.md) describes future work.
