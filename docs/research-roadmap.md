# Research roadmap

Next evidence gate is one consented board window, followed by independent reproduction. Paired stress tests and external calibration answer separate questions. [Run the challenge](../verification/README.md#one-window-challenge).

Challenge the service result with equal arrivals, independent board metering, memory transaction counters and an AMD port that preserves its distinct measurement boundary. [Explore a synthetic decision](evaluation-methodology.md#should-we-spend-longer-on-one-answer).

We are also exploring an [evidence-driven autonomous research loop](#autonomous-research-loop). We propose a human-supervised process for planning experiments, preserving execution context, independently checking results, and selecting the next informative question. Deployment and validation remain open.

## Research program at a glance

This is a **conceptual roadmap**, not a claim that the later stages have been achieved.

```mermaid
flowchart LR
    A["1. Qualify physical measurement"] --> B["2. Characterize prefill, decode and idle"]
    B --> C["3. Compare controlled power and scheduling policies"]
    C --> D["4. Reproduce energy benefit"]
    D --> E["5. Explore learned prediction"]
    A -. "AMD / ROCm portability" .-> F["Cross-vendor evidence"]
    B -. "Vision-language workloads" .-> G["Multimodal energy questions"]
    F --> D
    G --> C
    C -- "Failed quality or meter gate" --> H["Withhold claim and diagnose"]
    D -- "No repeatable benefit" --> H
```

See [the illustrated future energy-prediction study](#research-vision-learning-to-predict-inference-energy) for how a small model might eventually support energy and performance decisions. This work remains exploratory and depends on trustworthy physical evidence.

## EP19 prefix caching study

**Proposed study.** EP19 asks which changes to an enterprise inference service deliver more correct, on-time answers per joule and per dollar. We plan to start with prefix caching because it gives us a specific prediction we can test. The more often requests share an opening sequence of tokens, the more work the server could avoid repeating.

Imagine a team sending the same extraction rules with every invoice. The first invoice totals 120 dollars. The next totals 85 dollars. If the opening tokens match, the server can reuse the model’s stored attention state for those tokens, called the **key-value (KV) cache**. It still has to read the second invoice and compute its own answer.

![The first request processes the rules and invoice A. Two alternative runs on invoice B either recompute the rules or reuse their cached state. Both must return 85 dollars.](ep19-prefix-cache.svg)

The bottom two rows are alternatives for the same request. The amounts are illustrative. Reuse can reduce **prefill**, the work of processing input tokens before generation begins. Keeping that state in GPU memory can also crowd out other requests.

### How we would decide

1. **Replay the same traffic.** Hold the model, inputs, arrivals and deadlines fixed. Compare reuse disabled and enabled, counting the cost of filling the cache in the reuse run. Verify actual cache hits and repeat with unique prefixes as a control.
2. **Challenge correctness.** Change an invoice amount, revise a rule and switch tenants. Reject stale answers or information crossing tenant boundaries. Check whether other requests wait longer or miss deadlines.
3. **Find the break-even point.** Vary how often the instructions recur. Divide total board energy, including failed work and recovery, by the number of correct, on-time answers. Look for the lowest reuse count where the improvement repeats beyond measurement noise. Withhold the energy comparison when meters disagree beyond tolerance or no answers qualify.

Report latency, energy and cost separately. Faster prefill can free capacity while a fixed rental bill stays the same. A promising result would need to hold up on fresh documents and a second workload, such as support requests sharing a policy.

### From a trace to a recommendation

The same approach applies to batching, model selection and stopping unwanted generation. Each study starts with a trace and ends with an operator decision.

```mermaid
flowchart TD
    A["Replay an enterprise workload"] --> B["Trace delays and repeated work"]
    B --> C["Change one serving decision"]
    C --> D["Compare matched requests"]
    D --> E{"Quality, deadlines and isolation preserved?"}
    E -->|No| F["Reject and record the failure"]
    E -->|Yes| G{"Energy benefit replicated?"}
    G -->|No or unclear| H["Withhold savings claim"]
    G -->|Yes| I["Report operating range and cost impact"]
    F --> J["Choose the next test"]
    H --> J
    I --> J
```

[How we evaluate useful work](evaluation-methodology.md) · [What happens to neighboring requests](evaluation-methodology.md#should-we-spend-longer-on-one-answer) · [How we verify economic benefit](vision.md#how-we-will-verify-economic-benefit)

## Predictive inference priorities

1. [Forecast service time](evaluation-methodology.md#predicting-duration-before-dispatch) using only information observable before dispatch. Quantify underprediction on long generations and stale queue estimates.
2. Repeat matched low and extended effort across held-out workloads. Grade additional successes and displaced peers separately. Compare against fixed low effort before testing any adaptive action.
3. Validate whether data movement is on the critical path. Capture copy spans in separate diagnostic passes, match load and initial state, then retest without profiling. Preserve missing counters and recovery periods.

## Hardware Advisor experiments

The [EnergyPilot Hardware Advisor](product-roadmap.md#energypilot-hardware-advisor) needs two kinds of evidence. First, does a change such as prefix reuse help on each device? Second, at what workload size does another configuration become a better choice?

| Platform | Role in this phase | First question |
|---|---|---|
| NVIDIA RTX 5090 | Current EP19 baseline | When does [prefix reuse](#ep19-prefix-caching-study) offset the cost of filling and retaining the cache? |
| NVIDIA H200 | Follow-up deferred pending compute allocation and approval | Does the same intervention help under longer contexts and more concurrent sessions? |
| AMD Instinct MI300X | [Independent replication](#amd-instinct-replication) when capacity and approval permit | Does the result survive a change of runtime and accelerator? |

### Proposed H200 tests

Start with a workload that fits on both NVIDIA devices. Replay the same model revision, precision, prompt tokens, arrival schedule, grading rules and deadlines. Compare cache reuse against a cold control on each GPU before comparing devices. Record software versions, actual memory placement and which components each meter covers.

| Study | What we would vary | Evidence to collect |
|---|---|---|
| H200-01 through 03 · Prefix and memory | Reuse count, working set and active sessions | Verified cache hits, key-value cache growth, evictions, repeated prefill and HBM traffic where observable |
| H200-04 and 05 · Service capacity | Context length, batch size and burst intensity | Memory headroom, qualified throughput, queue delays and 95th-percentile latency |
| H200-06 and 11 · Reasoning and recovery | GPT-OSS reasoning limits and controlled interruption | Correctness, backend termination, slot release and time to the next useful answer |
| H200-07 and 08 · Model configuration | Dense and mixture-of-experts models, then matched precision variants of one model | Quality, device residency, throughput and energy under the same demand |
| H200-09 · Measurement | Sampling cadence and initial power state | Clock transitions, observer overhead, energy counter and integrated power agreement |
| H200-10 · Larger models | A 70B-class model or GPT-OSS-120B if the runtime and memory budget permit | Sustainable context and concurrency, including any offload or extra devices |
| H200-12 · Operator decision | Demand, utilization and rental price | Cost and joules per qualified answer, replication uncertainty and the point where the choice changes |

Keep larger-model capacity tests separate from matched comparisons. A different GPU also changes compute, kernels and scheduling, so a timing difference alone cannot isolate the effect of HBM versus GDDR memory. If measurement boundaries differ or [meters disagree](evaluation-methodology.md#when-meters-disagree), report service results separately and withhold the energy ranking.

## AMD Instinct replication

**Proposed study.** Can two runtimes serve the same tasks correctly under the same deadlines, and which measurements support an energy comparison? Prior [MI300X drafting results](../README.md#findings-from-gpu-inference-lab) showed that verification choices affected both output parity and throughput. That study does not answer the energy question.

1. Run the same pinned text model on one MI300X and a comparable NVIDIA configuration. Freeze the prompt bytes, tokenizer, template, generation limits, arrival schedule and grading rules. Record backend and precision differences. If parity fails, describe the configurations separately.
2. Counterbalance loaded-idle and active windows. Keep power sampling fixed while varying counter reads. Repeat matched windows and record actual timestamps, observer CPU time, temperature, clocks and transitions. Check [meter disagreement](evaluation-methodology.md#when-meters-disagree) before publishing a ranking.
3. Separate file download, disk read, host-to-device copy, prefill, decode and recovery. Distinguish link rates from memory bandwidth and record unavailable counters explicitly. Use a separate diagnostic pass for intrusive profiling.
4. Publish only cleared summaries with scope, uncertainty and replay status. Keep public physical evidence contingent on consent and independent reproduction.

## Research order

Start with [paired uncertainty](../verification/README.md#trace-to-decision) and a [calibrated independent reference](board-power-validation.md). Progress from typed task suites with held-out labels to peer-aware scheduling and equal-horizon loaded-idle controls. Require stability before changing pacing. Then reconcile device versus socket scopes on matched hardware. Reserve phase power experiments for synchronized phase markers with overhead controls. Advance only if the proposed decision survives uncertainty, failures and worst-group analysis.

[Lab vision and phase gates](vision.md) · [Current priorities](vision.md#current-priorities) · [Diagnostics](vision.md#eight-questions-for-every-investigation)

[Methods and CPU walkthrough](research-release.md) · [Product roadmap and evidence gates](product-roadmap.md) · [Public capability map](product-capabilities.md)

**Observe → Measure → Explain → Verify → Learn → Optimize**

A faster request can leave a server waiting longer between bursts. To tell whether a change saves energy, hold arrivals fixed, count correct answers delivered on time and include the quiet intervals in the energy window.

| Evidence today | What a reader can check |
|---|---|
| Implemented tools | [Scheduled traffic and replay](traffic.md) exercise request accounting. The [Observatory](../tools/gpu-dvfs-observatory/README.md) reads supported telemetry. |
| CPU-only demonstration | [Replay the burst fixture](../README.md#run-the-cpu-benchmark). Its energy is simulated. A successful replay can confirm a failed service verdict. |
| Physical observations | The [claim ledger](research-progress.md#public-claim-ledger) summarizes historical GPU traffic and model studies. The summaries support limited comparisons. Independent hardware replication remains open. |
| Proposed experiments | Test the workload questions below. A public physical evidence package still needs review. |
| Long-term objective | Use verified comparisons to inform EnergyPilot recommendations. Production learning and autonomous control remain outside the public tools. |

## Next experiments

**19 December 2026 · Proposed studies.** We want to know when a change delivers more correct, timely work per joule. For a fixed task and observation window, divide qualified completions by gross energy. Report the completion count, missed deadlines, elapsed time and energy scope alongside the ratio. Never rank a service that fails the agreed constraints as a deployment winner.

| Question | Smallest useful test | What would change our plans? |
|---|---|---|
| Do we know the device state when work begins? | Timestamp observations after conditioning and immediately before service. Measure probe overhead and compare with a loaded idle control. | If the readings are stale, perturb the workload or fail matching, improve observation before comparing policies. |
| Does the ranking depend on where measurement stops? | Freeze a common horizon, observe recovery and show a separate [cutoff sensitivity analysis](horizon-sweep.md). | If power remains elevated at the boundary, withhold full-cycle conclusions. Define a new study before extending the horizon. |
| Can an operator improve an unchanged workload? | Replay identical arrivals against a fixed policy and one candidate. Include idle periods, failed work and transition costs. | Require independent replay, preserved service and a repeatable energy benefit before proposing a shadow trial. |
| Can a research agent identify a misleading result? | Give one agent blinded cases with valid comparisons, measurement faults and ambiguous evidence. Compare with a deterministic checklist. | Track false approvals, missed valid improvements and justified abstentions on held-out studies. Retain the simpler method if the agent adds no value. |
| Does the finding transfer? | Reserve an unfamiliar device or workload family for a test after freezing the method. Check sensor support before comparing results. | Record where a finding stops applying. A second device of the same model cannot establish cross-architecture generality. |

The first two questions support the next physical comparisons. The blinded review can begin offline. The evaluator, protected answers and final decision stay outside the proposing agent’s control. Independent board-power validation remains necessary for claims of electrical accuracy.

**Challenge the roadmap.** Bring a reproducible counterexample, an operator constraint or a new hardware capability to the [feedback review](product-roadmap.md#how-feedback-changes-priorities). We welcome negative results and independent replications.

## Measurement Overhead

**Planned benchmark dimension.** Compare the same offered workload with one observation method changed. Document the probes common to both arms. A baseline with endpoint readings still has measurement cost. Separate the incremental cost of polling, event timing, tracing and export.

| Study | Question | Evidence needed |
|---|---|---|
| MO-01 · Paired measurements | Does observation change the release decision? | Opposite treatment orders, a same-setting control, matched device state and separate energy and latency differences |
| MO-02 · Collector cost | What resources did observation consume? | Call time, thread CPU time, cadence, jitter, bytes, coverage and missing records with explicit units and boundaries |
| MO-03 · Information gained | Which cheaper settings preserve the required diagnosis? | Compare fixed and adaptive sampling at equal diagnostic coverage using known events, missed events and false alarms |

Report signed differences against the stated baseline. A comparison with two unchanged settings gives a reference for variation. A single such pair cannot establish equivalence or statistical confidence. Keep individual requests grouped by run and device when estimating uncertainty. An instrument may improve visibility while interfering with a latency measurement. Preserve both findings.

## Scheduling Intelligence

Test incremental reasoning effort against fixed budgets on held-out task families. Preserve the joint distribution of difficulty, arrival gaps and deadlines. Report newly qualified tasks and displaced peers separately. Use [the queue example](evaluation-methodology.md#the-cost-of-one-better-answer) as an arithmetic control. Validate measurement overhead independently on each backend before comparing efficiency.

**Planned diagnostic and policy studies.** Start with a burst of requests. If the first batch is still running when the next request becomes eligible, how much of that request’s delay comes from the batching rule and how much from the earlier work?

| Study | Question | Evidence needed |
|---|---|---|
| Arrival and eligibility | When could the scheduler first serve each request? | A common clock for offered arrival, eligibility, queue position, dispatch and response |
| Batch occupancy | What kept the next request waiting? | Preceding batch membership, overlapping host and device intervals, and uncertainty where the timing sources cannot separate them |
| Release policy | Would releasing the first batch earlier help? | Matched arrivals, randomized order, identical observation settings and results for every request, including later batches and failures |
| Transfer across hardware | Does the explanation survive a change of accelerator? | Independent within-device controls before comparing NVIDIA H200 and AMD Instinct MI300X, with native meter scope and runtime versions disclosed |

Count each interval once. A host waiting interval may include device execution. A device event span may include gaps between launches. Keep the cause unresolved when those records cannot distinguish it. Compare useful work, latency distributions, fairness and gross energy over the same horizon before recommending a policy.

[Product acceptance criteria](product-roadmap.md#measurement-overhead) · [Hardware evidence and limits](silicon-intelligence.md)

## Silicon Intelligence

These are planned studies. Start with capability discovery and meter characterization. Prepare fault and trace analysis offline in parallel. Interpret the rebound study only within the limits established for each signal.

| Study | Question | Evidence needed to advance |
|---|---|---|
| SI-01 · GPU capabilities and counters | Which signals can this environment expose? | A device and driver inventory that distinguishes a measured zero from unavailable, unsupported or denied access |
| SI-02 · Power sensor semantics and resolution | What interval and hardware does a reading represent? | Units, scope, averaging, timing uncertainty and an explicit limit on claims about short phases |
| SI-03 · GPU faults and driver logs | Did a device event coincide with lost service? | A sanitized timeline linking driver events, affected requests and independently verified recovery |
| SI-04 · CUPTI execution and memory tracing | Was the application computing, copying or waiting? | A time-aligned activity trace with coverage checks, a known activity control and a trace-off comparison |
| SI-05 · Late power rebound | Why might board power rise again after a response? | Matched polling controls, separate trace diagnostics and a verdict that preserves unresolved causes |

[Study designs, falsification tests and longer-term research](silicon-intelligence.md) · [Release decision](product-roadmap.md#silicon-intelligence)

## Diagnostics and fault tolerance

**Start with existing records and isolated fixtures.** Reconstruct one delay from due time to completion. Use a healthy control, a known fault and an ambiguous trace to measure false diagnoses. For missing readings, check that the verifier withholds unsupported conclusions. Begin with [failure accounting](gpu-failure-intelligence.md).

| Later research question | Required comparison |
|---|---|
| Does an execution gap reflect a device stall or missing host work? | Align dispatch and device events, measure profiler overhead and change one dependency. |
| Can a transfer be removed without changing outputs? | Compare bytes moved, correctness, memory pressure and completion times under the same arrivals. |
| Does a fallback restore useful service? | Compare fault-free, faulted and recovered trajectories. Count duplicate effects, retries, backlog and time to stable service. |
| Is the intervention worth its overhead? | Compare whole-window energy, qualified goodput and actual billed units. Retain negative and inconclusive outcomes. |

See the [fault scenarios and recovery criteria](vision.md#fault-tolerance-and-recovery). These are proposed investigations. A recorded symptom alone cannot establish its cause.

## Open questions by research area

These are proposed studies. The [claim ledger](research-progress.md#public-claim-ledger) identifies the observations already released.

| Area | Next comparison | Evidence needed for a decision |
|---|---|---|
| Workload intelligence | Long contexts, shared prefixes, tool pauses and bursty agent fan-out | Freeze inputs, arrivals and deadlines. Include peer delays and failed tasks. |
| Execution intelligence | Separate launches, CUDA Graph replay, fusion and persistent execution | [Match outputs and trace coverage](kernel.md#reading-a-cuda-timeline) and quantify profiling overhead. |
| Semiconductor intelligence | Vary working-set size and locality across idle and active states | Capture supported L1/L2, GDDR/HBM and PCIe activity alongside DVFS. Keep SRAM design models separate from physical observations. |
| Measurement science | Counter versus sampled power with the observer on and off | Report spread across repeated windows, then compare with an independent electrical reference. |
| Disaggregated inference | Shared workers versus a KV handoff | Count both workers and account for transport and idle costs. |
| Research intelligence | Predict workload outcomes on held-out devices | Verify provenance, preserve failures and abstain outside coverage. Future EnergyPilot recommendations require human review. |

## Where to run prefill

![Two ways to serve the same arrivals on two workers, with the KV handoff inside the system boundary](serving-layouts.svg)

*Illustrative design, no measured speeds or energy.* In a shared pool each worker can process a prompt and generate its answer. In a split pool a decode worker needs the prompt's key and value state before continuing. Moving a queue can reduce interference or create a new bottleneck.

Keep two equivalent workers in each arm. Replay identical requests with the same deadlines and quality checks. Record transfer bytes, queue time, time to first token, streaming gaps and gross energy over the same arrivals and drain rule. Include both workers even while idle. For system claims include host and transport once. If only board sensors exist, report that narrower scope. Never add board readings to an inclusive system meter.

## Industry workloads

Imagine two agents waiting on a tool. Keeping both caches could shorten their next turn while delaying a third agent that needs memory. Three complementary scenarios let us test that trade-off.

| Scenario | What changes | What we learn |
|---|---|---|
| Industry reference | Reproduce documented patterns of pauses, shared prefixes and bursts | Whether a serving test resembles the traffic of interest |
| Scientific diagnostic | Keep the same arrivals and requests, vary only whether waiting agents retain their caches | Whether the intervention changes memory pressure, queue time or board energy |
| Qualified application | Require an independently checked tool result and a deadline for each task, including the third agent | Whether more useful work finishes within the energy budget |

Traffic realism alone cannot establish correctness. A diagnostic isolates a mechanism, while an application test shows whether it matters to users.

### Industry context

- [SemiAnalysis describes AgentX](https://inferencex.semianalysis.com/blog/agentic-benchmark-agent-benchmark-guide) using dependent turns, parallel branches and joins. These are design references. We claim no AgentX compatibility.
- [MLPerf Inference Datacenter](https://mlcommons.org/benchmarks/inference-datacenter/) uses whole-system AC power for its power metrics. Board readings alone cannot establish whole-system performance per watt.
- [vLLM Ascend documents disaggregated prefill](https://docs.vllm.ai/projects/ascend/en/latest/developer_guide/Design_Documents/disaggregated_prefill.html). Compare serving both phases together with separating them, including KV transfer time and energy across participating devices.
- [OpenAI describes distillation from stored completions](https://openai.com/index/api-model-distillation/). For trace-driven specialization, use authorized input-output pairs and evaluate on held-out task families.
- [NVIDIA CUPTI](https://docs.nvidia.com/cupti/index.html) documents kernel and memory activity tracing. Measure tracing overhead separately before interpreting launch gaps.

These sources describe their authors’ tools or methods. They establish neither independent performance gains nor endorsement of this lab.

## Workload Atlas

**Scenario × Model × Hardware × Configuration × Evidence**

The public Atlas is a research design. A scenario can be an observed workload, a pending comparison or a future hypothesis. Only a scoped physical record can populate a physical result. The [claim ledger](research-progress.md#public-claim-ledger) identifies what visitors can actually reproduce. Agent-style tasks imply no official AgentX compatibility.

The Atlas separates two questions. The **Captured Evidence Matrix** asks what ran and what verification supports. A failed trial can have verified records and still supply no usable energy estimate. The **Pending Scenario Matrix** asks which comparison to run next, which controls it needs and what would invalidate it. The goal is physical GPU measurement with auditable task outcomes. The following families describe proposed coverage.

- **Agentic inference.** Grow context over multiple turns with high prefix reuse. Vary tool pauses, sub-agent bursts and concurrent sessions. Compare KV retention, recomputation and memory offloading.
- **GPU execution.** Compare kernel launches, fusion and persistent execution. Investigate SRAM locality, L1/L2 reuse, memory bandwidth, PCIe transfers and idle gaps with supported counters. Allocation size alone cannot establish traffic.
- **Inference efficiency.** Separate prefill and decode. Vary scheduling, batching, quantization or speculative decoding one at a time. Record thermal behavior, power-state transitions and dynamic voltage and frequency scaling (DVFS).

### From embedded systems to accelerators

An older embedded power-management question still applies. Does a lower-power state save enough during an idle interval to justify its transition time and wake-up cost? For inference, test that question against deadlines and the next arrival. Read clocks and supported state indicators before proposing any DVFS intervention.

For chip designers, compare working-set changes against supported cache and GDDR or HBM traffic counters. Separate PCIe copies from device-local reuse. A simulation can explore a future SRAM size or interconnect. Neither a modeled access count nor a cache hit is an electrical measurement. See [execution profiling](kernel.md#energy-aware-profiling) and [memory boundaries](publications/memory-boundaries.md).

### From the cache lab to a physical test

The [synthetic sweep](playbook/agents.md#cache-lab) isolates one possible mechanism for peer delay. A real service might instead be limited by compute contention or the scheduler. Vary available capacity first, holding the arrival replay, tool pause, model, batch policy and outputs fixed. Record queue admission, live KV bytes and independent execution timing. A delay that persists after the queue clears warrants a separate compute test.

For an energy comparison, synchronize counter endpoints and sampled power to complete windows. Monitor operating-state changes, use matched profiler-off windows, and withhold a ranking if either meter coverage or decision precision fails. Allocation size alone cannot establish physical memory traffic.

### Questions behind the Playbook

| Guide | Proposed test that could change the guidance |
|---|---|
| [Model design](playbook/models.md) | Does quantization reduce energy per qualified answer after counting accuracy failures? |
| [Accelerator architecture](playbook/accelerators.md) | Does an SRAM reuse change reduce measured external traffic at equal output quality? |
| [Inference systems](playbook/systems.md) | Does kernel fusion reduce launch gaps and deadline misses under fixed arrivals? |
| [Agentic AI](playbook/agents.md) | At what tool pause does keeping KV hurt other sessions more than it helps the returning agent? |
| [Measurement](playbook/measurement.md) | Can an independent reference resolve a ranking when onboard meters disagree? |

## Hardware access and research grants

**Access requested, no standing allocation.** Our immediate publication priority is [one owner-consented board window](physical-review.md). Separately, academic grants could fund compiler and kernel research, an instrumentation loan could establish uncertainty, and a technical partner could host an independent replication. Agree on export rights, negative-result retention, device isolation, cost and a fixed stopping rule before any work.

**Custom ASIC and memory research.** For each candidate keep the model and numerical contract fixed. Compare SRAM capacity and tiling against HBM traffic, on-chip interconnect, host staging and chiplet I/O. Request compiler reports, performance counters and independently synchronized rails where available. Treat any design lacking a runnable implementation as a modeled sensitivity study only.

We welcome grants of instrumented compute time, independent power measurement, engineering support and permission to publish a reproducible result. Our [historical research](research-progress.md) includes B300 experiments. The next question is whether energy and latency findings survive larger models, longer contexts, sustained service and replication across systems.

The organizations below illustrate technical directions. These are proposed studies. No affiliation, sponsorship, hardware allocation or access to customer designs is implied.

| Research opportunity | Access that would help | Decision we could test |
|---|---|---|
| [NVIDIA HGX B300](https://docs.nvidia.com/reference-architectures/hgx-ai-factory/components) and an H200 reference | Reserved Blackwell Ultra time, first on one GPU and then on a dedicated multi-GPU node, with topology, telemetry and repeat windows | For a rights-cleared 70B-class dense model, where does longer context or increased concurrency change the preferred placement? Test a larger mixture-of-experts model separately, reporting active and total parameters, routing imbalance and collective traffic. |
| [Cerebras WSE-3](https://www.cerebras.ai/press-release/cerebras-announces-third-generation-wafer-scale-engine) | Partner-run workload or research system, placement description and synchronized system energy for all participating devices | How do on-chip SRAM residency, weight distribution and wafer-to-wafer communication change decode cost as model and KV working sets grow? Include separate prefill systems and transfers if used. |
| [Broadcom](https://www.broadcom.com/info/ai/3point5d), [MediaTek](https://www.mediatek.com/products/data-center) and [Marvell](https://www.marvell.com/ai-data-center/custom-silicon.html) custom accelerator ecosystems | A willing design partner or system operator with an approved workload, compiler/runtime mapping and publishable measurements. A partner-hosted replay is welcome. | How do on-chip storage, external memory interfaces, chiplet links and kernel placement affect qualified work per joule? Evaluate each named system individually. A design partnership alone does not identify a benchmarkable processor. |
| Independent measurement laboratory | Calibrated synchronized instrumentation at a documented board or whole-system boundary, with uncertainty and export rights | How small an effect can the deployed telemetry resolve? Which comparisons must remain open? |

### What each level of access can establish

- **Hosted API.** Compare observable service behavior, quality, latency and price for the disclosed model and service configuration. Without energy data, leave joules unknown.
- **Provider-run measurements.** We can supply original prompts, deadlines, a frozen manifest and a verifier. A partner can return approved raw records or reviewed aggregates. State clearly which results an outsider can recompute.
- **Instrumented hardware.** Align traces and power, test a single kernel or scheduling change, repeat same-policy controls and replicate under a second allocation. Separate architecture comparisons with matching model, weights, precision and decoding from end-to-end comparisons of different serving stacks.

Start with one workload that fits both systems at the same precision. Record how many devices, cache replicas and host processes are required. If a larger workload fits only one configuration, report a capacity result and compare complete configurations where possible. Do not compare a single-board reading against a whole-rack measurement.

**What a grant would deliver.** First establish meter quality and workload compatibility. Use that pilot to size repetitions against a predeclared meaningful effect. Proceed to the larger matrix only if it can resolve the decision. Return a reproducible protocol, rights-cleared traces where permitted, cross-checked calculations, a diagram of measurement boundaries, negative results and the limits of each conclusion. If disclosure is restricted, identify exactly what remains unverifiable.

[Propose a study](https://github.com/manishklach/ai-inference-energy-lab/issues/new) with the platform, permitted measurement boundary, available access window and question you want answered. Share only public information. Keep credentials, private designs and workload data out of issues.

## Priority experiment · independent board power

[BOARD-REF-01 protocol and vendor shortlist](board-power-validation.md) separates internal consistency, physical accuracy and the precision needed to rank policies. The first prerequisite is access to a calibrated slot and auxiliary power measurement setup with synchronized raw export. This is an unfunded research proposal.

## From observation to controlled changes

[Platform responsibilities](platform.md) connect EnergyEval service decisions, Memory Intelligence, Research Intelligence, Digital Twin research and EnergyPilot. The next public milestones are a synthetic evidence graph, a verifier that rejects broken provenance and a grouped forecasting exercise. Require a held-out comparison against fixed policies before considering any optimization. Hardware changes require separate permission.

| Pillar | Question | First reproducible artifact |
|---|---|---|
| Measurement science | What does an instrument resolve? | Clock-aligned window and independent replay |
| Hardware operating points | Where does a supported policy spend time? | Read-only Observatory sample with scope, timestamp, units and status |
| Inference runtime efficiency | What does one scheduling or cache change buy? | Same-workload paired latency and energy distributions |
| Model efficiency | Does a smaller or quantized model still qualify? | Pinned rubric and matched prompt outcomes |
| Agent efficiency | How much work reaches terminal success? | Authorized root trace with tool calls, retries and outcome |
| Decision intelligence | Which decisions have comparative evidence? | Versioned trajectories with constraints, support and separate rewards |

Progress through observation, matched interventions, offline evaluation, simulation, shadow recommendations and human-reviewed changes. The read-only Observatory supplies hardware evidence for these studies. Measured throughput, qualified completion and energy eligibility belong in the same report. Selected private data may be available under separate research or commercial terms.

## From observations to decisions

Record supported readings first. Freeze the task oracle, deadlines and assignment unit before comparing policies. Require repeated independent groups and overlap before estimating counterfactual performance. Test a simulator on unseen traces before using it for shadow recommendations. Any physical intervention requires separate authorization and restoration checks. The [Observatory](../tools/gpu-dvfs-observatory/README.md#offline-coverage) remains read-only.

### Future research · a small model for reasoning budgets

Can a small model predict when extra reasoning will turn a failed answer into a correct, on-time answer without pushing other requests past their deadlines? This is a proposed offline study. Current hardware experiments can proceed independently.

Start when repeated runs under matched reasoning budgets include both gains and regressions across enough independent workload families to hold out entire families for evaluation. Train on permitted traces using only information available before dispatch, such as input length, queue depth and deadline. Keep repeated prompts together. Retain failures and exclude unresolved energy readings from energy estimates.

Compare a simple rule, a statistical baseline and a small learned model on unseen workloads. Report qualified answers, neighboring deadline misses and joules per qualified answer including prediction overhead where measurable. If the model adds value, test its recommendations in shadow mode while the existing scheduler continues to make every decision.

## Model and runtime comparisons

Compare fixed generation limits with explicitly selected effort levels under the same quality oracle. Measure marginal cost and peer delays before considering adaptive budgets. Compare dense and routed paths with [paired workloads](evaluation-methodology.md#reasoning-efficiency). Use the [I/O boundary map](evaluation-methodology.md#reading-an-io-trace) to select counters. Prioritize direct measurements of device transfers and recovery before inferring a hardware bottleneck.

## Research vision: learning to predict inference energy

**Proposed future experiment — not an implemented or validated model.**

### Research concept at a glance

The diagram is **conceptual**. It does not represent a trained model, deployed controller, or validated energy savings.

```mermaid
flowchart TD
    A["Private inference measurements<br/>qualified evidence only"] --> B["Evidence and quality gates"]
    B --> C["Compact predictive model<br/>future research"]
    C --> D["Energy forecast"]
    C --> E["Latency and throughput forecast"]
    C --> F["Power and workload behavior"]
    D --> G["Candidate policy evaluation"]
    E --> G
    F --> G
    G --> H{"Quality, deadlines,<br/>uncertainty acceptable?"}
    H -- "No" --> I["Abstain: retain baseline policy"]
    H -- "Yes" --> J["Controlled physical comparison"]
    J --> K{"Independently verified<br/>J per qualified answer?"}
    K -- "No" --> I
    K -- "Yes" --> L["Candidate for future deployment review"]
```

### Visual research map

The following diagrams show **proposed experiments and evaluation logic**, not observed GPU performance. They intentionally use the reader's GitHub theme rather than imposing a dark or light palette.

#### Where energy enters the inference lifecycle

```mermaid
flowchart LR
    A["Arrival and queue"] --> B["Prefill"]
    B --> C["Decode"]
    C --> D["Completion"]
    D --> E["Recovery and idle tail"]
    M["Gross board energy boundary"] -. "includes" .-> A
    M -. "includes" .-> B
    M -. "includes" .-> C
    M -. "includes" .-> D
    M -. "includes" .-> E
    Q["Correctness and deadlines"] --> R{"Qualified answer?"}
    D --> Q
    R --> S["Whole-workload J / qualified answer"]
    M --> S
```

The meter may not resolve each short phase separately. Phase attribution is a research question; gross energy accounting must remain consistent across candidate and control.

#### How we would evaluate a learned predictor

```mermaid
flowchart LR
    A["Private physical sessions"] --> B{"Measurement valid?"}
    B -- "No" --> C["Quarantine for diagnostics"]
    B -- "Yes" --> D["Group by session and device"]
    D --> E["Training groups"]
    D --> F["Held-out groups"]
    E --> G["Simple rule or statistical baseline"]
    E --> H["Small learned predictor"]
    G --> I["Compare error, calibration and overhead"]
    H --> I
    F --> I
    I --> J{"Better on unseen conditions?"}
    J -- "No" --> K["Retain simpler baseline"]
    J -- "Yes" --> L["Controlled physical policy test"]
    L --> M{"Quality, deadlines and energy pass?"}
    M -- "No" --> K
    M -- "Yes" --> N["Candidate for further validation"]
```

The grouping is essential: splitting near-identical requests from one physical session between training and evaluation could overstate generalization.

#### A hypothetical decision is not a saving

```mermaid
flowchart TD
    A["Candidate predicts lower energy"] --> B{"Prediction uncertainty acceptable?"}
    B -- "No" --> Z["Keep existing policy"]
    B -- "Yes" --> C{"Predicted quality and deadlines safe?"}
    C -- "No" --> Z
    C -- "Yes" --> D["Run matched physical control"]
    D --> E{"Valid meter and complete workload?"}
    E -- "No" --> F["Withhold energy claim"]
    E -- "Yes" --> G{"Measured benefit exceeds control variation?"}
    G -- "No" --> F
    G -- "Yes" --> H["Reproduce independently before deployment"]
```

No numerical improvement is implied by these paths.

### Why this matters

Today's AI serving systems make decisions about workload placement, batching, runtime settings and hardware operation under latency, throughput and power constraints. Our long-term research question is whether a **small, specialized predictive model** can help estimate the energy and performance consequences of those decisions *before* they are made.

The aim is **more correct, timely AI work per joule**, not simply fewer watts or faster tokens. A recommendation that saves board energy but makes requests miss deadlines, reduces answer quality, or shifts cost to neighboring requests is not a demonstrated improvement.

### Proposed research direction

We plan to explore training a compact model on **privately collected and scientifically qualified inference measurements**. The underlying datasets, raw traces, data collection details, training configuration, model architecture and parameter count are not being published here.

At a high level, the study would ask whether workload and hardware observations can help forecast:

- **Energy:** gross joules per inference request or workload, and ultimately per qualified answer.
- **Performance:** service duration, throughput and latency under different operating conditions.
- **Power behavior:** broad changes in GPU power and utilization across inference phases.
- **Operational risk:** when a proposed policy might miss deadlines, harm concurrent requests or behave outside its observed domain.

A later phase could investigate separate prefill, decode and idle/transition behavior **if measurement resolution supports that distinction**. We do not assume that coarse board telemetry can precisely label every short phase.

### A staged experiment, not a product claim

1. **Qualify evidence first.** Separate trustworthy physical energy labels from incomplete, inconsistent or synthetic observations. Synthetic records can test software but do not establish real-world energy savings.
2. **Establish simple baselines.** Compare straightforward rules and statistical predictors against a small learned model; a complex model must justify its added cost.
3. **Evaluate on unseen conditions.** Hold out independent sessions, workloads and, when available, hardware configurations. Do not split near-duplicate requests from the same run across training and evaluation.
4. **Measure prediction overhead.** Account for the model's own compute, energy, latency and integration cost.
5. **Test decisions, not just predictions.** Compare candidate operating policies against unchanged controls under the same quality, deadline and whole-workload energy rules.
6. **Abstain when uncertain.** Preserve a safe baseline policy when input conditions are unfamiliar or evidence is insufficient.

Potential future applications include recommending measurement-informed scheduling, batching, and supported power-management configurations. Such use would require separate physical validation and reversible controls. This project **does not currently claim an autonomous learned GPU controller**.

### What would count as progress?

A useful result would show predictive improvement over simple baselines on genuinely held-out data, calibrated uncertainty, and a physically validated reduction in **joules per qualified answer** without unacceptable quality or latency regressions. A failed or inconclusive experiment is informative too.

The project is currently prioritizing measurement reliability and controlled physical optimization research. **Model training is a future investigation, not a current EP18 dependency or announced release.**

### Public and private boundary

We will share the research questions, evaluation principles, and verified public findings when ready. Proprietary measurement datasets, raw device records, private workloads, exact training recipes and unpublished optimization methods remain private. No training dataset size, parameter count, expected savings percentage, deployment date or cross-device performance ranking is asserted here.

Related work: [Vision and phased roadmap](vision.md), [Research roadmap](research-roadmap.md), [Measurement qualification](research-progress.md#measurement-qualification-and-amd-cross-vendor-readiness), and [Public claim ledger](research-progress.md#public-claim-ledger).

## Autonomous research loop

> **Status: planned and being explored.** This page describes the research workflow we intend to evaluate. It does not claim an autonomous system is deployed, that it learns by updating model weights, or that any energy savings have been demonstrated.

### The idea in one picture

Instead of manually selecting every next experiment, we are exploring a bounded research workflow that can **propose, test, verify, and revise hypotheses** about inference energy. Humans retain control of spending, publication, and consequential decisions.

```mermaid
flowchart TD
    O["Research objective<br/>More correct, on-time work per joule"] --> P["Plan a testable hypothesis"]
    P --> D["Design a controlled experiment"]
    D --> G{"Safety, budget and evidence gates"}
    G -- "Not permitted" --> H["Pause and request review"]
    G -- "Permitted" --> E["Run bounded experiment"]
    E --> M["Record observations and provenance"]
    M --> V{"Independent evidence check"}
    V -- "Incomplete or invalid" --> N["Record negative / uncertain finding"]
    V -- "Qualified" --> L["Update what we know"]
    N --> L
    L --> R["Prioritize next useful question"]
    R --> P
    H --> S["Human decides whether to resume"]
```

This is **an experimental feedback loop**, not reinforcement learning of the agent's underlying model. Its progress comes from durable evidence and better decisions about what to investigate next.

### Why explore this?

GPU energy research involves many interdependent questions: what the meter actually measures, how power states recover, whether instrumentation changes behavior, and how scheduling or runtime changes affect both energy and answer quality. Each result can change which experiment is most informative next.

A persistent loop could help us:

- **Preserve context:** record the purpose, conditions, observations, uncertainty, and next action after every execution, including failures.
- **Improve research continuity:** let a new research session resume from verified records instead of relying on chat history.
- **Spend experiments carefully:** prioritize information gained per authorized GPU-hour, including the option to stop early.
- **Make negative results useful:** retain failed and inconclusive hypotheses instead of silently discarding them.
- **Keep humans in control:** support pause/stop controls, bounded resource use, and explicit review for consequential actions.

### What gets preserved?

```mermaid
flowchart LR
    A["Experiment intent"] --> B["Frozen configuration and provenance"]
    B --> C["Measurements and quality checks"]
    C --> D["Independent verification"]
    D --> E["Finding and uncertainty"]
    E --> F["Next research question"]
    F -. "Restored in a future session" .-> A
```

The intended record spans power and energy observations, latency and correctness, operating conditions, missing data, and execution status **where instrumentation permits**. Missing or invalid observations must remain visible; they must not be inferred or fabricated. Measurements should not perturb the workload they are meant to evaluate.

### Research progress and next expectations

| Stage | Public status | What would demonstrate progress? |
|---|---|---|
| Scientific measurement and replay | Existing research direction | Reliable, independently checkable evidence and explicit rejection of invalid measurements |
| Persistent experiment context | Proposed workflow | A new session reconstructs an interrupted or completed experiment from durable records |
| Autonomous hypothesis selection | Planned evaluation | The workflow selects useful follow-up tests and explains the evidence behind the choice |
| Safe bounded execution | Planned evaluation | Budget, pause/stop, resource cleanup, and approval boundaries are demonstrated |
| Energy optimization | Long-term research goal | A controlled, repeatable reduction in joules per qualified answer without quality or latency harm |

These stages are **goals and evaluation criteria**, not a statement that every capability has already been implemented or validated.

### How we would judge success

Success is not the number of experiments or commits. We would ask whether the workflow preserves scientific context, catches invalid measurements, makes its next-step reasoning auditable, and uses limited experimental resources to reduce meaningful uncertainty.

Ultimately, it should help researchers find reproducible physical energy improvements while preserving correctness, deadlines, and the impact on other requests.

### Research boundaries

The public description intentionally omits private datasets, raw telemetry, internal execution details, exact budget allocations, experimental results, and unpublished optimization techniques. The autonomous workflow does not authorize unrestricted cloud spending or self-modifying verification rules. Human oversight remains essential.
