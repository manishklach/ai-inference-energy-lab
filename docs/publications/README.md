# AI Inference Power & Energy Lab publications

**[Start with the executable benchmark](../traffic.md)**. Reproduce the CPU fixture first. The next evidence milestone is a reviewed physical run. The articles below provide interpretation and context.

[Intelligence Efficiency Playbook](../playbook/README.md) · Choose a design decision, check the evidence and test the trade-offs.

## Three reading paths

* **Model developers** — [Release gate](release-gate.md) joins [useful work](useful-answer.md) to [verification](verification.md). Proposed case study asks when faster decoding changes the answer.
* **Operators** — [Failure replay](../gpu-failure-intelligence.md) is the worked example for [failed work](failed-work-accounting.md) and [startup boundaries](deployment-failure-boundaries.md). Proposed case study follows one failed request through a retry and an idle tail.
* **Accelerator teams** — [Memory boundaries](memory-boundaries.md) and [storage paths](storage-to-silicon.md) support one proposed study separating KV transfers from kernel time.

Use these as entry points. The linked essays retain their original citations. Each proposal needs releasable evidence before publication.

[Evaluation principles](../evaluation-principles.md) | [From task contract to an efficiency claim](../evaluation-methodology.md)

[Which inference traces belong in a training set?](scientific-training.md)

[Execution assurance and synthetic CPU controls](execution-assurance.md)

[Methods and CPU walkthrough](../research-release.md)

Read [The Energy Cost of Moving Intelligence](storage-to-silicon.md), a three-part series on storage, KV transfer and residency.

Follow the [ten-part platform reading path](../platform.md) or start with [memory traffic](memory-boundaries.md) and [digital twin validation](prediction-boundaries.md).

These engineering articles explain how to design and interpret inference energy experiments. The existing [public findings](../../README.md#findings-from-gpu-inference-lab) remain the source for the two published case studies. This series adds measurement methods, analytical examples and open research questions.

| Article | Engineering decision |
|---|---|
| [From AI execution traces to verifiable intelligence efficiency research](execution-traces.md) | Account for retries, overlapping work and missing outcomes. |
| [From GPU measurements to scientific knowledge](scientific-knowledge.md) | Determine what a reproduced measurement can support. |
| [Understanding GPU DVFS](understanding-gpu-dvfs.md) | Relate clock and power observations to inference behavior. |
| [How long does a GPU energy measurement need to be?](board-energy.md) | Select a window the telemetry can resolve. |
| [Choosing a denominator for inference energy](useful-answer.md) | Define which delivered work counts. |
| [Estimating prefill and decode energy from paired workloads](phase-energy.md) | Choose an estimand and distinguish it from directly metered energy. |
| [Counting the quiet seconds in intermittent inference](intermittent.md) | Charge queueing and idle residency to a common observation horizon. |
| [When does a prefix cache repay its energy cost?](prefix-caching.md) | Test whether reuse repays priming, misses and residency. |
| [How to verify an inference energy claim independently](verification.md) | Separate successful replay from claim eligibility. |
| [Designing inference datasets that accelerator teams can use](accelerator-data.md) | Build transferable window-level labels and test for leakage. |

## Methods by research question

Start with the first article in each group. The remaining articles work through specific failure modes and controls. Numerical examples in these articles are illustrative unless linked to an existing public measurement.

### Qualification and evidence

- [Why AI Inference Evals Need Three Layers of Truth](three-layers-of-truth.md)
- [Why Inference Evals Must Distinguish Wrong Answers, Missing Evidence, and Corrupted Evidence](failure-or-missing-evidence.md)
- [Finding the Right AI Evaluation Metrics Through Real Execution Traces](finding-evaluation-metrics.md)
- [Building a Verifiable Evaluation Harness for AI Agents and Inference Infrastructure](verifiable-evaluation-harness.md)
- [Where did an inference run fail?](deployment-failure-boundaries.md)
- [Building a Reproducible Release Gate for AI Inference Infrastructure](release-gate.md)

### Measurement and hardware

- [From native GPU counters to an auditable energy result](counter-replay.md)
- [Low-Power and Low-Voltage AI Inference: Opportunities and Measurement Challenges](low-power-inference.md)
- [Qualifying a Blackwell-class GPU for reproducible inference](blackwell-qualification.md)
- [Comparing inference efficiency across accelerator architectures](comparing-accelerators.md)

### Useful work and deployment

- [More Intelligence per Watt: Measuring Useful AI Efficiency](intelligence-per-watt.md)
- [Accounting for failed and unfinished work in an energy benchmark](failed-work-accounting.md)
- [From GPU Power Telemetry to Qualified-Task Energy Evaluation](telemetry-to-task.md)
- [Why Faster Inference Is Not Always More Energy Efficient](faster-and-energy.md)
- [Evaluating Hybrid AI Models for Energy-Efficient Inference](hybrid-inference.md)
- [Measuring Intelligence Efficiency Across Open Models and AI Accelerators](open-model-frontiers.md)
- [Architecture-Aware Intelligence Efficiency: Evaluating AI Models Beyond Token Throughput](architecture-aware-efficiency.md)

### Agent traces and policy evaluation

- [Measuring a first response across an agent workflow](cold-start-agent-replay.md)
- [From Real Agent Traces to Reproducible GPU Inference Benchmarks](agent-trace-benchmarks.md)
- [From Inference Evaluation to Decision Intelligence: What Reinforcement Learning Can Teach Us](decision-intelligence.md)
- [Evaluating Useful Intelligence per Joule: From GPU Inference to Policy Decisions](rl-inference-energy.md)
- [From GPU Execution Traces to Research-Ready AI Infrastructure Datasets](research-ready-datasets.md)

## Editorial backlog

| Completed public milestone | Proposed follow-up | Evidence required for publication |
|---|---|---|
| Board meter and aggregate harness available | A worked replay of a power integral with irregular timestamps | Publishable synthetic fixture and independently checked arithmetic |
| Fixed-horizon traffic example documented | Reconstruct the queueing and energy boundaries of a service window | Openly licensed arrival fixture with explicit drain rules |
| Output-exactness example documented | A verifier exercise in which valid joule arithmetic accompanies an ineligible answer | Self-contained public fixture and reference decision |
| Cache accounting fields available in code | A notebook estimating cache payback under different reuse distributions | Labeled illustrative inputs or separately approved public measurements |

## Evidence access

Detailed experimental evidence is maintained privately. Selected datasets may become available under separate research or commercial licensing arrangements. Eligibility, scope and permitted uses are reviewed per request. Describe the measurement domain and intended use without including confidential prompts or customer data. [Request research data](../../README.md#private-evidence-and-access-requests)

## Evaluation workflows

| Decision | Read in order | Stop condition |
|---|---|---|
| Ship a model revision | [Release gate](release-gate.md) → [Frontiers](open-model-frontiers.md) → [Architecture](architecture-aware-efficiency.md) | Missing tasks, invalid baseline or untested placement |
| Compare accelerators | [Comparison design](comparing-accelerators.md) → [Telemetry](telemetry-to-task.md) → [Verification](verification.md) | Incompatible measurement boundaries or incomplete windows |
| Evaluate a new policy | [Trace quality](agent-trace-benchmarks.md) → [Decision intelligence](decision-intelligence.md) → [Offline evaluation](rl-inference-energy.md) | Missing alternative actions or assignment probabilities for propensity weighting |

Keep separate records of source integrity, service qualification and measurement support. An authentic failed run can be useful evidence for a deployment decision.
