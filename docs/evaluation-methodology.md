# From task contract to a verifiable efficiency claim

After installation run `python -I tools/step_demo.py steps.json` and `python -I tools/audit_step.py steps.json`. Follow [scheduled stepping](traffic.md#scheduled-stepping) for schema, controls and the separate task-level boundary.

## Six inference questions

These short articles share a [synthetic request inspector](../verification/README.md#request-inspector). Reproduce the examples from the checkout root. The teaching cases deliberately separate observed timing, modeled alternatives and what a meter can establish.

1. [When more reasoning delivers fewer useful answers](#when-accuracy-rises-and-useful-throughput-falls)
2. [The hidden cost of delaying neighbors](#which-request-caused-the-delay)
3. [Predicting duration before dispatch](#predicting-duration-before-dispatch)
4. [Why data movement matters](#following-bytes-to-the-critical-path)
5. [How monitoring can change the winner](#could-the-observer-change-the-winner)
6. [Measuring useful work across GPU architectures](#comparing-nvidia-and-amd-without-changing-the-question)

### Predicting duration before dispatch

![Forecast, data movement and evaluation paths](predictive-path.svg)

Suppose B arrives while A is still running. Service time alone is a poor completion forecast. Predict the remaining service of A, add any queued work ahead of B, then add B's own service. Under the [single-worker assumptions](#the-cost-of-one-better-answer), a prediction of 5 ms wait and 35 ms service implies 40 ms total. If A takes the longer path, B actually takes 110 ms. The forecast understates latency by 70 ms and admits work that misses its 85 ms limit. The same service estimate is exactly right in both cases. Test this difference with `python -m unittest discover -s tests -p test_neighbors.py`.

A fair evaluation freezes a simple baseline, such as the training-set median for each model. Use separate task families or templates for fitting, interval calibration and final evaluation. Store the forecast at admission. Exclude actual response length, expected answers and later queue observations. Report generation caps as censored observations. Compare mean absolute error (sum of absolute errors divided by forecast count), high-percentile error and the fraction of true durations inside the predicted interval. Group forecasts of deadline success by probability and compare with observed frequency. Include predictor overhead in the candidate's measured path.

A lower mean error can still raise incident risk. Inspect underpredictions near a deadline and count the peer losses that follow. Measure unchanged external arrivals with repeated independent blocks before interpreting modeled gains as service improvement.

### Following bytes to the critical path

In Memory & I/O the short run shows two synthetic transfer peaks at 600 MB/s. One triangular pulse transfers 0.5 × 0.030 s × 600 MB/s = 9 MB. Two transfer 18 MB. The allocation trace peaks at 1,200 MB. Using that peak as a byte count would invent more than a gigabyte of link traffic. The [fixture test](../tests/test_inspector.py) integrates the reported rates with trapezoids. Run `python -m unittest discover -s tests -p test_inspector.py`.

Inspect the link direction and whether the receiving computation actually waits for a transfer. Compare aligned DMA and kernel spans, then vary just one copy in an unprofiled comparison. Overlap can hide a real transfer from latency. A host-link trace cannot establish a cache miss or a DRAM bottleneck. Compare identical warmed prefixes before attributing reuse.

### Reading the rest of the report

In the extended synthetic arm the 480 ms power trace integrates to 72 J against a 60 J endpoint increment, a +20% gap relative to the counter. Each 120 ms period averages 150 W under linear interpolation. This deliberately inconsistent arm can explain a timing failure without certifying energy efficiency. The short arm integrates to 48 J and matches its counter by construction. Neither is calibration.

For failures preserve the event, detection timestamp, attempted recovery, requalification result and any replayed work. Count one success at most per logical ID. A restart can restore service without recovering the original request. Include retries and recovery within gross cost where declared. Withhold savings when charges or matched controls are absent.

## From a smoke test to a claim

A server can answer a prompt and still miss every service deadline. Track each offer, including rejected or late requests, against the original arrival clock. A visible answer starts at the first non-whitespace answer content. An internal generation event does not satisfy this deadline.

![Synthetic comparison. Gross energy increases from 100 to 120 J while energy per qualified answer falls from 50 to 40 J.](useful-energy-example.svg)

**Synthetic example.** In each 10 s arm, four tasks arrive. Require a correct terminal answer, visible within 1 s and complete within 5 s, both inclusive from scheduled arrival. The baseline qualifies two tasks at 100 J. A second configuration qualifies three at 120 J. Gross energy rises 20%, while joules per qualified answer fall from 50 to 40, a 20% reduction. Useful throughput rises from 0.2 to 0.3 answers/s. This is a configuration comparison. More successful answers explain the ratio change. The example cannot identify a kernel effect or show invoice savings.

Run `python -I verification/routing.py` from the root to check the example and [routing calculations](../verification/README.md). Reconstruct qualification from terminal events before using a summary. At zero qualified answers J/Q is undefined. Keep unsuccessful work inside the energy boundary.

| Term | Interpretation |
|---|---|
| Qualification stage | Device, delivery and meter controls only. A smoke response has no score. |
| Measured | Raw observations exist. Replay and comparison gates may still fail. |
| Gross board energy | Counter change in millijoules divided by 1,000. Includes idle time inside the horizon. |
| Sampled integral | Sum adjacent mean watts times elapsed seconds on bracketed boundaries. Unknown smoothing limits interpretation. |
| Observer effect | Change in measured behavior attributable to observation. Estimate against repeated unchanged controls. |
| Withhold | Missing evidence, incompatible starting states or opposing energy rankings prevent a winner. |

For normalized routing entropy use stable summation over nonzero shares. Cross-runtime comparisons may allow 16 binary64 units in the last place for entropy and its exponential only. Assignment identities, integer counts, ratios, deadlines and rankings remain exact.

Start with the [evaluation principles](evaluation-principles.md). This example follows a structured-output consumer. All numbers and outputs are invented.

### 1. Freeze the contract

The task is to count twelve items. Return a JSON object with exactly one key, count, containing an integer. Whitespace is permitted. Reject duplicate keys, extra commentary and floats. Both examples meet the same assumed service deadline. In a deployment, pin the input population, evaluator revision, reference hash, risk class and failure rules before opening the candidate results.

### 2. Challenge the evaluator

Run [the example](../tools/useful_work.py) from the repository root using Python 3.10 or newer.

~~~sh
python tools/useful_work.py
~~~

| Output | Synthetic energy | Contains 12 | Contract | Corrected J per success |
|---|---:|---|---|---:|
| A returns only the count | 6 J | Pass | Pass | 6 |
| B adds an unsupported note | 4 J | Pass | Fail | Undefined |

The substring check falsely favors B. The exact checker still charges B four joules and counts zero successes. Division by zero gives no estimate. For a single shared window with both attempts, 10 J divided by one success gives 10 J per qualified task. Never add overlapping meter domains. These two cases demonstrate a defect and cannot estimate production accuracy.

### 3. Estimate judge reliability

Reserve an independent, representative assessment set. Separate challenge cases from prevalence estimates. Split related prompts, leases and boards together where relevant. Ask two qualified reviewers to work blind. Track disagreements and have a third reviewer record the resolution and rationale. Keep ambiguity as a valid outcome. Do not tune on that assessment set.

Define positive as acceptable. False acceptance is the fraction of unacceptable cases that pass. Report false rejection, abstention and coverage alongside it. Use independent units for uncertainty. If a scorer gives probabilities, compare average probability to observed frequency in predeclared bins. A numeric rubric alone has no probability interpretation.

### 4. Preserve distinct decisions

~~~mermaid
flowchart LR
    A[Frozen input] --> B[Output and trace]
    B --> C[Task rubric]
    H[Independent review] --> V[Evaluator validation]
    C --> Q[Qualified work]
    V --> Q
    S[Service evidence] --> Q
    Q --> R[Comparison decision]
    E[Eligible measurement window] --> R
    U[Independent repeated groups] --> R
~~~

Let Q be verified on-time successes, U unresolved outcomes and E eligible joules. If each unresolved outcome could qualify, the possible range is E/(Q+U) through E/Q for Q greater than zero. If Q is zero, no finite upper bound follows. Unknown measurement scope blocks the calculation. Keep release eligibility, training rights and optimization permission independent.

### 5. Verify and monitor

Recompute each output decision and denominator from authorized artifacts in a separate environment. Verify hashes against trusted pins and use an independently provisioned signing key reference. Recheck subgroup errors after changes to the model, prompt, traffic mix or evaluator. A shift alert calls for investigation. Wait for enough new labels before drawing conclusions.

[More on qualified work](publications/intelligence-per-watt.md) · [Meter limitations](publications/counter-replay.md)

## When meters disagree

Keep the service record and the meter record separately replayable. For a bracketed interval, convert the cumulative counter difference using its documented unit and resolution. Integrate sampled power on the same clock, clipping both edges and documenting the sensor averaging period. Preserve gaps, resets and unsupported values. Two endpoints alone cannot reconstruct the interior power trace.

For positive counter energy, report both the signed gap in joules (counter minus integrated power) and its absolute value divided by counter energy. Report each window before averaging. Opposite signs can hide large errors. Shared telemetry can agree even when both readings are biased.

**Synthetic stress test.** A 100 J integral paired with 80 J and 120 J counter readings gives gaps of −20 J and +20 J. The mean gap is zero. The individual disagreements are 25% and 16.7%. Both fail an illustrative 5% screen. Retain the failure and use an independent reference for accuracy claims.

### What the trace can establish

| Observation | Supported conclusion | Missing evidence |
|---|---|---|
| First stream event | The server emitted an event | First visible answer content |
| A correct answer after its deadline | The task was solved late | On-time service |
| No power sample during a short request | Coverage is insufficient | Request energy |
| PCIe receive rate during a load | Link activity in that interval | Per-task device memory traffic |
| A timeout followed by a healthy response | Service resumed | Recovery cost without matched controls |

![Signed meter gaps cancel despite two failures](observer-effects.svg)

## Reasoning efficiency

![Illustrative token counts and useful work at two budgets](effort-example.svg)

For each offered task count one success only when its final answer passes the frozen oracle and meets both applicable deadlines. Let Q be that count and C total cost in dollars, including failed work inside the declared scope. For a positive gain, marginal dollars per additional qualified answer = (C2 - C1) / (Q2 - Q1). In the synthetic example, ($0.10 - $0.06) / (8 - 7) = $0.04. At equal useful work compare total costs directly. If quality falls, report the loss. Completion-token counts are workload descriptors. They cannot establish reasoning quality. Retain aggregate usage and permitted final answers only.

For a model comparison freeze offered requests, template versions, limits and grading. Check the actual rendered token inputs for each tokenizer. Rotate order on the same device. Count prefill, generation and recovery once inside each window. Keep cold load separate when estimating warm service. Report matched task outcomes, incomplete pairs and uncertainty across independent blocks. Never treat tokens as experimental replicates.

![Dense versus routed model comparison protocol](dense-and-routed.svg)

## Reading an I/O trace

![Storage, host link and device memory observation points](io-boundaries.svg)

Integrate a directional rate in bytes/s over elapsed seconds to estimate bytes at that link. For example, a synthetic constant 200 MB/s for 0.25 s gives 50 MB (decimal). Device-wide counts can include other activity. A copy and a kernel that overlap for 2 ms contribute only 2 ms of shared elapsed time to the critical path. Confirm attribution with correlated events in a separate profiling pass.

Recheck the five generated diagrams with `python -I tools/draw_evidence.py --check`. The two introductory illustrations are editable SVGs. Run `python -I tools/check_docs.py` to audit links. The examples describe reasoning about evidence and do not report hardware results.

## The cost of one better answer

A team tests a longer reasoning budget. Accuracy rises from two correct answers to three. Useful throughput halves. Can both be true?

Run this **synthetic CPU experiment** from a checkout with Python 3.10+. All inputs are invented. The [replay](../verification/neighbors.py) schedules work with a virtual clock. No model, traffic capture or physical meter enters this example.

~~~sh
python -I verification/neighbors.py
python -I verification/neighbors.py --shift 15
python -I verification/neighbors.py --shift 25
python -m unittest discover -s tests -p test_neighbors.py
~~~

![Synthetic first-come, first-served timelines and useful answer count as peer arrivals shift](neighbor-cost.svg)

*Black ticks mark completion deadlines. In the lower plot, both policies qualify two answers for shifts from 15 through 24 ms. The tests check every integer shift from 0 to 60 ms. Regenerate the chart with* `python -I verification/neighbors.py --draw`*.*

### When accuracy rises and useful throughput falls

Assume one non-preemptive worker, arrival order, no overlap and a 240 ms service window. The first token arrives 10 ms after dispatch. Service time includes this delay. Both deadlines run from arrival and accept equality. Only A changes its effort. Its short answer is wrong and its extended answer correct. Both peers always return correct answers.

| Request | Arrival (ms) | Service (ms) | First token limit (ms) | Completion limit (ms) |
|---|---:|---:|---:|---:|
| A | 0 | 30 or 100 | 20 | 150 |
| B | 25 | 35 | 60 | 85 |
| C | 60 | 35 | 70 | 95 |

Count an answer once if it passes the quality oracle and both deadlines. Divide that count Q by the full window in seconds. At shift zero, short effort yields 2 / 0.240 = **8.33 qualified answers/s**. Extended effort yields 1 / 0.240 = **4.17/s**. Counting correct answers alone would reverse the choice. If A were essential, neither the miss on A nor the two late peers should disappear into the average. Report each class separately.

### Which request caused the delay?

Dispatch at the later of arrival and the previous completion. Add service time to get completion. B waits 5 ms behind short A, then finishes at 65 ms. Behind extended A it waits 75 ms and finishes at 135 ms, missing its absolute 110 ms deadline by 25 ms. C finishes at 170 ms, missing 155 ms by 15 ms. A's extra 70 ms propagates through both requests. Summing the two delays measures customer impact, not 140 ms of extra GPU work.

Move B and C together by *d* ms while keeping their relative limits fixed. Under extended effort both wait max(0, 75 − *d*) ms. B can tolerate min(60 − 10, 85 − 35) = 50 ms of waiting. C tolerates 60 ms. C thus recovers at 15 ms and B at 25 ms. The shifted workload illustrates sensitivity. A deployment comparison must serve identical arrivals in both arms. With continuous batching, shared KV pressure or preemption, reconstruct actual dispatch and overlap before assigning cause.

### Energy, latency and movement per useful answer

For illustration, assign the entire window 24 J, $0.012 and 9 decimal MB of host-to-device traffic for short effort and 30 J, $0.018 and 12 MB for extended effort. These independent assumptions include failures and idle time. They imply neither measured power nor a rental tariff. Divide each total by Q and withhold all three ratios if Q is zero.

| Case | Q | Gross J | J per qualified | USD per qualified | MB per qualified |
|---|---:|---:|---:|---:|---:|
| Short, all shifts | 2 | 24 | 12 | 0.006 | 4.5 |
| Extended, 0 ms | 1 | 30 | 30 | 0.018 | 12 |
| Extended, 15 ms | 2 | 30 | 15 | 0.009 | 6 |
| Extended, 25 ms | 3 | 30 | 10 | 0.006 | 4 |

At 25 ms the extra answer improves useful work per joule while **gross energy increases by 6 J**. Cost per useful answer ties. B still spends 85 ms from arrival to completion versus 35 ms with short effort. Report the latency of all offers alongside normalized efficiency. Correlate directional link counters with copy spans before proposing a transfer reduction. Device memory traffic, link bytes and allocated cache capacity have different meanings. See the [I/O boundaries](evaluation-methodology.md#reading-an-io-trace).

### Could the observer change the winner?

At 25 ms B has zero slack on both limits. A single millisecond of additional service ahead of B can erase the apparent benefit. To test for [monitoring interference](evaluation-methodology.md#when-meters-disagree), repeat the same schedule with identical-policy controls and counterbalanced polling enabled and disabled. Keep required endpoint reads in both arms. Run intrusive kernel tracing separately. Record thermal state, clocks and initial idle time. Compare paired differences against same-policy variability and report each signed and absolute residual before averaging.

For example, 120 J from a counter and 126 J from integrated samples give (126 − 120) / 120 = +5% relative disagreement. Another window at 114 J against 120 J gives −5%. Mean signed error vanishes while mean absolute disagreement remains 5%. Neither stream establishes calibration. Missing coverage blocks energy conclusions, even if the timing result survives.

### Comparing NVIDIA and AMD without changing the question

| Decision | Evidence to preserve | Reason to withhold |
|---|---|---|
| Same task? | Rendered inputs, final-answer oracle, generation cap, deadlines, arrivals and failures | Different quality requirements or dropped demand |
| Same timing? | Host monotonic clock, device correlation markers, CUDA or HIP spans in diagnostic runs | Unbounded alignment error or observer effect |
| Same energy boundary? | NVIDIA board scope and AMD socket scope recorded separately, actual device support, raw units, counter resolution, sampling gaps and recovery | No common validated boundary |
| Same economic benefit? | Total provisioned seconds, price, failed work, retries and useful work | Missing charges or unmatched workload |

When a counter is cumulative, multiply its valid end-minus-start increment by its documented joules per tick. For sampled watts, integrate adjacent sample averages over elapsed seconds within the same boundaries. Reject resets, ambiguous scales and missing boundary coverage. Validate each instrument independently before attempting a cross-platform claim. Compare service outcomes separately when energy remains unresolved. A shared external system meter could support a common system boundary, but cannot isolate on-chip components by itself.

See the [reference measurement design](board-power-validation.md) and [public evidence ledger](research-progress.md#public-claim-ledger). This exercise establishes no hardware ranking, causal effect on a real model or policy recommendation.
