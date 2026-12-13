# From a benchmark to a deployment decision

**Methods v1.0.0-rc.1** | [Discovery exercise](publications/discovery.md) | [Release guide](research-release.md)

The Discovery Engine is a research prototype. EnergyEval checks the task, execution assurance checks coverage and a read-only EnergyPilot proposal names the next comparison. The public example simulates this decision without a controller.

*Public methods map 1.0. The names below describe research responsibilities. The public checkout ships an inference harness and read-only Observatory. It does not ship a hosted decision service or an optimizer.*

A faster batch is useful only if the right answers arrive on time. When a rollout fails, a reviewer needs to know which inputs were attempted, which answers qualified, which measurements were valid and which change to test next.

```mermaid
flowchart TD
    W[Frozen tasks and deadlines] --> R[Engine and service harness]
    R --> E[EnergyEval: grade outcomes]
    O[Read-only GPU Observatory] --> V[Verify identity, time and meter scope]
    V --> M[Memory Intelligence: capacity and traffic]
    E --> G[Evidence Graph: sources and derivations]
    M --> G
    G --> F[Findings Registry: scoped conclusions]
    F --> T[Digital Twin: predict or abstain]
    F --> P[EnergyPilot: compare policies in shadow]
    T --> Q[Research Intelligence: next question]
    P --> Q
    Q --> A[Human review and authorization]
```

The diagram describes interfaces. An arrow never grants permission to change hardware. The Evidence Graph answers which bytes, versions and computations underlie a conclusion. The Findings Registry records the hypothesis, alternatives, uncertainty, failed replications and scope. Correcting a grader should create a new assessment linked to the original.

## A ten-part reading path

|Decision|Method|
|---|---|
|1. Choose a useful denominator|[Intelligence per watt](publications/intelligence-per-watt.md)|
|2. Decide which meter claim survives|[Three layers of truth](publications/three-layers-of-truth.md)|
|3. Separate prompt processing and generation|[Phase boundaries](publications/phase-energy.md)|
|4. Distinguish stored bytes from traffic|[HBM, SRAM and KV reuse](publications/memory-boundaries.md)|
|5. Check operator placement|[Architecture-aware evaluation](publications/architecture-aware-efficiency.md)|
|6. Trace conclusions back to inputs|[Scientific knowledge](publications/scientific-knowledge.md) and [execution traces](publications/execution-traces.md)|
|7. Evaluate a shadow policy|[Decision intelligence](publications/decision-intelligence.md)|
|8. Recognize unsupported predictions|[Digital twin validation](publications/prediction-boundaries.md)|
|9. Prepare independent groups|[Research-ready datasets](publications/research-ready-datasets.md)|
|10. Choose the next intervention|[Research roadmap](research-roadmap.md)|

## A synthetic deployment review

Two configurations process 100 tasks each. The baseline draws 1,000 board joules and qualifies 95 answers. A candidate draws 900 J and qualifies 85. That is 10.53 versus 10.59 J per qualified answer. Even if fewer tasks had improved the ratio, a minimum of 95 qualified answers would still block the release. If either measurement fails its coverage check, withhold the energy comparison and keep the service verdict.

The model team should inspect task-level errors. The serving team should separate queueing from execution. A hardware team should request traffic measurements before attributing the result to memory. An optimizer must retain the baseline until a controlled trial clears the same gates. This is how one experiment can support different decisions without producing a single composite score.

## Reproduce one boundary on CPU

Run from the repository root in a fresh Python 3.11 environment.

```sh
python -m pip install ./tools/gpu-dvfs-observatory
python -m unittest discover -s tools/gpu-dvfs-observatory -v
gpu-dvfs coverage tools/gpu-dvfs-observatory/synthetic.jsonl
gpu-dvfs export tools/gpu-dvfs-observatory/synthetic.jsonl sample-copy.jsonl
```

Use a new destination. Expect one observation, a 3 ns span, no measurable gap between starts and null energy eligibility. The hash identifies normalized rows. It cannot authenticate the source or calibrate a wattmeter.

## Review notes for this draft

The coverage command rejects changes in reported boot identity even if the second timestamp appears larger. Missing identifiers still limit interpretation. The reading path adds memory and prediction methods. All worked examples here are synthetic. No customer datasets or accelerator measurements accompany the methods. The [MIT license](../LICENSE) covers this project's licensed code. Check the terms for each runtime, model and dataset separately.

[Research progress](research-progress.md) | [Publication index](publications/README.md)
