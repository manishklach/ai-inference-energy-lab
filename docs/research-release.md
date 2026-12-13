# From useful answers to energy decisions

**Methods v1.0.0-rc.1** | [Discovery exercise](publications/discovery.md)

Use a clean checkout of the candidate with Python 3.11. No installation or device is needed for this exercise. Run python tools/discovery_example.py from the root. Expect REJECT, ABSTAIN and REPLICATE. Run python -m unittest discover -s tools/gpu-dvfs-observatory for the adapter controls. The new exercise reuses the existing synthetic quality, meter and comparison examples. No data migration is required.

Public methods release candidate · December 2026 · Pending owner review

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

## Changes and adoption

* A [methods map](platform.md) connects qualified work, architecture, telemetry and inference traces. The [publication index](publications/README.md) remains the canonical catalog.
* The [architecture exercise](publications/architecture-aware-efficiency.md) separates model compatibility from performance. The [trace exercise](publications/execution-traces.md) keeps failures and retries inside the measurement boundary.
* The [memory exercise](publications/memory-boundaries.md) distinguishes logical KV bytes from device traffic. Follow it with the three storage exercises before estimating a residency crossover.
* Keep original sample files when upgrading. A cross-boot capture can now be rejected. Split only at documented measurement boundaries and preserve the rejected input. Never discard failed windows to improve an aggregate.

## Release limits

Use synthetic examples to check arithmetic. Validate workloads, rights, meter calibration and policy support independently before acting on any recommendation. No private trace bundles, deployment credentials, firmware controls or rights to third-party weights are included. The [dataset guide](research-datasets.md) describes evidence boundaries. The [roadmap](research-roadmap.md) describes future work.
