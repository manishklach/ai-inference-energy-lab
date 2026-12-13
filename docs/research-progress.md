# Research progress

[Product roadmap and evidence gates](product-roadmap.md) · [Public capability map](product-capabilities.md)

**[Start with the executable benchmark](traffic.md)**. Reproduce the CPU fixture first. The next evidence milestone is a reviewed physical run. The articles below provide interpretation and context.

[Research release candidate and CPU walkthrough](research-release.md)

## Methods review, December 2026

The [CPU example](platform.md) checks a synthetic telemetry capture, including clock continuity. This draft adds a cross-boot rejection test. The [memory](publications/memory-boundaries.md) and [prediction](publications/prediction-boundaries.md) exercises show why traffic and generalization can remain unidentified. Neither establishes measured savings. For previously released findings see the [public summaries](../README.md#findings-from-gpu-inference-lab).

Update this page with each methods release. Record version, runnable command, reviewed evidence boundary, limitations and the next falsification test.

**More Intelligence per Watt — measured, verified, and continuously improved.**

The public project provides a runnable inference engine and tools for investigating the work a service delivers within a measurement window. A useful answer needs an output oracle and a deadline. Its energy cost needs a defined electrical boundary and a rule for failed or unfinished requests.

| Research pillar | Available today | Current question |
|---|---|---|
| Measurement science | [Board-energy methods](publications/board-energy.md) and [independent verification](publications/verification.md) | How long must a window be to resolve the work? |
| Hardware operating points | [Read-only GPU DVFS Observatory](../tools/gpu-dvfs-observatory/README.md) | Which clock and power changes are actually observable on a given board? |
| Inference runtime | [Engine, harness and published case studies](../README.md#findings-from-gpu-inference-lab) | When does batching or cache reuse repay its startup and residency cost? |
| Model efficiency | [Useful-answer qualification](publications/useful-answer.md) | Can a different model preserve task quality and deadlines? |
| Agent efficiency | [Intermittent service accounting](publications/intermittent.md) | Which inference, waiting and tool intervals belong to a complete task? |
| Decision intelligence | [Fixed policies and offline evaluation](publications/rl-inference-energy.md) | Which alternative actions have enough evidence for a comparison? |

## Open models and reproducible comparisons

The [open-model research](publications/hybrid-inference.md) asks how service quality changes with context and concurrency. EnergyEval starts with the same input tokens, deadlines and grading rules on each accelerator. A separate verifier can then recompute the outcomes from recorded events. GPU discovery alone does not demonstrate inference. Board telemetry needs time-aligned coverage before it can support a joules-per-qualified-answer estimate.

For [policy research](publications/rl-inference-energy.md), a useful trajectory connects the state visible at dispatch to the action, immediate result and eventual task outcome. Unknown assignment probabilities stay unknown. This limits conclusions about policies that were never tried. The [dataset methodology](publications/research-ready-datasets.md) keeps related runs together, preserves failures and distinguishes replay of saved evidence from fresh execution on another device.

## What can a reader verify?

| Question | Starting point | Limit |
|---|---|---|
| Can I reproduce a calculation? | [Irregular power samples](publications/counter-replay.md) | Agreement cannot establish meter accuracy. |
| Did a release lose qualified work? | [Release gates](publications/release-gate.md) | A signed result still depends on the oracle and workload. |
| Can we compare policies? | [Action support](publications/decision-intelligence.md) | A simulator needs independent testing before deployment. |
| Can I choose an accelerator? | [Model and accelerator frontiers](publications/open-model-frontiers.md) | Missing energy limits the comparison to shared service metrics. |

These are methods and worked examples. No new hardware ranking is reported. See the [dataset access guide](dataset-access.md) for evidence boundaries.

## Completed public milestones

The repository includes a local burst harness, caller-side streaming latency, an optional NVIDIA board-energy measurement path and a read-only Observatory for hardware telemetry. The publications cover energy boundaries, verification, cache payback, intermittent traffic and accelerator datasets. Reproduce the public examples with the configuration and limitations in the [README](../README.md) and the [publications index](publications/README.md).

## EnergyEval methodology

Freeze the workload, arrivals, policy identity and qualification oracle. Record each scheduled request, attempt and terminal status, including errors. Compare baseline and candidate across independent windows using compatible measurement boundaries. Reproduce arithmetic and integrity checks before asking whether the scientific claim is eligible. A signed artifact authenticates a statement; a physical measurement also requires a suitable reference and documented uncertainty.

## Dataset directions and next priorities

The [research dataset guide](publications/accelerator-data.md) explains how to keep whole workload windows together, avoid using future events as prediction inputs and distinguish recorded counters from modeled traffic. Detailed evidence is maintained privately. Selected data may be available under separate research or commercial terms. [Evidence access](../README.md#private-evidence-and-access-requests)

Priority questions are whether a policy still meets deadlines on held-out bursts, whether a proposed action was available at decision time, and whether the meter covers the same work in both arms. Read-only observations can motivate these experiments. Physical calibration, generalization to another device and policy improvement each require their own evidence.

## What a qualified-efficiency report should let an operator reproduce

Start with an arrival schedule, an output oracle and service deadlines. Keep failed requests in the service and energy window. Record the configuration decision separately from request outcomes so a future reviewer can tell which policy ran and which alternatives were actually available. A verifier needs the measurement domain, source hashes and a trusted signing identity to reproduce the verdict. The read-only GPU DVFS Observatory supplies device observations where supported. It cannot establish server-inlet joules or label a request as useful.

For an example of throughput and qualified-task energy giving different policy orderings, see [Evaluating Useful Intelligence per Joule](publications/rl-inference-energy.md). The example uses synthetic requests and energy totals. Private archives include service traces, telemetry and unsuccessful trials. Selected access is reviewed for research scope and licensing.

## Reliability across the deployment lifecycle

The [deployment failure guide](publications/deployment-failure-boundaries.md) walks through a synthetic fleet example. It separates startup failures from request timeouts and shows how a change in measurement boundaries affects energy per qualified answer. Detailed operational traces remain private. See [evidence access](../README.md#private-evidence-and-access-requests) for research inquiries.

## Reading three independent scorecards

Consider a synthetic open-model comparison. Two fixed scheduling policies each receive ten identical tasks. Nine and eight answers respectively meet both the output rubric and the deadline. Each serving window reports 90 board joules. Dividing by qualified work gives 10 and 11.25 reported board joules per qualified answer. Keep all failed work in each numerator. One pair cannot establish a repeatable advantage.

| Question | Evidence to reconstruct | When to withhold a conclusion |
|---|---|---|
| Is the trace complete? | Bind model and tokenizer revisions, arrivals, token IDs, stream timestamps, tool events and terminal outcomes to a signed manifest. | A collector error leaves a gap. An optional explanation channel may be absent without invalidating observed tokens. |
| What is measured? | Regrade outputs, check coverage, compare integrated power with counter deltas and verify clock alignment. | Agreement between related sensors does not establish physical accuracy. With incomplete coverage, withhold the energy ratios even if service can be graded. |
| Which policy questions can we answer? | Reconstruct the dispatch state, constraint, action and subsequent outcome. Keep repeated tasks in the same dataset split. | A controlled comparison of two fixed policies cannot establish the value of an unobserved action. Missing selection probabilities stay unknown. |

An independent reviewer should obtain the public key and expected manifest digest separately, verify the signature, then rebuild the scorecards from original events. A signature alone cannot establish a correct grade. Keep emitted explanations separate from engineering notes and observed actions. None of these provides a complete record of internal computation.

## Reproduce a measurement check

The [offline coverage example](../tools/gpu-dvfs-observatory/README.md#offline-coverage) validates a synthetic capture without a GPU. A successful clock read and an unsupported sensor can occur in the same sample. The output preserves both statuses. It leaves energy eligibility unknown because the file alone cannot establish a complete workload interval.

Use the [evaluation workflows](publications/README.md#evaluation-workflows) to choose the next check. Matching two implementations can establish agreement even when both give a wrong answer. Check each against an independent task oracle.

## From a measurement to a claim

The [synthetic research walkthrough](publications/scientific-knowledge.md) connects replay, architecture compatibility, phase boundaries and policy choices. The engine, public methods series and read-only collector provide starting points for independent work. Priorities include distinguishing queue time from runtime execution, testing policy comparisons on independent groups and reporting when a phase is too short for the instrument. A successful replay cannot establish calibration or authorize deployment.

### Publication review

Classify each submission as a method, progress update, approved finding, limitation or open-source example. For a finding, require a scoped claim and reproducible analysis, complete evidence, a confidentiality and IP review, dataset and provider permission, and explicit owner approval for the exact text. Keep restricted material out of public diffs and discussions. A new measurement or changed claim reopens review.
