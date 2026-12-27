# Product roadmap

Current CPU capability includes deterministic capture, a redacted preview and a deadline challenge. Physical onboarding requires consent, device validation and review of the exact manifest. [Run the challenge](../verification/README.md#one-window-challenge).

Inspect who loses a deadline before changing the serving budget. Require evidence of slot release before recommending cancellation. [Explore a synthetic decision](evaluation-methodology.md#should-we-spend-longer-on-one-answer).

## Request inspection

Available in a checkout today, the [local inspector](../verification/README.md#request-inspector) links service outcomes to peer delays, meter boundaries and missing signals. The next decision is whether a forecast can warn an operator before the queue loses useful work. Require calibrated warnings on held-out traffic, documented false alarms and tested fallback before automating a change.

## When should the system ask for help?

The [laptop experiment](research-progress.md#which-answers-did-the-checks-withhold) exposed an operator cost that a latency graph misses. Two types of documents accounted for every unnecessary referral. Adding workers did nothing to resolve them.

**Next test.** Give the service two otherwise identical notes, one from an authorized source and one from an unverified attachment. Include missing pages, outdated approvals and conflicting instructions. Compare with the single-worker checks. Count an improvement only if it reduces unnecessary review without losing correct answers, releasing a new unsafe answer or leaving a request unaccounted for.

**Where a model reviewer might help.** A research prototype checks a claim against cited evidence after a task finishes. It can flag a contradiction or missing evidence. It cannot release an answer, authorize an action or set a training reward. Independent evaluation is pending.

Compare the reviewer with rules alone on unfamiliar cases labeled by independent reviewers. Count new errors, corrections, unresolved cases, time spent on review and extra model work. Keep the simpler approach if the additional review does not earn its cost.

## Incident review

**Proposed for [EP27](research-roadmap.md#ep27-inference-observability-and-recovery).** After an interruption, an operator should be able to tell which requests finished, which need attention and how much work was repeated. A partial trace should remain useful even if the run ended early.

The proposed report would separate observed events, likely explanations and gaps in the evidence. For example, a timeout records when a client stopped waiting. It does not tell us whether the server stopped working. Before recommending a retry, the report should flag any request whose completion is uncertain.

We plan to test the report on unfamiliar incidents and check whether it correctly identifies the affected requests, avoids false alarms and verifies that service resumed without missing or duplicate results.

## EnergyPilot Hardware Advisor

**Proposed capability.** An operator has a queue of invoices to process before a deadline. Should they keep the current GPU, change the batch size, or rent a larger accelerator? The answer depends on how much context each request needs, how often prefixes repeat and how many requests arrive together.

![The proposed advisor takes a workload description, compares measured configurations and reports where each option meets the service requirements.](hardware-advisor.svg)

The advisor would start with the operator’s model, quality requirements, traffic pattern, latency target and rental prices. It would rule out configurations that run out of memory, return stale answers or miss service targets. Operators could compare the remaining options along three dimensions.

- **Capacity.** GPU count, peak memory and headroom, precision, batch size and cache policy at a tested load.
- **Efficiency.** Correct, on-time answers per second, joules per qualified answer and cost per million qualified answers, with setup and idle time included.
- **Confidence.** The tested range of context lengths and concurrency, replication status and any missing measurements. If the evidence cannot separate two choices, suggest the smallest test that could.

A larger GPU could finish a burst sooner yet cost more over a fixed rental period. The advisor would show where the preferred configuration changes as traffic grows. Any estimate beyond tested capacity would be labeled as a projection.

[See the proposed hardware experiments](research-roadmap.md#hardware-advisor-experiments) · [How we verify economic benefit](vision.md#how-we-will-verify-economic-benefit)

## What must ship together?

| Stage | Entry | Exit test | Excluded claim |
|---|---|---|---|
| Import | Pinned record | Reject duplicates and clock drift | Device authenticity |
| Diagnose | Matched demand | Link a delayed peer to timestamps | Kernel cause from power |
| Observer | Covered readings | Repeated controls bound overhead | Free instrumentation |
| Advice | Comparable windows | Explain uncertainty or abstain | Automatic action |
| Trial | Authorized rollback | Retain every failure and subgroup | General rollout |
| Recovery | Simulated interruption | Restore once and verify cleanup | Production availability |
| Economics | Matched successful work | Confirm avoided charges net of migration | Joules equal invoice savings |

[Exercise the first gates](../verification/README.md#trace-to-decision). The comparison and cost examples are synthetic. Later gates require additional evidence.

[Vision and phased roadmap](vision.md) · [Company strategy](vision.md#how-the-lab-can-become-a-sustainable-business) · [Progress measures](vision.md#how-we-will-measure-progress)

## Delivery sequence

| Phase | Deliverable | Condition for advancing |
|---|---|---|
| 1 · Now | Replayable energy and service comparison | Fresh state, matched controls and an independently reproducible verdict |
| 2 · Offline work now | Read-only diagnosis and isolated fault tests | Correct diagnosis and verified service restoration on held-out incidents |
| 3 · Next | A reversible policy comparison on identical arrivals | Repeatable improvement without service regression, including fallback overhead |
| 4 · After replication | Cross-hardware evaluation and an operator pilot | Scope survives independent challenge and value reconciles to operating records |
| 5 · Longer term | Supervised research recommendations | Better held-out decisions than simpler baselines within a fixed budget |

The phases describe the order of validation. Offline preparation can start earlier. [Exit criteria](vision.md#phases-and-exit-criteria) govern which results justify broader use.

[Evidence status](research-progress.md#what-can-you-verify) · [v0.5.0 deadline replay](traffic.md#what-did-a-joule-buy)

[Electrical and thermal observability](../tools/gpu-dvfs-observatory/OPERATING.md) includes offline fixtures and read-only diagnostics. Next gate is matched hardware validation of sensor scope, cadence and overhead.

[Current evidence](product-capabilities.md) · [Scientific questions](research-roadmap.md) · [Product directions](product-strategy.md)

The 100× ambition concerns scientific reach, reproducibility, adoption and potential business value. It is not a measured speedup. Each row moves forward only when its evidence gate passes. The current column spans the research program. Consult the capability map for public distribution.

## How feedback changes priorities

Our North Star is more useful work per joule under explicit quality and latency requirements. We revisit priorities after each study and when new hardware, research or operator feedback challenges an assumption. Keep the question stable while the tests evolve.

1. **Record the signal.** Link a dated source or reproducible report. Identify the affected workload, existing assumption and decision an operator faces. Label forecasts and observations separately.
2. **Choose a test.** State what would disprove the idea and select the least expensive experiment that could change the decision. Start with existing evidence or a synthetic counterexample when possible.
3. **Keep a decision record.** Add a dated entry with the source, test, scope, outcome and reason to adopt, defer or reject the change. For a deferral, specify what would reopen it. Preserve earlier conclusions with their original boundaries.
4. **Update the evidence.** Link a public reproduction when cleared. Change the [capability map](product-capabilities.md) only after the [milestone review](#milestone-review). Keep restricted inputs out of public reports.

### Decision record

| Date | Signal and evidence | Decision | Revisit when |
|---|---|---|---|
| 19 Dec 2026 | The [synthetic cutoff sweep](horizon-sweep.md) reverses a ranking even though both services finish together. | Include a prespecified gross window and separate cutoff sensitivity in the [next studies](research-roadmap.md#next-experiments). | An independent reproduction challenges the boundary or reveals incomplete coverage. |
| 19 Dec 2026 | The [board readers](../verification/BOARD.md) check meter consistency. Their agreement alone cannot establish the cause of an energy difference. | Defer automated intervention. Evaluate research recommendations offline against a fixed checklist first. | Held-out evaluation and matched physical comparisons support a specific intervention. |

For a proposed change, [open a public issue](https://github.com/manishklach/ai-inference-energy-lab/issues/new) with the decision, a public source or minimal synthetic example, and the result that would change your mind. Exclude credentials, private prompts and raw operator telemetry.

## Decisions the roadmap should support

![Follow one task through model outputs, arrival and delivery, runtime events and gross board evidence. Direct memory counters and learned optimization remain research questions.](figures/applications-to-silicon.svg)

| Layer | Evidence to inspect | What remains open |
|---|---|---|
| Application | [One verified task across attempts](../examples/coding) | Does the oracle capture real utility? |
| Model | [Token and end checks](../tools/audit_useful_work.py) | Do held-out behaviors survive? |
| Serving | [Scheduled delivery](traffic.md) | Which arrivals miss under load? |
| Runtime | [Event intervals](kernel.md) | Can host and device clocks be aligned tightly enough? |
| Board | [Gross scope and uncertainty](board-power-validation.md) | Can an independent instrument resolve the difference? |

These are separate public examples. A board total cannot identify HBM energy, a kernel's cost, network energy or a silicon bottleneck. Facility sizing also needs coincident host, networking and cooling loads, duty cycles and peak demand. Future learned decisions need validated comparisons across those boundaries.

| Audience | Research question | Public artifact and evidence still needed |
|---|---|---|
| Application builders | How much energy does a verified task cost after repairs and retries? | [Coding example](../examples/coding) counts a repair. Check every attempt and avoid counting nested board intervals twice. |
| Model researchers | Does a smaller model still qualify on the same held-out task and deadline? | [Exact outputs](traffic.md) exercise the oracle. A real comparison needs held-out tasks, numerical checks and independent review of false accepts. |
| Systems engineers | Does batching deliver more timely answers under the same arrival trace? | [Trace a deadline miss](traffic.md#when-the-queue-spends-the-deadline). Compare bursts and isolated arrivals under both policies. Keep missed deadlines, idle tails, thermal conditions and retries visible before any shadow trial. |
| Accelerator designers | Which boundaries and time resolutions support a defensible comparison? | Inspect [kernel overlap](kernel.md) and [sensor availability](gpu-dvfs-observatory.md). Direct phase markers, profiler controls, independent calibration and replication remain necessary for attribution. |

Withhold a comparison if evidence is missing, scopes differ or no work qualifies. A future EnergyPilot could learn from replayable alternatives only after validating rights, action coverage and held-out performance. Test recommendations in shadow mode against fixed policies before considering an intervention.

**Across all four questions**, retain rejected outcomes and human disagreement, check reliability after runtime changes and record operating state. Research Intelligence can suggest the next question from a synthetic fixture. An experiment still needs authorization. No public workflow learns a policy or sets power limits.

## Memory Intelligence milestones

1. **Available on CPU.** [Explore cache admission](playbook/agents.md#cache-lab) and inspect each request. AI labs can change the service budget while holding the assumed answer quality fixed. Testing real answer equivalence needs held-out tasks and independent human adjudication where the oracle cannot decide.
2. **Proposed for providers.** Replay identical arrival and tool traces with retention and reconstruction. Require late peers, failed tasks and idle periods in the report. An EnergyPilot shadow recommendation must beat fixed policies on unseen workloads within declared service constraints before any controlled intervention.
3. **Proposed for accelerator teams.** Extend CUDA profiling with energy-window alignment, timestamp error bounds and paired profiler-off controls. Compare supported memory counters with cache allocations and queue stalls. Report unsupported events and abstain from per-kernel energy claims.

## From measurement to optimization

| Stage | Model developers | Inference operators | Accelerator designers |
|---|---|---|---|
| Measure | Freeze answers and deadlines | Include retries and idle tails | Check scope and alignment of sensor windows |
| Explain | Locate the first divergent token | Separate queue, initialization and service time | Compare kernel intervals with direct traffic counters |
| Verify | Validate graders on blinded holdouts | Replay all attempts and replicate on another host | [Validate board accuracy](board-power-validation.md) and measure profiler overhead |
| Discover | Test which task families regress | Prioritize controlled scheduling experiments | Challenge memory-locality predictions out of sample |
| Optimize | Propose changes that preserve quality | Compare a shadow recommendation with a fixed policy | Test only authorized, reversible operating points |

These are decisions to support. The first three stages have runnable examples within the [capability limits](product-capabilities.md). Discovery currently offers deterministic follow-up questions. Optimization needs a separate human decision and a measured intervention.

## Release diagnostics and resilience

For the proposed Advisor, start with one report an operator can reproduce. Identify the first missed obligation, show the timing and energy boundaries, separate observed symptoms from suspected causes, and propose a reversible test. Follow the [eight diagnostic questions](vision.md#eight-questions-for-every-investigation).

Exercise worker loss, memory pressure, slow peers, telemetry loss and rollback in isolation. Track [service restoration](vision.md#fault-tolerance-and-recovery) independently from device power recovery. Require [cost reconciliation](vision.md#how-we-will-verify-economic-benefit) before claiming financial benefit.

## Measurement Overhead

Add an independent section to the proposed release report. Show the monitoring method and baseline, the incremental change in energy and latency, resources consumed by collection, and which questions the extra evidence answers.

| Operator question | Acceptance test |
|---|---|
| Does polling affect service? | Display paired results and the same-setting control. An exact tie stays unresolved. |
| Can we trust a quiet trace? | Missing scope, unknown event loss or incomplete clock coverage prevents a zero-activity claim. |
| Can we collect less data? | A lower-cost setting must preserve the evidence needed for the decision, including failure detection. |

## Scheduling Intelligence

Before recommending an effort change, show which requests benefit, which peers lose deadline slack and whether the conclusion survives meter uncertainty. A [synthetic walkthrough](evaluation-methodology.md#the-cost-of-one-better-answer) demonstrates the decision. A live recommendation still requires matched traffic, independent replication and a rollback test.

The first deliverable is a request timeline with a clear explanation of queue delay. Follow one delayed request through eligibility, prior batch occupancy, dispatch, first token and completion. Show the rest of the burst beside it so the operator can see where the waiting time moved.

Before a recommendation advances, replay identical arrivals, preserve missed and retried work, and compare the full distribution of response times, correct on-time completions and gross energy. Require a reversible change and a tested fallback before a supervised pilot. Keep [research designs](research-roadmap.md#scheduling-intelligence) separate from the [current capability map](product-capabilities.md).

## Silicon Intelligence

The first product milestone is a read-only evidence section in the release report. An engineer should be able to follow a single missed deadline or unexplained power interval back to the supporting records.

| Operator need | Planned report | Acceptance test |
|---|---|---|
| Can I trust the comparison? | SI-01 and SI-02 show available counters, units, time resolution and gaps | Replay a missing sensor and a real zero. Only the latter counts as a measurement. |
| What interrupted service? | SI-03 aligns a sanitized device event with request failures, retries and recovery | A restarted worker with a failing correctness check remains unrecovered. |
| What ran after the response? | SI-04 and SI-05 compare process activity and board telemetry with matched controls | A trace gap or an unobserved interval stays unknown. A coincident copy alone cannot establish energy waste. |

Advance from offline replay to a pilot when reviewers can reproduce the decision on held-out cases, see the overhead of observation and identify a safe next test. A recommendation to change serving behavior still requires the Phase 3 comparison. [Research designs and limits](silicon-intelligence.md)

## Implementation dependencies

[Research comparisons](research-roadmap.md#open-questions-by-research-area) describe the tests behind future capabilities. A timeline, a simulator and a validated deployment recommendation each require different evidence.

|Workstream|Current → next deliverable|Medium term → direction|Dependency and gate|Distribution|
|---|---|---|---|---|
|A EnergyEval|Task graders and qualified traffic → broader prompts and human calibration|Cross-runtime evaluation → shared standard|Held-out families, reviewer disagreement and false accept rates|Public examples, restricted labels|
|B GPU Observatory|Read-only adapters → validate NVIDIA and AMD clocks and profiler overhead|Correlated device events → cross-architecture observation|Native status, reference windows and perturbation bounds|Public adapters, restricted captures|
|C Memory Intelligence|KV and host-transfer studies → validate HBM, SRAM, L2 and locality|PCIe, NVLink and NVMe contrasts → placement advice|Counter access, peer topology and exact output controls|Public methods, restricted traces|
|D Scientific Data Platform|Provenance, replay and eligibility designs → reviewed evidence bundle|Independent datasets → licensed research access|Rights, signatures, grouped splits and replication|Synthetic public fixtures, originals restricted|
|E Digital Twin|Narrow research estimates → independent host validation|Uncertainty-aware interpolation → hardware simulation|Out-of-domain abstention and holdout error|Public assumptions, restricted fits|
|F EnergyPilot|Offline and shadow research → isolated policy comparisons|Reviewed recommendations → constrained optimization|Quality parity, cost accounting and safe restoration|Public model of controls, private policy trials|
|G Research Intelligence|Evidence review and candidate ranking → resumable offline cycles|Calibrated experiment selection → sequential research|Independent replay, action support and authorization|Public diagnostic, restricted coordinator|
|H Customer products|Report examples → reproducible pilot|Customer-specific gates → analysis platform|Tenant isolation, buyer validation and actionable failures|Public examples, confidential pilot reports|
|I Open-source standard|Runnable candidate → verified installation and release|Cross-lab reproduction → shared benchmark ecosystem|Independent clean run, compatible versions and owner approval|Public code and expressly cleared evidence|
|J Human Feedback & Learning|Development judgments, evaluator contracts and blinded-review infrastructure → independent calibration, adjudication and provenance|Human-calibrated automation and active selection → constrained RL with continuing human oversight|Held-out calibration, independent verification and validated offline policy evaluation|Public methods, restricted reviewer evidence and research tooling|

### Human Feedback & Learning promotion gates

The current stage describes research infrastructure. Public availability is tracked [separately](product-capabilities.md). Next, lock independent votes before adjudication and retain original disagreements. Intermediate automation requires held-out error bounds and drift checks. Advanced contextual bandits require documented action support and validated offline policy evaluation. Long-term constrained RL additionally requires reliable transitions, safety review and ongoing human oversight. No promotion on the strength of a demonstration alone.

## Milestone review

For each milestone the maintainer records workstream, prior and proposed status, runnable command, versioned evidence link, limitations, dependencies, disclosure boundary and next deliverable. A second reviewer checks reproducibility and scope before promotion. Record the delta in release notes. Leave unsupported items unchanged or downgrade when evidence fails. A merge alone cannot promote a capability.

Current delta: the synthetic diagnostic explains missed qualification after replay. Hardware energy, physical calibration and production policy control remain outside this demonstration.
