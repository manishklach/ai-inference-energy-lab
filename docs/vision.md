# Vision and phased roadmap

Our goal is to help operators deliver more correct, timely answers per joule and per dollar. A useful recommendation names the workload, identifies who waited longer, and shows which observation could overturn it.

## Choosing between rules, a model and review

A service handling an order has three options. Apply a known rule, ask a model to interpret the evidence, or send the case for review. A missing fact should stay unresolved. A correct refusal, a request for review and an expired request have different consequences for the customer.

The [A100 routing study](research-roadmap.md#when-can-rules-handle-the-whole-task) gives us a useful limit. When a verifier already needs a dictionary covering every valid phrase, the same dictionary may be enough to answer directly. On [16 unfamiliar documents](research-roadmap.md#ep65-where-does-a-model-add-value), the model recovered no correct resolutions. An independent check caught one mistaken block.

**What an operator should see before a rollout.** We want a read-only report that compares two configurations on the same requests. Lead with the decision and the cases that changed. Show correct answers delivered on time, new errors, reviews and duplicates. Include preparation and recovery in the cost, mark missing energy measurements explicitly and name the condition for reverting the change. In the [retry study](research-roadmap.md#when-does-a-retry-help), three lost timely actions would have stopped a rollout despite a lower median. This report is a product goal.

| Operator decision | What we would verify before recommending a change |
|---|---|
| Admit traffic after a restart | Measure the first correct response under load and the backlog after later bursts. Include the cost of preparing the worker. |
| Wait for another request | Track which urgent jobs wait longer and whether a user can still cancel before dispatch. |
| Retry after failure | Preserve request identity. Verify that a retry cannot repeat a completed action, even if the acknowledgment was lost. |
| Send fewer calls to a model | Count correct decisions gained and lost, wrong actions, review work and deadlines. Measure released capacity before claiming savings. |

**When to stop an investigation.** Keep a result open if the missing evidence could change the recommendation. Name the control or hardware that would resolve it. When another run would leave the decision unchanged, move to a different workload. A useful outcome can be a recommendation to keep the simpler method.

**[EP19 · When does prefix caching pay off?](research-roadmap.md#ep19-prefix-caching-study)** We plan to test whether reusing shared instructions saves energy across a batch of invoices while each customer still gets the right answer on time.

The proposed [EnergyPilot Hardware Advisor](product-roadmap.md#energypilot-hardware-advisor) would use matched workload tests to help operators decide when to tune their existing GPU and when a larger accelerator is worth the cost.

Our [future energy-prediction research](research-roadmap.md#research-vision-learning-to-predict-inference-energy) asks whether operators could anticipate energy and service trade-offs before a request runs. [Explore a synthetic decision](evaluation-methodology.md#should-we-spend-longer-on-one-answer).

![Service and energy decisions follow separate checks on the same inference trace.](inference-evidence.svg)

**What we can learn today.** A valid request trace can reveal late answers, extra generation and avoidable transfers even when sensors disagree. A faster run still needs a quality check. A lower energy reading still needs a comparable workload and a trustworthy meter. Follow the [worked example](evaluation-methodology.md#from-a-smoke-test-to-a-claim) or the [proposed AMD replication](research-roadmap.md#amd-instinct-replication).

A claim about useful work must survive changed inputs, a challenged deadline and an independent meter replay. [Run the challenge](../verification/README.md#one-window-challenge).

**From traces to decisions.** Useful work counts one distinct correct response delivered within its original deadlines. Start with the [operator walkthrough](../verification/README.md#trace-to-decision). Ask which peer waited, which measured interval changed and whether the change reduced a bill. The reader can reject an unsupported comparison today. Autonomous action requires independent replication, subgroup safety, reversible rollout and verified recovery.

**AI Inference Power & Energy Lab · 19 December 2026**

[Current priorities](#current-priorities) · [Phases](#phases-and-exit-criteria) · [Diagnostics](#eight-questions-for-every-investigation) · [Reliability](#fault-tolerance-and-recovery) · [Economics](#how-we-will-verify-economic-benefit) · [Scorecard](#how-we-will-measure-progress)

## North Star

**More intelligence per watt.** We want AI systems to deliver more correct, timely work for each joule they consume, remain dependable when something fails and show operators what an improvement is worth.

Consider a team deciding whether to deploy a new serving configuration. It generates tokens faster, but a few requests wait longer, one worker has to retry and the board stays at elevated power after the last reply. Should the team ship it?

Our goal is to give the engineer a reproducible answer. Show which tasks succeeded, where the time and energy went, what may have caused the difference, and the smallest experiment that could settle the decision. When the evidence is insufficient, explain what is missing.

**Our first audience is the engineer responsible for an inference release.** A benchmark gives that engineer a common test. Diagnostics help decide what to change. A controlled comparison establishes whether the change helped. Only then can an operator estimate value and decide whether to intervene.

The [capability map](product-capabilities.md) records what works today. This document proposes priorities and the evidence required to advance. The [research roadmap](research-roadmap.md) describes the studies and the [product roadmap](product-roadmap.md) tracks dependencies.

## When does a request need an accelerator?

We envision **EnergyPilot as an inference intelligence layer** that helps an operator choose how to serve a request and verify the outcome. The first question is whether the task needs a model at all.

Consider an invoice service. Reading a field with a fixed definition might take a simple rule. Interpreting an ambiguous description might need a model or a person. A useful recommendation should explain what the simpler method can safely handle, where it should defer and how the change affects everyone waiting for service.

| Decision | Evidence an operator should expect |
|---|---|
| Can we use a simpler method? | Test unfamiliar inputs and identify previously correct answers that became wrong. |
| Does the service still meet its commitments? | Check deadlines separately for requests that still need the model. Include failures and retries. |
| Is the change worth adopting? | Compare equivalent work across the host and accelerator. Show whether usable capacity grew or a bill actually fell. |

The [public H200 summary](research-progress.md#ep25-fewer-model-calls) illustrates why fewer calls alone cannot answer the last question. Our next research questions concern [unfamiliar tasks](research-roadmap.md#ep26-evaluation-intelligence) and [reliable recovery](research-roadmap.md#ep27-inference-observability-and-recovery). Production recommendations and verified economic benefits remain open goals.

## From diagnosis to prediction

![Proposed inference decision path, memory hierarchy and offline evaluation](predictive-path.svg)

Before spending another token, estimate how long service might take and whose deadline is exposed. After service, measure which tasks improved, which regressed and which neighboring requests paid for the change. The [offline inspector](../verification/README.md#request-inspector) lets a researcher challenge the diagnosis. Predictive routing in production remains a research objective.

## Learning from inference outcomes

**Research direction · proposed, not a validated capability.** Can an inference service learn better operating decisions from its own measured outcomes? We propose comparing fixed policies, supervised prediction, reinforcement learning and bounded iterative policy improvement. The goal is more correct, timely work per joule, not a higher training score alone.

```mermaid
flowchart TD
    A[Measured inference outcomes] --> B[Offline prediction and candidate policies]
    B --> C[Replay and controlled evaluation]
    C --> D{Independent acceptance gate}
    D -->|Pass| E[Candidate for controlled physical validation]
    D -->|Fail| F[Retain baseline and record failure]
    E --> G[New measured evidence]
    G --> A
    F --> A
```

| Research question | Proposed test |
|---|---|
| Can historical observations predict service behavior? | Compare simple baselines on held-out workloads and hardware placements; report uncertainty and missing measurement coverage. |
| Does a learned policy outperform fixed decisions? | Compare equivalent arrivals, quality requirements and resource budgets; include failed and late work. |
| Does iterative improvement generalize? | Freeze evaluation criteria and holdouts before training; compare successive candidates against unchanged baselines. |
| Does a recommendation save physical energy? | Validate with matched physical windows, explicit meter boundaries and recovery costs; do not infer energy from latency alone. |

Reinforcement learning and bounded recursive improvement are research hypotheses, not claims of autonomous self-improvement. The learning process must not change its independent evaluator, ground truth, final holdouts, permissions or spending controls. Account for training and evaluation costs separately from serving costs. Repeated tuning against a holdout invalidates its independence.

Begin with historical replay and offline analysis. Physical validation and any intervention require separate authorization and evidence gates. Production deployment remains on hold; no energy-saving percentage or generalization result is claimed here.

## Current priorities

A good decision must account for everyone sharing a queue. The [synthetic reasoning experiment](evaluation-methodology.md#the-cost-of-one-better-answer) shows how a quality gain for one task can displace useful work elsewhere. Our target is to verify both the gain and its cost to neighboring requests under unchanged demand.

A useful diagnosis should let an operator move from a fleet-wide energy change to a request, a serving phase and a testable cause. We want to know when the same work could cross fewer memory boundaries, when a faster kernel saves energy after recovery, and when a change simply moves cost to another device. Our [hardware access plan](research-roadmap.md#hardware-access-and-research-grants) pairs each open question with the minimum evidence a partner could help provide.

**Phase 1 is active. Phase 2 starts with offline diagnostics.** A small team can make progress by resolving one uncertainty at a time and reusing each result as a test case.

| Priority | Work now | Deliverable | Decision it informs |
|---|---|---|---|
| 1 | Verify the state of a device when work actually begins. Record the age of each observation, sensor coverage and the cost of observing it. | A timeline linking conditioning, rest, measurement and service, with a stale-reading test. | Are the compared windows sufficiently alike to interpret? |
| 2 | Compare complete energy windows with matched idle controls. Retain failed work, service deadlines and post-response activity. | A replay showing gross joules, service outcomes, sensitivity to the cutoff and any incomplete recovery. | Does a reported advantage survive a consistent boundary? |
| 3 | Explain delays and failures in existing evidence before acquiring more hardware data. | A read-only diagnostic report and a small set of reproducible failure cases. | Which next test could separate two plausible causes? |
| 4 | Evaluate one research assistant offline against a fixed checklist. | A blinded evaluation design with positive cases, misleading comparisons and cases that require abstention. | Does assistance improve decisions enough to justify its cost? |

The next **physical** priority is to establish comparable starting conditions. If controls fail, investigate measurement and conditioning before drawing a scheduling conclusion. Independent [board-power validation](board-power-validation.md) remains a separate priority for electrical accuracy and depends on suitable reference equipment.

We defer autonomous control, broad hardware rankings, a hosted service and fleet savings forecasts. They depend on evidence that the present demonstrations cannot supply.

## Measurement Overhead

**How much does it cost to observe a workload?** A power query, timing event or trace can change the execution being measured. We want every benchmark to say which instruments ran, what they revealed and how much they affected service and energy. An operator needs to know whether the same release decision holds with lighter instrumentation.

The [measurement studies](research-roadmap.md#measurement-overhead) start with matched comparisons. We will report latency, energy and evidence quality separately. When an instrument cannot resolve an event, the report should explain which conclusions remain available.

## Scheduling Intelligence

**Which requests waited, what occupied the server and who benefits if the scheduler changes?** A batch can improve throughput while delaying the next eligible request. We want to show each part of that delay, then test whether a different release decision helps the full workload.

The [scheduling studies](research-roadmap.md#scheduling-intelligence) hold arrivals and quality requirements fixed. A change advances only if the gain survives checks for displaced delay, missed deadlines, retries and total energy. [Operator acceptance criteria](product-roadmap.md#scheduling-intelligence) connect these studies to the release decision.

## Silicon Intelligence

**Can we explain a change in useful work per joule all the way down to the hardware evidence?** Imagine a server that finishes its last response and then draws more power again. An operator needs to know whether work continued, clocks changed, the meter lagged or the act of observing the GPU changed its behavior. Each explanation calls for a different next test.

[Silicon Intelligence](silicon-intelligence.md) is our research program for connecting request outcomes to GPU execution, memory movement, power readings and faults. In Phase 1 we establish what each device exposes and which time intervals its sensors can resolve. Phase 2 adds offline reconstruction of incidents and controlled comparisons. A useful report identifies the affected requests, shows the strongest competing explanations and says what evidence could distinguish them.

Only after replication should these findings influence a serving policy. A proposed change must preserve correctness, deadlines and recovery under matched demand. We count the cost of observation, retries and time after the final reply. Operators should be able to see whether a gain survives those costs before assigning it a dollar value.

See the [first five studies](research-roadmap.md#silicon-intelligence) and the [operator report](product-roadmap.md#silicon-intelligence).

## Memory Intelligence

**How much data must move for one correct answer to arrive on time?** Imagine two people sharing an inference server. Keeping the first person's conversation in memory can speed up their next reply. If that leaves too little space for the second person, a faster reply can come at the cost of a missed deadline.

![Conceptual path from host memory through accelerator memory to local storage and compute. Local reuse can avoid another trip to device memory.](memory-path.svg)

We want to trace that trade-off from the hardware to both people waiting for answers. During prompt processing, how much work can we reuse? During generation, how often must the accelerator fetch the same data again? We will judge changes across the full set of requests, including anyone left waiting.

[Try the synthetic cache example](../README.md#memory-intelligence) · [Explore the architecture](playbook/accelerators.md#follow-one-tensor-through-the-hierarchy) · [See the proposed GPU and TPU study](research-roadmap.md#ep42-memory-intelligence)

## What counts as useful work

Define the unit before running the test. A bounded model task may use one correct answer delivered within both deadlines. An agent workflow may require a verified final state across several model calls, tools and retries. Publish the task, grading rule, quality floor, service limits and offered work alongside the score.

| Measure | Calculation | Interpretation |
|---|---|---|
| Qualified goodput | Qualified completions / elapsed seconds | Useful throughput over the declared window |
| Average power | Gross joules / elapsed seconds | Average watts for the stated measurement scope |
| Useful work per joule | Qualified completions / gross joules | Equivalent to qualified goodput divided by average power over the same window |
| Joules per qualified answer or task | Gross joules / qualified completions | Energy cost of the declared unit, including unsuccessful work inside the boundary |
| Cost per qualified task | Attributable cost / qualified tasks | Economic cost for that workload and billing period |

Count each completed task once. Preserve the offered count, misses and rejected work so that dropping hard requests cannot produce a winning recommendation. If no task qualifies, report zero qualified completions and leave per-completion costs undefined. If energy is unresolved, withhold energy ratios. Report latency distributions and individual deadline violations separately. Compare only equivalent tasks and scopes.

Board, host, rack and facility measurements answer different questions. Overlapping intervals belong in the gross total once. A tail already inside the window is a diagnostic slice. A sampled integral and a counter difference over the same interval are two readings of that interval.

## Phases and exit criteria

These are evidence milestones. A component can advance for one workload while remaining experimental elsewhere. Each phase has a reason to stop or reconsider.

### Phase 1 | Establish trustworthy measurement

**Question.** Can another engineer reproduce the release decision and identify when the comparison is invalid?

- Freeze task identity, grading, arrival times, model and runtime versions, device scope and deadline rules. Separate service eligibility from sensor validity.
- Check clock alignment, sample gaps, counter boundaries, probe overhead and start-state freshness. Distinguish a measurement taken before a rest period from one taken immediately before service.
- Report gross energy at the prespecified horizon. Analyze other cutoffs separately. If the observation ends before power settles, flag incomplete recovery.
- Extend [EnergyEval](../verification/README.md) examples with both passing and deliberately invalid evidence. Keep reader agreement, repeated hardware observations and calibration as separate claims.

**Exit for a given comparison.** A second reviewer can replay the verdict, reproduce a rejection and explain the uncertainty. Matched controls and repeatability support the size of the claimed difference. If two credible readings disagree on the ranking, withhold the ranking and investigate.

### Phase 2 | Diagnose waste and test fault tolerance

**Question.** Can we turn a slowdown or failed task into a specific next action?

Start with read-only analysis. Connect arrival, queue, dispatch, execution, transfer, response and recovery events. Preserve unknown intervals. Use the [diagnostic questions](#eight-questions-for-every-investigation) below to turn observations into testable explanations. Build a small library of isolated, reversible failure scenarios before testing on real infrastructure.

The proposed **EnergyPilot Advisor** report should identify the affected requests, evidence, competing explanations, confidence limits, smallest discriminating test, expected benefit, failure risk and rollback condition. A report may conclude that instrumentation is inadequate.

**Exit.** In held-out incidents, reviewers can reproduce the symptom and test the proposed explanation. Compare time to a correct diagnosis and false recommendations against a checklist. If a symptom has several plausible causes, name them and ask for the measurement that separates them.

### Phase 3 | Verify one optimization under unchanged demand

**Question.** Can a serving team improve useful performance without shifting costs to other requests?

Choose one reversible change, such as batch hold time, cache admission or transfer scheduling. Replay identical externally timed requests against a fixed baseline and the candidate. Balance run order, record previous activity and use independent sessions. Include transition, monitoring and fallback costs. Changing when a customer submits work measures traffic sensitivity. It cannot demonstrate that a scheduler improved the same demand.

Investigate prefill and decode separately where timing support permits. Study frequency control only after measuring available operating points, transition latency and restoration behavior. Compare Python and native implementations on identical events before investing in a low-level controller.

**Exit.** The candidate preserves correctness, deadlines and reliability, and its benefit exceeds predefined uncertainty and repeat variation in independent trials. Test unfamiliar arrivals before a shadow recommendation. A shadow run records proposed actions without changing service. A regression or unsupported sensor state returns the decision to the baseline.

### Phase 4 | Establish portability and economic value

**Question.** Does an improvement survive a change in workload, runtime or hardware, and can an operator realize the benefit?

Freeze the method before testing on a held-out device or task family. Start with replication on another host, then evaluate an unfamiliar architecture. Document unsupported sensors and differences in runtime behavior. For distributed workloads, account for communication, synchronization, stragglers and failures across workers.

Run a scoped pilot with a team that can supply its own acceptance criteria and cost records. Produce a reproducible decision report, an uncertainty range and a reconciliation to actual usage. Test whether the report changes a release or capacity decision.

**Exit.** An independent team reproduces the result within the declared scope and verifies which costs changed. Keep unsupported environments explicitly out of scope. If energy falls while the bill remains fixed, record the energy finding and no realized bill reduction.

### Phase 5 | Learn from verified experiments

**Question.** Can an AI research assistant choose better experiments on unfamiliar systems within a fixed budget?

Begin with the offline checks in Phase 1. Later, compare an assistant with a fixed checklist and conventional tuning under equal experiment budgets. Hold out entire studies, device sessions and related workload families. Keep hidden answers and the final evaluator outside the proposing agent’s control. Preserve failed hypotheses and the cost of discovering them.

Consider coordinated agents, predictive models or learned policies only when a simpler approach leaves a measurable gap. Require documented data rights, uncertainty estimates and a way to reject unfamiliar inputs. Test any proposed intervention under supervision with bounded authority and a known safe restoration path.

**Exit.** On unseen cases the system improves verified decisions per unit of research cost without increasing false approvals beyond a predeclared limit. Independent review remains necessary for a new claim or a change to an operating policy.

## Eight questions for every investigation

These questions guide the [platform architecture](platform-architecture.md). Each investigation should end in a decision or a specific missing measurement.

| Question | Evidence to collect | How to challenge the explanation |
|---|---|---|
| Where does energy go? | Gross energy, useful work, idle reference, failed attempts and post-response trace | Repeat the same work with one change. Excess above idle alone cannot establish recoverable waste. |
| Where does GPU execution stall? | Host dispatch, stream dependencies, device events, queue gaps and supported stall counters | Align clocks, compare with profiling disabled and test whether removing a synchronization point changes the critical path. |
| Which memory transfers can we avoid? | Source, destination, bytes, reuse, cache residency, eviction and overlap with compute | Remove or combine one transfer in an isolated trial. Check answer equivalence, memory pressure and tail latency. Traffic volume alone cannot prove redundancy. |
| Which serving decision adds latency? | Original due time, queue depth, batch target, admission, first token and completion | Replay the same arrivals. Check isolated requests and slow peers as well as aggregate throughput. |
| Which optimization improves useful performance? | Paired quality, goodput, gross energy, deadline misses and intervention overhead | Test unseen workloads and fixed alternatives. Preserve regressions even when the average improves. |
| What economic benefit is verified? | Meter scope, billed units, contract rate, avoided spend, transition cost and operating cost | Reconcile to a usage statement or capacity decision. Remove overlapping savings. |
| What failed and who was affected? | Attempt lineage, first invalid signal, timeout, wrong answer, lost progress and downstream failures | Reproduce the symptom with a known fault and check for false alarms on healthy work. |
| Did service recover safely? | Time of detection, containment, retry effort, first correct reply and sustained service restoration | Verify output integrity, bounded retries, absence of duplicate effects and performance after fallback. |

**Example.** A larger batch raises tokens per second while an isolated request misses its deadline. Before recommending a smaller batch, check when that request became eligible, how long another batch occupied the dispatcher and whether the device was waiting for data. If the queue consumed the budget, test admission or hold time. If a transfer blocked execution, test overlap. The same symptom can justify different interventions.

## Fault tolerance and recovery

Keep **power recovery** and **service recovery** separate. A board can return to idle because a worker crashed. A healthy service can meet every deadline while the board stays at elevated power. Each needs its own reference and clock.

| Proposed isolated test | Containment to evaluate | Evidence of recovery |
|---|---|---|
| Worker exits during a request | Stop admission to that worker, bound retries and preserve task identity | Correct completion or an explicit terminal failure, no duplicated external effect, backlog returns within limits |
| Memory exhaustion or cache eviction | Reduce admission or rebuild state within a fixed budget | Verified outputs, measured recomputation and no repeated exhaustion |
| Slow peer or lost response | Apply a deadline-aware fallback and suppress duplicate work | No silent loss, no retry storm and acceptable latency for unaffected requests |
| Stale, missing or contradictory telemetry | Withhold the energy claim and suspend dependent recommendations | Fresh, supported readings and a successful independent replay |
| Candidate policy degrades service | Restore the fixed baseline, retain the failed interval and verify state | Sustained service within predefined limits and a recorded rollback cost |

Start with deterministic fixtures and isolated test environments. Before a live trial, specify the maximum affected workload, stop conditions, limits on retries and time, fallback owner and evidence required to resume. Never inject failures into customer traffic through this research workflow.

Record fault onset when known, detection, containment, first successful response and sustained restoration. Define the required stable interval before testing. Report detection delay separately from time to restore. Integrate energy over the declared recovery interval only where coverage permits. When recovery remains incomplete, give the observation limit and unfinished state. Do not add retry or recovery energy again if already counted in the gross window.

Start with the [failure accounting exercise](gpu-failure-intelligence.md). Its partial records illustrate why a successful retry can still leave the total energy unknown.

## How we will verify economic benefit

Use the operator’s actual decision boundary. For a fixed workload and period, estimate net benefit as baseline cost minus candidate cost minus incremental implementation and operating costs that are not already included. Publish assumptions, ranges and the period over which one-time costs are allocated.

| Value category | Required evidence | What to report |
|---|---|---|
| Electricity | Metered reduction over comparable work and a rate the operator pays | Energy saved and estimated electricity expense avoided within the measured scope |
| Cloud compute | Fewer billed units after minimums, commitments and rounding | Change in actual charges, reconciled to usage records |
| Capacity | Sustained qualified throughput under the same limits and a credible demand plan | Capacity available, capacity reused and purchases actually deferred, each separately |
| Reliability | Fewer failed attempts, less rework or lower downtime under equivalent load | Avoided cost after fallback overhead, excluding compute already counted elsewhere |
| Engineering time | Comparable incidents, recorded investigation time and an agreed cost assumption | Hours saved and modeled value, separately from cash savings |

**Illustrative example.** Two configurations complete the same qualified work. A measured reduction of 10 kWh at an assumed $0.15/kWh represents $1.50 of electricity expense for an operator paying that tariff. If a cloud customer still pays for the same ten GPU-hours, its compute invoice falls by $0. If a separate deployment actually releases two billed hours at $3/hour and incurs $1 in extra overhead, the net change is $5. Adding the electricity estimate to that cloud saving would require evidence of a separate charge.

Label each estimate as **modeled**, **observed** or **verified against billing or operating records**. Report uncertainty and negative outcomes. Never extrapolate a small hardware experiment into a fleet forecast without a representative workload mix and evidence of realized utilization.

## How the lab can become a sustainable business

The first product hypothesis is a reproducible **release decision report** for inference infrastructure teams. Start with one workload, one baseline and one proposed change. Deliver a verdict, evidence, uncertainty, fault analysis, cost reconciliation and exact reproduction steps. Ask whether another engineer can reproduce the verdict without assistance and whether it changed a real decision.

| Stage | Who benefits | What to test before investing further |
|---|---|---|
| Open benchmark and verification | Developers and independent researchers | Can another team run the examples, challenge an outcome and submit a reproducible counterexample? |
| Private diagnostic study | Inference operators and model-serving teams | Does the report shorten diagnosis or prevent a harmful rollout? Would the team repeat the study on another release? |
| Recurring verification and advisory tools | Platform teams with repeated release decisions | Does integration into their release process improve decisions relative to existing checks? Can they audit and disable it? |
| Cross-hardware studies and licensed evidence | Accelerator designers, runtime teams and research labs | Does a controlled study change a design choice or improve prediction on unseen systems? Are the rights sufficient for the proposed use? |

These are hypotheses about demand. A pilot, partnership or sponsored study should preserve the right to report limitations and negative findings under agreed disclosure terms. Defer hosted infrastructure until recurring use justifies the cost of isolation, retention controls and support. See [product directions](product-strategy.md) for the audiences and validation questions.

**What stays open.** Measurement definitions, public verifiers, synthetic fixtures, reproducible methods, failure examples and explicitly cleared findings help others challenge our work.

**What requires separate permission.** Workload traces, device-level records, evaluation holdouts, policy experiments, customer data and unpublished findings stay restricted unless cleared. Keep provenance, licensing, permitted uses, retention and deletion rules with each dataset. Permission to evaluate a workload does not grant permission to train on it or redistribute it.

## How we will measure progress

Use a small scorecard at each milestone. Report denominators and distinguish independent groups from repeated samples. These are proposed measures, not published performance claims.

| Objective | Measure | Decision if progress stalls |
|---|---|---|
| Reproducible science | Independent successful replays / attempted replays, with failures by cause | Repair packaging, evidence or documentation before expanding coverage |
| Reliable diagnostics | Correct diagnoses, false approvals, false rejections and justified abstentions by held-out incident family | Add discriminating controls or retain the simpler checklist |
| Useful efficiency | Qualified work per joule and per second, with missed deadlines and quality changes | Investigate trade-offs before recommending a change |
| Resilience | Failed tasks, duplicate effects, time and energy to sustained recovery | Tighten containment and test fallback before increasing scope |
| Transfer | Independent device, workload and runtime families that reproduce a finding | Narrow the claim to the supported conditions |
| Research efficiency | Decisions resolved per experiment budget, including informative negative results | Reuse evidence and choose a cheaper test that would change the decision |
| Adoption and value | External reproductions, repeat use, decisions changed and verified net benefit | Revisit the operator’s problem before building more features |

### Review cadence

After each study, record what changed, what failed and the next cheapest test. At each release, reconcile this plan with the [evidence ledger](research-progress.md#public-claim-ledger), capability map and outstanding limitations. Reopen a decision when an independent reproduction, material platform change or operator report challenges its assumptions.

The [feedback process](product-roadmap.md#how-feedback-changes-priorities) keeps a dated record. A new industry development can change the next test. It cannot change a completed study’s rules. The [milestone review](product-roadmap.md#milestone-review) requires independent scrutiny before capability promotion.

**Contribute a decision we can test.** Follow the [contribution guide](../CONTRIBUTING.md). Describe the workload, constraint, current decision, smallest public reproduction and the result that would change your mind. We welcome failed replications and evidence that a simpler approach works just as well.
