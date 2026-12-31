# Research findings gallery

**AI Inference Power & Energy Lab**
**Featured · [Did an extra round change the outcome?](evaluation-methodology.md#outcome-lab)**

[![At a hypothetical 5% increase in energy, the review to decision comparison would cost 3.43% more per exact vote and 5% more per correct team winner.](figures/outcome-energy.svg)](evaluation-methodology.md#outcome-lab)

[Explore six paired comparisons offline](../verification/outcome_lab.html) · [Inspect the published counts](figures/sustained.json) · [Reproduce the ratios](evaluation-methodology.md#reproduce-with-plain-c)

## How to read the gallery

The figures use public summaries and synthetic examples. [Rebuild the CPU charts](../tools/draw_evidence.py) from the tables in [Research progress](research-progress.md). The numbered gallery draws on [`../tools/viz/public_evidence.json`](../tools/viz/public_evidence.json) and [`../tools/viz/generate_graphs.py`](../tools/viz/generate_graphs.py).

Each finding answers four questions:

- **What did we observe?** — the public number.
- **Why does it matter?** — the decision it informs.
- **What did we establish?** — the scoped conclusion, with limits.
- **What remains unsolved?** — the open question.

The charts and tables describe the inputs and limits of each comparison.

---

## How much work survived the window?

![Valid replies fell from 518 to 335 between ten-minute halves. The memory trace has a gap near the end.](figures/service-window.svg)

[Explore each minute offline](../verification/service_window.html) · [Review the arithmetic and limits](research-progress.md#how-much-work-survived-the-window)

The clients stayed busy even as reply rates fell. Of 32 complete team updates, 20 produced feasible decisions and nine minimized cost. The trace cannot establish why available memory declined.

## When did the model go quiet?

![Guest CPU activity and normally completed requests in consecutive intervals.](figures/arm-timeline.svg)

[Inspect the timeline](research-progress.md#when-did-the-model-go-quiet) alongside the decision scores.

## When all seven roles agree

![All seven roles selected the same option in 13 of 26 cases. In 8 of those 13, that option was wrong.](figures/team-review.svg)

[Inspect the decisions](research-progress.md#when-all-seven-roles-agree) and the time spent reviewing them.

## Who gained a place in the queue?

![In a paired CPU simulation, priority requests gained 138 places while other requests lost 95 on balance.](figures/admission-tradeoff.svg)

[Read the paired results](research-progress.md#who-gained-a-place-in-the-queue) for the change in access during outages and recovery.

## From queueing to long prompts

### How long did the receiver wait?

![For 128-token prompts, the first token arrived earlier in 1,055 of 1,152 pairs. At 8,192 tokens, it arrived later in 69 of 96 pairs.](figures/first-token-receipt.svg)

The overall median fell in each of four replays. The longest prompts had a worse 95th percentile across those replays. [Compare matched requests by length](research-progress.md#who-waited-longer-for-the-first-token) before choosing a queue policy.

### How long did the worker take?

![A 12 MiB cache per worker let the model skip 77.4% of prompt processing. Two incorrect decisions persisted at every cache budget.](figures/prompt-reuse.svg)

[See what counts as reuse](research-progress.md#what-did-a-larger-cache-save). This separate CPU test starts the clock after the request leaves the queue. A fast first token inside a worker tells us little about when the caller receives it.

### Can the worker finish a 128K prompt?

![With 12 MiB of extra process address space, the RAM cache finished two of six runs. A file let all six finish. At 128K the median was 1,654 ms with the file and 237 ms in RAM without the added cap.](figures/context-limit.svg)

[Inspect the memory limits and timings](research-progress.md#what-happens-when-the-cache-outgrows-memory). The file let the worker finish every run. Each of the six decisions was still wrong.

These studies used a tiny model trained on synthetic decisions. [Did the model help the planners?](research-progress.md#did-the-model-help-the-planners) · [Proposed tests on edge devices](research-roadmap.md#a-year-of-edge-inference-tests)

## When should an agent wake up?

![Polling and waiting on six local agents. Waiting used less CPU time in both runs. The second run had four more late replies with waiting.](figures/agent-wait.svg)

[Read the two runs separately](research-progress.md#should-idle-agents-keep-checking-for-work). The CPU result repeated. The deadline result changed direction. Turning the CPU measurements into a battery claim would require direct electrical measurements on the target device.

## One laptop, three questions

### 1. Where did the time go?

![Preparing and checking documents consumed 91.6% of elapsed service time with one worker. Four workers used more CPU time.](figures/worker-time.svg)

[Compare the four configurations](research-progress.md#where-did-the-time-go). Adding threads left the two most expensive stages in the hands of one coordinator.

### 2. What did a zero error count hide?

![Two of eight document families accounted for all 512 unnecessary reviews.](figures/worker-coverage.svg)

[Inspect all 4,096 decisions by family](research-progress.md#which-answers-did-the-checks-withhold). Every worker count produced the same decisions. The program sent some harmless notes to review because it could not establish whether they changed an approval.

### 3. Which power readings belong to the workload?

![Twelve windows of CPU package power show an overall average of 10.82 watts. The laptop ran other programs during the measurement.](figures/package-windows.svg)

[Check the meter arithmetic and clock alignment](research-progress.md#what-did-the-laptop-meter-measure). Only readings that fit entirely inside a workload block count toward coverage. Even those include background work.

## Model checks and recovery

### Did a second check prevent unsafe answers?

![CPU comparison. The extra model check moved 22 timely correct answers to review and prevented no unsafe answers.](figures/confirmation.svg)

[Read the paired CPU study](research-progress.md#what-did-model-confirmation-change) and [compare the earlier 18 cases](research-progress.md#when-did-a-model-check-help). A reviewer can reject an answer, but it cannot spot an exception that never reached it.

### Can a recovery policy handle a new constraint?

![Synthetic recovery. The learned policy passed 17 of 300 held-out scenarios. The repair rule passed all 300.](figures/recovery-shift.svg)

[See why retries failed](research-progress.md#what-happened-without-spare-memory). The same operation can happen twice if the first attempt succeeds but the acknowledgement is lost. [Rebuild both figures](../tools/draw_evidence.py) from the public tables.

## Gallery

### 1. RTX 3090 traffic — what does idle time cost?

![RTX 3090 board energy per completed answer by schedule](visuals/graphs/graph-rtt3090-traffic.png)

| Question | Answer |
|---|---|
| What did we observe? | Median board joules per completed answer: 291.9 back-to-back, 318.4 evenly spaced, 296.4 in bursts. One board, three 18 s windows per schedule, nine requests of 128 tokens each, idle tail included. Even spacing raised the median by 9.1% relative to back-to-back requests. Burst followers waited a median 612 ms to first token. |
| Why does it matter? | Idle time and batching both shift cost; the cheaper schedule per answer may make followers wait. |
| What did we establish? | Bursts used less board energy per completed answer than even spacing and more than back-to-back traffic. Followers in a burst also waited in the queue. |
| What remains unsolved? | No qualification, no independent accuracy claim, one board only. Cannot rank devices or set a fleet policy. |

**Source:** README.md · Findings from GPU Inference Lab · RTX 3090. [Public claim ledger — traffic](research-progress.md#public-claim-ledger).

---

### 2. MI300X speculative decoding — does verification change the answer?

![MI300X code-prompt throughput by method](visuals/graphs/graph-mi300x-throughput.png)

![MI300X exactness: answers matching target-only tokens](visuals/graphs/graph-mi300x-exactness.png)

| Question | Answer |
|---|---|
| What did we observe? | Code-prompt throughput (medians of 3 instrumented runs): target-only 222.1 tok/s, GPU drafting 151.7 tok/s, GPU drafting with serial verification 97.6 tok/s. Exactness: default verification 0 of 12 patched answers matched all 512 target-only tokens; serial verification 12 of 12. Close choices at code position 205 and prose position 133. |
| Why does it matter? | Faster verification can change a close token choice. Serial checks restored exact output at a throughput cost. |
| What did we establish? | On two prompts, serial verification preserved target-only tokens; default did not. Throughput and exactness move in opposite directions. |
| What remains unsolved? | Two prompts only. No energy measurement accompanies throughput. No cross-model or cross-device ranking. Exactness is relative to target-only output. |

**Source:** README.md · Findings from GPU Inference Lab · MI300X. [Public claim ledger — draft](research-progress.md#public-claim-ledger).

---

### 3. CPU burst fixture — how many answers qualify?

![CPU burst fixture — nine-request outcome breakdown](visuals/graphs/graph-burst-qualification.png)

| Question | Answer |
|---|---|
| What did we observe? | Nine synthetic requests in an 18 s window at simulated 10 W board draw: 3 correct and timely, 5 correct but late, 1 wrong and late. Gross energy 180 simulated J including a 48 J idle tail (final 4.8 s). |
| Why does it matter? | Late and wrong work consumes energy but does not qualify. Efficiency must divide by qualified answers, not completions. |
| What did we establish? | `180 J ÷ 3 qualified = 60 simulated J per qualified answer`, for this one synthetic fixture. |
| What remains unsolved? | Simulated power throughout; service fails by design even when replay passes. One window; no physical observation. |

**Source:** README.md · Run the CPU benchmark. `python -I tools/audit_traffic.py examples/traffic`. [Public claim ledger — burst](research-progress.md#public-claim-ledger).

---

### 4. Deadline sensitivity — how much does 2 ms cost?

![Illustrative first-token deadline sensitivity of JQA](visuals/graphs/graph-deadline-sensitivity.png)

| Question | Answer |
|---|---|
| What did we observe? | Illustrative arithmetic holding gross energy at 100 J. First-token times 410, 450, 480, 499 ms → 4 of 4 timely, 25.00 JQA. Times 410, 450, 480, 501 ms → 3 of 4 timely, ≈33.33 JQA. One request crossing the 500 ms inclusive deadline moves the ratio by a third. |
| Why does it matter? | Service is a distribution over deadlines, not a single speed. A tiny deadline crossing materially changes efficiency. |
| What did we establish? | JQA is highly sensitive to the deadline boundary when gross energy is fixed. |
| What remains unsolved? | Illustrative only; does not establish why latency changed. Gross energy held at 100 J to isolate the denominator. Not a measurement. |

**Source:** research-progress.md · Does monitoring change the score?

---

### 5. Research inventory — what was measured?

![Audited inventory — counts by category](visuals/graphs/graph-gpu-inventory.png)

![Inventory — window verdicts and energy status](visuals/graphs/graph-inventory-summary.png)

| Question | Answer |
|---|---|
| What did we observe? | Reviewed selection dated 13 December 2026: 6 leases, 3 GPU types (RTX 3090, H200, MI300X), 2 checkpoints, 7 workload labels, 100 request rows, 72 CPU trials. Of 70 window records: 6 pass, 56 fail, 8 warmup. Energy status of the same 70: 37 consistent, 25 invalid, 8 unavailable. |
| Why does it matter? | Defines the scope of public discussion and what can (and cannot) be challenged. |
| What did we establish? | The counted subset and its counting rules; consistency is not calibration or qualification. |
| What remains unsolved? | Not a census; no program-wide counts of boards, qualified answers, calibrated measurements or independent replications. Underlying records restricted. |

**Source:** research-progress.md · Counting the research subset.

---

### 6. Owned deadline cliff — one millisecond moves 9/9 to 0/9

![Owned synthetic fixture — qualification vs. deadline](visuals/graphs/graph-owned-deadline.png)

| Question | Answer |
|---|---|
| What did we observe? | Scripted fixture: 9/9 requests qualify at a 400 ms deadline; 0/9 qualify at 399 ms. |
| Why does it matter? | Qualification rules and deadlines must be prespecified; a millisecond can move the ratio from full to zero. |
| What did we establish? | Deadline sensitivity is extreme in this scripted case. |
| What remains unsolved? | Scripted times and energy, no physical evidence. Illustrates a principle, not a hardware behavior. |

**Source:** research-progress.md · Public claim ledger (owned).

---

### 7. Runnable public synthetic controls

![Energy per qualified unit across CPU examples](visuals/graphs/graph-synthetic-controls.png)

| Example | Qualified | Energy | Ratio |
|---|---|---|---|
| Serial traffic (burst fixture) | 3 of 9 | 180 simulated J | 60 JQA |
| Scheduled stepping | 2 of 4 | 20 simulated J | 10 JQA |
| Coding task | 1 verified task | 8 simulated J (incl. 5 board J) | 8 JQT |

| Question | Answer |
|---|---|
| What did we observe? | Three runnable CPU controls, each with a different workload and energy boundary. |
| Why does it matter? | Readers can reproduce the arithmetic and challenge the verifier without a GPU. |
| What did we establish? | Reproducible simulated ratios for three fixtures. |
| What remains unsolved? | All simulated; scores cannot rank hardware or establish physical savings. |

**Source:** README.md · Run the CPU benchmark. [Public claim ledger — scheduled, repair](research-progress.md#public-claim-ledger).

---

## How to reproduce

From the repository root, with Matplotlib 3.10.8 and NumPy 2.3.5 installed, regenerate the charts from the public evidence file.

```sh
python -I tools/viz/generate_graphs.py
```

The script reads [`../tools/viz/public_evidence.json`](../tools/viz/public_evidence.json) and writes PNGs to `docs/visuals/graphs/`. Each figure embeds its source, units, boundary, sample size and limitations.

---

## Limitations (gallery-wide)

- Every number is drawn from public summaries or synthetic fixtures in this repository.
- No private traces are used; no new experiments were run.
- Historical hardware summaries used different workloads, runtimes and boundaries. Do not rank devices across them.
- Consistency, agreement or reproducibility of a fixture does not establish meter accuracy, calibration or a physical effect.
- Where evidence is insufficient, material is presented as illustration or future research direction, not a result.

---

## Related

- [Technical publication library](blog/) — eight publication-candidate drafts.
- [Public claim ledger](research-progress.md#public-claim-ledger) — the machine-readable source of record.
- [Verification](publications/verification.md) — independent replay and eligibility.
