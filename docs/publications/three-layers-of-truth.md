# Why AI Inference Evals Need Three Layers of Truth

AI Inference Energy Lab · 10 December 2026

A serving team changes its batching policy. The benchmark finishes sooner, every answer passes its test, and a colleague reproduces the reported joules from the saved readings. Should the team conclude that the change saves energy in production? Three questions still matter. Did the program score the work it intended to score? Did the instrument measure the energy the report names? Would the old policy have consumed more energy serving the same traffic?

Model migrations, runtime updates and changes in accelerator architecture can alter all three answers. A longer output changes the work. A different sensor changes the electrical boundary. A different arrival pattern changes how often the device waits. **A correct computation does not guarantee a correct measurement, and a correct measurement does not guarantee a valid scientific conclusion.**

All numerical examples below are invented teaching examples. They describe no device, customer or lab run.

```mermaid
flowchart TD
    A[Inputs and execution records] --> S[Software truth]
    S --> SR[Which outcomes reproduce?]
    B[Instrument and electrical boundary] --> M[Measurement truth]
    M --> MR[Which physical quantity is resolved?]
    C[Workload allocation and controls] --> T[Scientific truth]
    SR --> T
    MR --> T
    T --> Q[Which comparison does the evidence support?]
```

Read the diagram from the question you want to answer. Checking an output format may require only the software branch. Claiming lower system energy per useful answer requires all three.

## Software truth: what did the service deliver?

Define the unit of work before timing it. A structured extraction task might require a valid JSON object, a particular invoice total, and a terminal completion. A parser can check the first condition; an independent answer key can check the second. Neither observes the third. For deterministic generation under a fixed tokenizer, comparing token IDs can locate the first divergence. For two models with different tokenizers, an application-level test often provides the more meaningful comparison.

Record enough of the request lifecycle to reconstruct the user's experience. Scheduled arrival and first token receipt determine user-visible time to first token if both use the same clock. Dispatch and first receipt omit time spent waiting for admission. Preserve expected requests, retries, deadlines and missing events. A run that loses slow requests can otherwise produce an excellent latency percentile.

**Synthetic example: a plausible answer with an incomplete trace.** A client schedules 19 requests. It records 19 parseable answer bodies and 18 terminal acknowledgments. All 19 bodies agree with the answer key. That supports the content assertion for the captured bodies. A claim of 19 confirmed completions still lacks one acknowledgment; a claim that the service definitely dropped the request would also go beyond the record. A second engineer should be able to reconstruct both counts. [Companion article on failure and missing evidence](failure-or-missing-evidence.md)

## Measurement truth: what did the instrument observe?

A board sensor, a server inlet meter and a facility meter answer different questions. CPU preprocessing, fans and power conversion may matter to the operator even if a particular device sensor excludes them. Name the electrical boundary and integration window, and state whether priming, queuing, idle time and draining the last request fall inside it.

Power is a rate. For constant power, energy in joules equals watts times seconds. For irregular samples, a trapezoidal estimate sums the average of successive power readings times the elapsed time between them. It assumes a path between observed points. Polling ten times during one sensor refresh can return ten copies of one value. A cumulative counter can advance in steps wider than a short operation. In either case, finer host timestamps cannot recover unobserved transitions. For phase attribution, also establish how host and accelerator clocks align, their drift, and the uncertainty in mapping a phase boundary onto a sensor reading. [Measurement-window methods](board-energy.md)

**Synthetic example: correct arithmetic from an inaccurate sensor.** Imagine a constant load held for 24 seconds. A gauge reports 65 W throughout, giving 1,560 J. An independently calibrated reference on the same feeds, synchronized to the same interval, reports 72 W with a ±1 W uncertainty for this example. Ignoring timing uncertainty here, the reference corresponds to 1,728 ±24 J. The 168 J discrepancy is larger than that stated reference uncertainty. Replaying the first integral exactly would reproduce the discrepancy. It would not explain its cause. Check scale, offsets, alignment and unmeasured feeds before identifying a faulty instrument.

Report the reference's calibration conditions, time alignment and uncertainty alongside repeatability. Two utilities that read the same sensor can agree perfectly while sharing its bias. Conversely, a wall meter that includes the host is an unsuitable calibration reference for a board-only claim unless the boundary difference is independently accounted for. [NIST guidance on measurement uncertainty](https://www.nist.gov/pml/nist-technical-note-1297)

## Scientific truth: what explains the difference?

```mermaid
flowchart LR
    W[Prompt mix and arrival schedule] --> X[Execution under each policy]
    P[Assigned policy and order] --> X
    X --> O[Quality and latency outcomes]
    X --> E[Energy over a declared boundary]
    W --> D[Definition of useful work]
    O --> D
    D --> C[Paired comparison]
    E --> C
    C --> L[Claim limited to tested conditions]
```

Changing the prompt mix can move both the energy numerator and the useful-work denominator. Matching hardware alone leaves that path open.

**Synthetic example: a throughput improvement that misses the service requirement.** Two policies deliver 3,600 tokens apiece. One takes 12 seconds and the other 9 seconds: 300 versus 400 tokens/s. The second policy really did deliver one-third more tokens per second in these windows. But suppose the service requires p95 time to first token at or below 750 ms, and the policies record 610 and 910 ms respectively. The faster batch policy misses the stated requirement. Report both observations. Dropping the slow requests before calculating throughput would redefine the service.

**Synthetic example: the workload mix reverses the conclusion.** Assume the following invented, exactly known joules per qualified answer for two prompt classes:

| Prompt class | Baseline | Candidate |
|---|---:|---:|
| Short | 2 J | 3 J |
| Long | 8 J | 9 J |

A baseline run with 25 short and 75 long answers averages 6.5 J. A candidate run with 75 short and 25 long answers averages 4.5 J. A headline comparison would favor the candidate even though it costs 1 J more in *each* class. With equal class weights the means are 5 and 6 J. A fleet forecast may legitimately use a different mix, but both alternatives need the same target population. More precise meters cannot fix unequal workload weights.

For a proposed optimization, freeze the workload, quality rule, service target and smallest meaningful effect in advance. Run baseline and candidate as a pair on the same inputs. Balance or randomize their order, restore comparable initial conditions, and record carryover such as temperature or cache state. Change one factor where practical. If a model, runtime and quantization all change together, the deployable combination can be compared; attributing the change to one component needs another experiment.

Estimate uncertainty across independently repeated **pairs**. A paired confidence interval describes variability under the study design. Thousands of tokens sharing the same thermal history are not thousands of independent replications. Report attempted and excluded pairs and why they were excluded. An interval narrow enough to exclude zero can still be too small an improvement to matter, and no confidence interval removes systematic sensor bias.

## Designing an evaluation that can disagree with its author

```mermaid
flowchart TD
    A[Declare task and decision criteria] --> B[Freeze workload and evaluator versions]
    B --> C[Run controls and both configurations]
    C --> D{Evidence sufficient for the question?}
    D -->|Yes| E[Grade outcomes and compare paired runs]
    D -->|No| F[Record unresolved observations]
    E --> G[Review scope and uncertainty]
    F --> G
```

Begin with deterministic checks when an expected outcome can be specified exactly. For an open-ended explanation, use a versioned rubric and human-labeled examples. If a semantic judge helps, test its decisions against blinded human review, retain disagreements, and check whether answer length or style shifts the labels. A judge can assess the relevance of prose; it cannot calibrate a meter.

Test the evaluation itself. A wrong but beautifully formatted invoice total should fail a content check. A correct answer with a missing acknowledgment should leave completion unresolved. An unchanged configuration under the same schedule provides a control for ordinary variability. Keep the evaluator version with its result so future rule changes do not silently change the meaning of an earlier comparison.

```mermaid
flowchart LR
    A[Observe a disputed outcome] --> B[Construct a shareable test case]
    B --> C[Check known good and known bad controls]
    C --> D{Independent reviewer agrees?}
    D -->|Yes| E[Version the evaluation and rerun]
    D -->|No| F[Investigate ambiguity]
    F --> B
    E --> A
```

The review step matters because encoding an incident as a permanent test also encodes an interpretation of what went wrong. A corrected test should retain its rationale and identify which old comparisons need reconsideration.

## Where existing tools fit

MLCommons provides a public power benchmarking methodology. OpenTelemetry supplies a vocabulary for connecting spans into traces. NVIDIA NVML and AMD SMI expose hardware-management and telemetry interfaces; available readings depend on the device and deployment. Serving frameworks expose runtime metrics, and evaluation platforms can record task scores and human judgments. These sources help answer different parts of the same question. Using them does not itself establish calibration, endorsement or formal benchmark compliance. [MLCommons Power](https://mlcommons.org/working-groups/benchmarks/power/) · [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/) · [NVIDIA NVML](https://developer.nvidia.com/management-library-nvml) · [AMD SMI](https://rocm.docs.amd.com/projects/amdsmi/en/latest/) · [vLLM production metrics](https://docs.vllm.ai/en/latest/usage/metrics/) · [Langfuse evaluation](https://langfuse.com/docs/evaluation/overview)

For an accelerator architect, a useful next question is whether moving less data reduced joules at a fixed answer quality and latency, over an electrical boundary that includes the displaced work. For a serving engineer, it is whether the same benefit survives the arrival pattern users actually produce. **Useful intelligence per watt becomes an evaluable objective once we can say which answers counted, where the energy went, and how confidently the intervention explains the difference.** [Choosing an energy denominator](useful-answer.md)
