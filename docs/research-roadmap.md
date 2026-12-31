# Research roadmap

**Latest studies** · [Route revisions](research-progress.md#did-the-team-change-its-route) · [First token delivery](research-progress.md#who-waited-longer-for-the-first-token) · [Prompt reuse](research-progress.md#what-did-a-larger-cache-save) · [Memory limits](research-progress.md#what-happens-when-the-cache-outgrows-memory) · [Rules, models and review](#when-can-rules-handle-the-whole-task) · [Restart readiness](#when-is-a-restarted-worker-ready) · [Batching and cancellations](#what-can-go-wrong-while-waiting-for-a-batch) · [Retries](#when-does-a-retry-help) · [Cache behavior](#can-a-runtime-setting-change-the-answer) · [Unfamiliar documents](#ep65-where-does-a-model-add-value)

## Can an earlier stop preserve the final decision?

[Outcome Lab](evaluation-methodology.md#outcome-lab) shows why an individual correction and a useful team outcome can diverge. A prospective comparison should match the workload and arrivals, freeze the stopping rule, and recheck each originally correct choice. Count gains, losses and infeasible actions separately. Keep interrupted runs in the service denominator. Measure preparation, service and recovery over the same boundaries and check that independent meters support the same conclusion.

Two useful controls require no hardware. Reorder a [fixed set of choices](../verification/README.md#which-seat-is-yours) without changing their meaning. Then replay a late correction after a simulated failure. Check whether the restored decision still refers to current evidence and whether a repeated delivery would create a second effect. These are proposed evaluation questions.

## How many agents can finish in twenty minutes?

**[Sustained service recovery](research-progress.md#can-a-team-reject-a-plan-that-fails-a-check)** used a 20-minute measurement window on Graviton4, with setup and shutdown outside the measurement. Four workers served 128 persistent roles. They completed 32 team updates. A 67.75-second gap between valid completions coincided with memory exhaustion. The study is paused for review. No other CPU or GPU run is scheduled for this study.

The [earlier pilot](research-progress.md#what-changes-when-agents-share-clues) used a different limit that included setup and shutdown. Its 256 roles finished three turns each before the cap.

### What would explain the repeated choices?

[All 128 roles repeated their previous decision in the next proposal](research-progress.md#did-individual-agents-reconsider-their-plans). The [memory stall](research-progress.md#did-the-work-last-the-full-twenty-minutes) came after the last scored update. Two questions remain open.

| Question | Proposed comparison | Measure |
|---|---|---|
| Where did memory grow? | Follow the parent process and every model server through loading, inference and recovery. Separate private, shared and file-backed memory. | Memory by process alongside time since the last valid reply |
| Why did agents repeat their choices? | On the same observations, rotate the letter assigned to each plan. Separately vary whether prior choices are visible. | Repeated letters, repeated actions and violations visible to the individual role |

A warning left all 12 flagged plans in first place. A further comparison could have a controller reject infeasible actions before execution and measure both prevented violations and missed valid alternatives. These are proposals for review. No follow-up run is scheduled.

### Longer studies awaiting budget


These proposals need a separate budget decision before changing the time cap. No long run is scheduled.

| Study | Proposed objective | Logical agents | Time per CPU |
|---|---|---:|---:|
| V39 | Investigate a distributed service failure | 32 | 1 hour |
| V40 | Collaborate on software diagnosis, repair and tests | 64 | 2 hours |
| V41 | Coordinate persistent memory, delegation and retries | 128 | 4 hours |
| V42 | Run a research team with dynamic allocation and independent review | 256 | 8 hours |

Compare deadline completion, wrong decisions, evidence transfer, duplicate calls, context growth, memory pressure and recovery. Use energy claims only with adequate metering. The short pilot cannot establish long-duration behavior.


## When should an agent ask for review?

A laptop assistant recommends a cache key. Six more roles agree. A simple test can still find two records that collide. Our [Arm study](research-progress.md#when-all-seven-roles-agree) motivates a practical question. When should the system check a rule, request another opinion or defer to a person?

- **Compare the same work.** Replay unseen cases with a direct answer, a deterministic check and a model review. Keep related cases together and reverse the run order.
- **Protect the user.** Count harmful reversals and missed deadlines separately. Require a check against the original evidence before allowing an action.
- **Measure the whole device.** Include setup, retries and recovery. Compare correct decisions delivered on time per joule on metered hardware, alongside elapsed time and peak memory. Leave energy unknown where it cannot be measured.

### Can a checker catch a valid but expensive route?

In the [Graviton4 routing study](research-progress.md#did-the-team-change-its-route), 19 of 37 revised choices met all requirements but cost more than another eligible option. A feasibility check would accept them. Checking all three routes and ranking the eligible ones by cost gives an exact answer.

**Proposed offline test.** Compare the original proposal, the reviewed decision and a program that rejects invalid routes and ranks the remaining options by cost. Include cases where the best route stays the same, changes, ties or disappears. Keep every version of a scenario in the same evaluation group. Report invalid choices, excess cost, missed improvements and unnecessary reviews separately.

**Before a new hardware run.** Freeze the scoring rules and reserve fresh scenarios. Change only the answer labels first, keeping prompt length and context settings fixed. Test context changes separately. Measure actual time and energy savings only in a paired live experiment with the appropriate instruments.

## Independent measurement

Our next public evidence goal is one consented board window followed by independent reproduction. Paired stress tests and external calibration answer separate questions. [Run the challenge](../verification/README.md#one-window-challenge).

Challenge the service result with equal arrivals, independent board metering, memory transaction counters and an AMD port that preserves its distinct measurement boundary. [Explore a synthetic decision](evaluation-methodology.md#should-we-spend-longer-on-one-answer).

We are also exploring an [evidence-driven autonomous research loop](#autonomous-research-loop). We propose a human-supervised process for planning experiments, preserving execution context, independently checking results, and selecting the next informative question. Deployment and validation remain open.

[Accelerator scenarios and TPU test sequence](#accelerator-scenario-coverage)

## A year of edge inference tests

**Proposed work.** Can a device answer more requests correctly on one battery charge without making long requests wait longer? The [first token study](research-progress.md#who-waited-longer-for-the-first-token) makes that second condition important. The shared CPU host supplied no electrical measurements.

| Window | Question | Evidence needed |
|---|---|---|
| Months 1–3 | How much power does local inference draw? | Measure whole-device energy on a laptop and an Arm device. Include quiet periods, retries and recovery. Report meter coverage and temperature. |
| Months 4–6 | Who loses when short jobs go first? | Compare matched bursts and sustained traffic. Report waits by prompt length and caller, including abandoned requests and missed deadlines. |
| Months 7–9 | Can shorter histories preserve meaning? | Test compression on new cases where an old instruction changes the answer. Count lost exceptions, incorrect decisions and unnecessary reviews. Include compression costs. |
| Months 10–12 | Can measured outcomes guide the planner? | Compare a policy rewarded for correct, timely work per measured joule with a fixed rule. Repeat on unfamiliar workloads and devices. Check the worst affected callers separately. |

Keep the current policy if the gain disappears on repeat, energy coverage is incomplete or any group exceeds its agreed waiting limit.

## When can rules handle the whole task?

**EP63–64 · CPU and A100 · Summary only.** A synthetic order named a recipient and described two events. The service had to choose the right account, respect holds and cancellations, and return a signed amount or a justified null. Sending a case for review earned no credit. No real payments were involved.

On CPU, a small set of rules answered 12 of 16 requests correctly within two seconds. The policy sent the other four to the model. One of those four produced a correct answer, late. Direct Qwen made 16 calls with no correct answer by the deadline. The model ran serially. A socket timeout did not enforce the intended total time limit, so a separate longer run checked completion. Both runs agreed on the timely counts.

### What did the model contribute on A100?

EP64 repeated 48 cases on one A100 40 GB. The set combined 16 earlier cases and 32 variations of eight histories. It included 28 numeric answers and 20 cases where the right response was null. The rule dictionary and test language were designed together.

![Outcomes per set of 48. Direct Qwen got 10 right and 38 wrong. The combined method got 25 right and referred 23. Expanded rules got 48 right.](figures/routing-outcomes.svg)

For example, a worker was due −15 units after a freeze was lifted. Direct Qwen selected 45 from the supplier account. The combined method sent the case for review. The expanded rules returned −15.

The combined method answered 20 cases directly. For 28 others, it asked Qwen to identify the events and checked the proposed codes against the text. Five passed. The remaining 23 went to review, including three cases where direct Qwen had returned the right answer. The expanded rules could interpret every accepted phrase on their own.

| Three complete cycles | Model calls | Correct within 2 s | Wrong | Review | Board joules per timely correct answer |
|---|---:|---:|---:|---:|---:|
| Direct Qwen3-4B Q4_K_M | 144 | 30 | 114 | 0 | 134.89 |
| Rules with model check | 84 | 75 | 0 | 69 | 39.91 |
| Expanded rules alone | 0 | 144 | 0 | 0 | 17.61 |

Each method saw the same 48 inputs three times. Two cycles spaced bursts 750 ms apart and one used 400 ms. The model ran in one serial slot. Time starts at scheduled release. A fourth cycle stopped before the rules-only window, so its two completed windows are excluded from this table. The planned 250 ms comparison did not run.

**Energy boundary.** Divide total board energy from first release through recovery by the timely correct count. The model stayed loaded on the GPU even when the CPU handled every decision. Board energy excludes host work, startup and the cost of human review. Whole-window readings agreed within 1%, but one recovery segment differed by 6.79%. We cannot claim isolated recovery savings, equivalent quality or a lower bill.

**What could break the result?** Swapping ledger rows changed direct model correctness in four of 16 new pairs. Conversely, a phrase outside the dictionary can send the case straight to review. The current model check can reject an interpretation only after the rules recognize the language. This test cannot show whether a model can resolve unfamiliar language.

### EP65 Where does a model add value?

**EP65 · CPU · Summary only.** The frozen rules sent all 16 new synthetic documents to review. Twelve had a definite answer and four required review. The documents came from the same author, so independent testing remains open.

Direct Qwen and the rules-first route each sent 15 to review and incorrectly blocked one. An independent check caught the unsupported block and sent that case to review too. **No model route recovered a correct resolution, even without a deadline.** All 48 model calls across the three routes returned proposals after two seconds. Faster hardware alone would leave the interpretation errors unresolved.

### Can a recovered answer still be used?

**EP66–68 · Local CPU simulations.** A worker saved a proposal, then checked the current approval again before acting. When acknowledgements went missing, a receiver that recognized repeat deliveries suppressed 12 duplicates. Each of 13 eligible requests had one simulated effect. In a control without that protection, a lost acknowledgement caused two effects.

After simultaneous process failures, all three responses that had reached durable storage came back unchanged. All three had expired. A recovery report should show separately whether the answer survived, whether permission still held and whether the original deadline passed.

### When does a retry help?

**EP69–72 · CPU · Separate synthetic panels.** Reusing the computation for shared instructions cut median latency from 2,978 to 1,196 ms across eight clean requests in EP69. Correct classifications fell from six to five. Could we spot the requests that needed a fresh pass?

- In EP70, selective recomputation matched a full pass on all 16 records. Both were right on only 11. Agreement with the baseline can preserve its errors.
- In EP71, a similarity test took longer than ordinary reuse for the same coverage.
- In EP72, the service retried when the two leading first-token scores were close. The original two-second clock kept running.

![EP72. Six of 15 eligible actions qualified with reuse, three with selective retries and zero with unconditional retries.](figures/retry-deadline.svg)

| EP72 policy | Model calls | Correct labels out of 18 | Verified on time out of 15 eligible | Total time |
|---|---:|---:|---:|---:|
| Reuse shared instructions | 18 | 9 | 6 | 25.45 s |
| Retry when scores are close | 21 | 7 | 3 | 31.19 s |
| Always run a second, full pass | 36 | 7 | 0 | 72.23 s |

All policies started with a cached prompt. The median covers all 18 requests. An action qualified only if the recipient and signed amount were correct and verified within two seconds. The three blocks of six include preparation in total time. Call counts exclude preparation and totals exclude common server startup. All actions were simulated.

**Decision.** Retire this retry trigger. One retry corrected an answer too late, one replaced a correct answer with review and one kept a case in review. The policies also saw different cache histories. The three late retries and the three lost timely actions overlap on only two records. The next question is whether reuse itself can change a decision.

### Can a runtime setting change the answer?

**EP73–75 · Qwen3-4B Q4_K_M on one CPU setup · Summary only.** In EP73, changing the preceding request changed the classification of two selected documents even though the target tokens stayed fixed. Preparing the shared instructions separately removed that dependence in both examples. Another case still regressed against a full pass.

EP74 showed why scores alone can mislead. Building the same prefix with additional text changed scores on all 12 fresh documents. **Zero answers changed.** Each pass got eight right.

EP75 held the 68-token input fixed and changed the microbatch limit, the maximum number of tokens the runtime could process together in one step. We compared preparing the 44 shared tokens alone with preparing all 68 and keeping the first 44. Each setting ran twice in opposite orders.

![Correct classifications per pass on six documents. At microbatch limits of 63, 64 and 65, standalone preparation scored three each time. Joint preparation scored three, one and one.](figures/prefix-decisions.svg)

At 64, two correct classifications became requests for review. In a follow-up on those two examples, we exchanged the retained and remaining portions of the saved state. Across eight calls on a fixed server, the answer followed the retained portion every time.

**What operators can check.** Replay the same requests under both settings and inspect each changed decision against a reference answer. Record which cases move to review. These selected cases establish no universal threshold, kernel cause or safe deployment setting. The studies do not measure GPU energy or production costs. The underlying traces remain private.

### Could a learned router beat a fixed rule?

**Closed CPU study · EP74 and EP75 · Summary only.** At the original two-second deadline, preparing the shared prefix on its own already delivered as many verified answers on time as a router that could see every recorded outcome before choosing. That left no room to improve the count by picking among those same options.

At other deadlines chosen after inspecting the data, an offline contextual bandit sometimes won individual trials. No tested configuration beat the strongest fixed choice on average. Repeated trials reused documents, and there was no untouched final test. We kept the fixed rule as a reference. This study measured no GPU energy savings and did not test recursive self-improvement.

[How to test a new scheduling decision](publications/rl-inference-energy.md#when-is-learning-worth-testing) · [Inference under resource constraints](#inference-under-resource-constraints)

### When a correct table leads to a wrong explanation

**Research note · Exploratory observation and proposed tests**

A research assistant read a summary of our [CPU cache study](#can-a-runtime-setting-change-the-answer). It quoted the latency ranges correctly and assigned them to the wrong settings. We had given it three numeric identifiers for execution strategies without a legend. The experiment also used three numeric microbatch limits. The assistant guessed a correspondence between the two.

After we supplied the definitions in the same conversation, the assistant correctly separated timing from acceptance. It still mislabeled an individual decision. A correct total can hide a wrong explanation of who was affected.

#### Two questions for every request

The CPU study used six synthetic documents, three microbatch limits and two passes per limit. That gives 36 observations per strategy, **not 36 independent documents**. The two-second clock included restore and verification where applicable and excluded one-time preparation of the saved state.

| Strategy | Met deadline | Accepted within deadline | On time but unaccepted |
|---|---:|---:|---:|
| Full recomputation | 0/36 | 0/36 | 0 |
| Shared prefix prepared alone | 36/36 | 18/36 | 18 |
| Shared prefix prepared with extra text, then trimmed | 36/36 | 10/36 | 26 |

```mermaid
flowchart TD
    R["108 CPU observations"] --> T{"Within two seconds?"}
    T -->|No| L["36 late"]
    T -->|Yes| V{"Verifier accepted?"}
    V -->|Yes| A["28 accepted on time"]
    V -->|No| U["44 on time but unaccepted"]
```

Timing alone ruled out every full recomputation under this deadline. It cannot explain the 44 unaccepted cached requests. A late result may still be semantically correct. A deferral and an incorrect answer also have different consequences for a user.

When the limit moved from 63 to 64, scores changed on all six joint comparisons and **two winning classes changed**. One went from payroll to review, the other from supplier to review. The assistant described both as supplier cases. Counting changed cache elements, comparing output scores and checking final decisions answer three different questions.

#### What went wrong in the audit

We pooled the measurements across limits, omitted a field definition and asked for more detail than the aggregates could support. The follow-up supplied corrections and kept the earlier answer in context. Prompt length, conversation history and response length also changed. This was a debugging exercise. It cannot establish that formatting caused a quality, cost or latency improvement.

The CPU measurements and the assistant's interpretation are separate experiments. Neither establishes energy savings, a hardware fault or a universally safe batch size. The table summarizes internal observations. The raw records are private.

#### A proposed evidence format

Keep one observation per request and a separate comparison linking two observations. This example uses invented identifiers and values to illustrate the distinction.

```json
{
  "observations": [
    {"id":"a","case":"example","strategy":"joint_trimmed","cap":63,"elapsed_ms":900,"deadline_ms":2000,"decision":"payroll","accepted":true},
    {"id":"b","case":"example","strategy":"joint_trimmed","cap":64,"elapsed_ms":910,"deadline_ms":2000,"decision":"review","accepted":false}
  ],
  "comparison":{"before":"a","after":"b","changed_class":true,"energy_j":null,"energy_status":"unmeasured"}
}
```

For a real study, retain the source revision, record locator, pass, input identity and clock definition. Derive deadline compliance from unrounded times. Compute transitions from paired records in a declared direction. Keep cache differences separate from score differences, with units and reference states. Return “unknown” when the records cannot support a claim.

#### What to test next

| Audience | Proposed test | What to check |
|---|---|---|
| Model training and evaluation | Give the same facts in prose and labeled records. Shuffle identifiers and hold out entire document families. | Can the model preserve transition direction, distinguish deadlines from acceptance and abstain on missing evidence? |
| Inference engine developers | Replay identical inputs while varying one batching or reuse setting at a time. | Which requests lose a correct answer, defer or miss the original deadline? Include preparation and retries in end-to-end timing. |
| Accelerator and chip designers | On instrumented hardware, replay matched workloads across a dispatch boundary. Capture the actual execution path, memory traffic and energy over a defined interval. | Do changes in precision, data movement or execution order coincide with changed decisions? Report joules per accepted answer alongside coverage. |

##### How to compare assistants fairly

Freeze the questions and reference answers before testing. Use fresh sessions, matched facts and identical output requirements. Randomize order and repeat each condition. Compare prose with labeled inputs on each model. Score the same outputs before and after deterministic validation. Track retries separately. Include a calculation-only baseline for questions that need no model.

- **Cost per verified answer** = total cost of all attempts, including retries and failures, divided by verified answers. Report as undefined if none qualify.
- **Calls avoided** = baseline calls minus actual calls for the same workload, including retries. A model that abstains after being called still used inference.
- **Coverage** = verified answers divided by all assigned questions. Report incorrect answers and abstentions separately so rejecting everything cannot look like success.

These are proposed evaluations. No training, production rollout or chip comparison was performed as part of this audit.

## When is a restarted worker ready?

**EP56–58 · Three separate A100 studies.** A successful health check can arrive before the worker can serve its first customer. Different hardware variants, timeouts and preparation procedures limit comparisons across studies.

| Study | Observation | Decision |
|---|---|---|
| EP56 · 40 GB | A cached restart passed a health check in 2.03 s, then all 16 requests timed out. A completed full warm-up delivered 16 of 16 on time. | Test a representative burst before admitting traffic. |
| EP57 · 80 GB | With longer preparation timeouts and completion checks, six processes delivered 96 of 96 timely correct service answers in total. Reusing a fully seeded cache delivered the first correct answer in 2.50 and 3.01 s from launch. | Count the seed run before estimating a restart benefit. |
| EP58 · 40 GB | Both four-request probes passed. The first burst finished sooner, but one probed process missed eight later deadlines. Neither probe reduced total board energy against its paired direct restart. | Keep direct restart as the comparison. Check later bursts as well as the first. |

**Open question.** The earlier stalls remain unexplained. Use a new hardware run when aligned CPU and GPU traces could distinguish causes that lead to different fixes. The [T4 restart experiment](#how-fast-did-the-t4-server-restart) used a different workload and cannot settle that question.

### What can go wrong while waiting for a batch?

- **EP59 · Archived logs.** A retrospective warning found nine long three-request intervals among 1,826 decision points. We chose the warning after seeing the records. It has no prospective accuracy estimate.
- **EP60–61 · CPU simulations.** Waiting briefly for a fourth request passed the initial deadline test. A later urgent arrival exposed a missed deadline. A reservation protected the simulated workload only while the upstream handoff promise held.
- **EP62 · Threaded CPU test.** Across 384 schedules per method, taking already prepared work reduced initial batches of three from 351 to 163. Accepted cancellations fell from 96 to 61. In 35 races, work started before a cancellation that immediate dispatch had honored. Those extra completions earn no benefit credit. The test ran arithmetic jobs on one host. It measured no GPU throughput or energy.

These study summaries report internal experiments. Raw traces remain private. No production routing or scheduling recommendation follows from these tests.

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

See [the energy prediction research question](#research-vision-learning-to-predict-inference-energy) for how a small model might eventually support energy and performance decisions. This work remains exploratory and depends on trustworthy physical evidence.

## EP19 prefix caching study

**Proposed study.** EP19 asks which changes to an enterprise inference service deliver more correct, on-time answers per joule and per dollar. We plan to start with prefix caching because it gives us a specific prediction we can test. The more often requests share an opening sequence of tokens, the more work the server could avoid repeating.

Imagine a team sending the same extraction rules with every invoice. The first invoice totals 120 dollars. The next totals 85 dollars. If the opening tokens match, the server can reuse the model’s stored attention state for those tokens, called the **key-value (KV) cache**. It still has to read the second invoice and compute its own answer.

![The first request processes the rules and invoice A. Two alternative runs on invoice B either recompute the rules or reuse their cached state. Both must return 85 dollars.](ep19-prefix-cache.svg)

The bottom two rows are alternatives for the same request. The amounts are illustrative. Reuse can reduce **prefill**, the work of processing input tokens before generation begins. Keeping that state in GPU memory can also crowd out other requests.

The question is whether the service can deliver more correct answers on time without stale results, data crossing customer boundaries or extra delays for other users. Faster responses and lower bills are separate outcomes.

[Discuss a study](dataset-access.md) · [How we evaluate useful work](evaluation-methodology.md)

## Inference correctness and energy

**Can an optimization preserve the score and still break a task?** In this invented example, both services answer four of five questions correctly. The candidate fixes task 3 and gets a previously correct answer wrong on task 2. If task 2 matters more to the user, an unchanged score offers little reassurance.

![Synthetic comparison. Both services score four out of five. Task 2 changes from correct to wrong, task 3 from wrong to correct, and the other answers stay correct.](paired-answers.svg)

Three questions guide the next stage of research. Each has a different implication for an operator.

| Question | Why it matters |
|---|---|
| Can a simpler method handle a well-defined task? | Count incorrect shortcuts and the cost of requests that still need a model. A lower call count alone cannot establish energy savings. |
| Does reusing prior work preserve the answer? | Compare the same requests in both runs. Check the meaning of each answer even when its format is valid. |
| How much energy does the system use after its last reply? | Keep the observation window the same for both services. Some work may continue after the client receives an answer. |

### EP26 Evaluation Intelligence

**Research roadmap · Open questions.** [EP25](research-progress.md#ep25-fewer-model-calls) tested new examples of familiar tasks. EP26 asks whether an optimization still helps when the task changes, the input is messy or a mistake has greater consequences.

```mermaid
flowchart TD
    A["Compare the same requests"] --> B{"Correct and on time?"}
    B -->|No| C["Review errors and missed deadlines"]
    B -->|Yes| D{"Is energy coverage complete?"}
    D -->|No| E["Report service results only"]
    D -->|Yes| F["Check repeatability and uncertainty"]
    F --> G["Assess energy and cost separately"]
```

| Research priority | What would make the result useful? |
|---|---|
| Test unfamiliar inputs | Compare clean and messy versions of the same task. Record when a previously correct answer becomes wrong. |
| Check the cost of mistakes | Distinguish a wrong answer from a justified request for review. Use stricter criteria when an error has serious consequences. |
| Check service reliability | Report missed deadlines and the slowest replies separately for requests that still need a model. |
| Check the measurement | Test whether monitoring changes performance. Account for energy used by the host as well as the accelerator. |
| Test economic value | Establish whether the service can handle more useful work on the same hardware or reduce actual operating costs. |

A useful result can also identify where an optimization fails. Those cases belong in future evaluations so that a better average cannot hide a new failure.

### When can we skip a model call?

**Open question.** If an ordinary program can handle an entire task reliably, how much does adding a model help? The [matched-answer study](research-progress.md#which-answers-changed) motivates a comparison with the simplest working alternative.

| Proposed test | What would count as progress? |
|---|---|
| Clear instructions and unfamiliar formats | Preserve correct answers when the layout changes. |
| Missing or contradictory information | Recognize when the service should ask for clarification instead of guessing. |
| Requests that still need a model | Preserve deadlines for those requests even if the overall median improves. |
| Equivalent service quality | Measure work across the host and accelerator before estimating any savings. |

The [fallback study](research-progress.md#when-does-fallback-help) raises two follow-up questions.

- **Which requests benefit from a model?** Freeze fresh cases with corrections, unfamiliar wording and missing facts. Compare a simple program alone, a model alone and a service that asks the model only when the program cannot answer. Track recovered answers, new errors and justified refusals separately.
- **Why might the remaining requests slow down?** Replay the same requests at the same model arrival times, then vary only the spacing. Reverse the order of the runs and check starting temperature and idle power. Report latency for the shared requests alongside the whole workload.

A recommendation to keep a simple program is a useful result. [Read the EnergyPilot vision](vision.md#when-does-a-request-need-an-accelerator).

### Can a warm-up predict the next burst?

**A successful warm-up did not guarantee timely service.** On one A100, all four warm-up answers were correct. The first four service requests also passed. The next four timed out and the last eight returned correct answers too late. On an H100, a later window missed 12 deadlines after earlier four-way service had succeeded.

EP49 rechecked saved observations from EP45–48 on A100, H100, H200 and RTX 5090. Each window offered Qwen3-4B four bursts of four requests, two seconds apart. The deadline was two seconds from scheduled arrival, including queueing. A timeout past the deadline counts as a miss. An on-time answer still has to pass the answer check.

~~~mermaid
flowchart TD
    W["230 service windows · 3,680 requests"] --> S["One request in flight at a time"]
    W --> C["Up to four requests in flight"]
    S --> A["105 windows without a miss"]
    C --> B["118 windows without a miss"]
    C --> D["7 windows with 92 missed deadlines"]
    style D fill:#fff1d6,stroke:#b45309,color:#713500
~~~

The misses clustered in a few windows. The RTX 5090 run had none in either mode. Allocations differed in hardware, run order and instrumentation. Prompt wording changed after EP45. These counts describe the sample and cannot rank GPUs or establish that serial service is preferable.

#### What does warm-up cost?

On a separate A100, two warm-up bursts preceded a perfect first service window. Counting the time and board energy before admission changes the comparison.

| First service window in EP48 | Fresh process with warm-up | Restart without warm-up |
|---|---:|---:|
| Correct within deadline | 16 of 16 | 4 of 16 |
| Time spent before admission on probes and transitions | 9.491 s | 0 s |
| Board energy during service | 896 J | 1,037 J |
| Board energy including probes and transitions | 1,714 J | 1,037 J |

The extra 818 J includes the transition into service. Both totals end before recovery. Each condition ran once, in fixed order, with different starting clocks and utilization. We cannot attribute the difference to warm-up alone or claim energy savings.

**Evidence access** · EP49 reuses earlier observations. The physical results here and below are summaries. Raw traces are private and independent hardware replication remains open.

### How fast did the T4 server restart?

**On one NVIDIA T4 in a Kaggle notebook, the median time from server launch to the first successful health check fell from 74.607 seconds to 1.569 seconds when we reused a populated CUDA driver cache.** The difference was 73.038 seconds per restart in this test. We measured process restarts on the same host, with two observations per condition.

| EP55 process in run order | Health check reached | Correct out of 24 | Correct within 2 s |
|---|---:|---:|---:|
| Empty cache 1 | 74.442 s | 16 | 12 |
| Reused cache 1 | 1.576 s | 24 | 24 |
| Reused cache 2 | 1.562 s | 24 | 24 |
| Empty cache 2 | 74.772 s | 16 | 12 |

**What counted.** We ran Qwen3-4B Q4_K_M with llama.cpp b13547, CUDA 12.8 and prompt caching disabled. Each process served six bursts of four synthetic numeric requests with 512 input tokens each. The next burst waited for the previous clients to finish. We counted an exact answer within two seconds of each burst's scheduled start. Each empty-cache process had eight read errors and four late correct answers. All 48 reused-cache offers qualified.

**What the 47.55× ratio means.** Divide the two median health-check times. A separate seed process populated the cache and took 74.171 seconds just to reach its health check. Its inference work and two profiling runs are excluded from the four scored restarts. The last three bursts had similar median durations across processes (1.10–1.16 seconds). We did not measure streaming time to first token, energy or a reduction in the bill.

**A smaller test asked a different question.** In a separate Kaggle T4 session, EP54 compared eight pairs of synthetic CUDA trials after context initialization. Median host time for module loading, function lookup and a register query was 15.856 ms with a fresh cache and 0.148 ms with reuse. This timing excludes inference. Neither study directly counted cache hits.

The earlier A100 and Hopper log patterns also appeared during fast T4 updates. The long T4 pause occurred elsewhere in the logs. A shared cause remains unproven. A useful follow-up would compare fresh and reused cache directories on another host, charging cache creation to the full lifecycle.

**Evidence access** · Aggregate research observations only. Raw data and runtime artifacts are excluded.

### Where did the pause go?

**Preparing a service can move a long wait ahead of the first user request.** To see whether that helps, we counted correct answers within two seconds of scheduled arrival and charged the preparation work to the same service. We used repeated, uncached Qwen3-4B requests in groups of four. Preparation requests earned no credit.

#### Can one successful burst establish readiness?

In EP50, the A100 missed every deadline in one 16-request window, met all 16 in the next, then met only eight when the service allowed four requests in flight again. The H100 guard kept its first service traffic timely on a separate allocation. EP51 replayed the existing observations to ask whether waiting for two successes would help.

EP52 tested both rules on one fresh A100. Each policy received eight scored windows in the primary comparison. The remaining five windows are outside this comparison.

![EP52. Three policies delivered all 128 answers correctly on time. Always allowing four in flight delivered 100 and had the highest board joules per timely correct answer.](figures/dispatch-outcomes.svg)

A higher ratio can come from fewer useful answers. Always allowing four requests in flight delivered 28 fewer timely correct answers than serial serving. Energy spent on late or wrong answers still counts.

| Dispatch policy | Correct and timely out of 128 | Board J per timely correct answer |
|---|---:|---:|
| One at a time | 128 | 83.61 |
| Require one successful window | 128 | 81.21 |
| Require two successful windows | 128 | 82.80 |
| Always allow four | 100 | 104.51 |

Both rules delivered the same number of useful answers. The stricter rule used 204.642 J more across those windows. Board totals include five seconds of recovery per window and exclude startup and conditioning. The policies shared runtime history. Only one comparison where the rules chose different concurrency levels matched starting conditions.

#### What changed when we counted preparation?

EP53 compared neighboring server processes on one allocation per GPU. Each side offered 48 service requests across three windows. The prepared side also ran a separate preparation window. A100 completed both process orders. H100 and H200 completed one each.

| Process comparison | Prepared, timely and correct | Control, timely and correct | What limits the comparison? |
|---|---:|---:|---|
| A100, prepared first | 36 | 48 | Preparation missed the intended request pattern. Starting states differed. |
| A100, control first | 48 | 48 | Starting states differed. Preparation raised total energy. |
| H100, control first | 48 | 28 | The control recovery readings disagreed. Process order could explain the service difference. |
| H200, prepared first | 48 | 48 | Preparation recovery readings disagreed. Starting states differed. |

![Second A100 pair. The prepared process used 3,516.2 J for service and recovery plus 1,177.9 J for preparation and its recovery. Control used 3,556.7 J.](a100-preparation-cost.svg)

For the second A100 pair, service and recovery alone appeared to save 40.501 J. Including preparation changed the difference to **1,137.374 J more** (3,516.247 + 1,177.875 − 3,556.748). Both sides exclude shared initialization and process startup. This observation cannot establish a general cost difference.

Across all 50 windows, including preparation and extra service windows, 48 passed both meter checks. Recovery readings differed by 5.35% on H100 and 12.18% on H200, beyond the 5% limit. We withheld affected totals. None of the four comparisons met all service, starting-state, energy and cost requirements.

#### What was the server doing during the pauses?

In EP53, six intervals between server log updates exceeded one second. All six coincided with the first appearance of a particular sequence of token lengths on that allocation. **Only six of 145 first appearances were slow.** None of the 1,249 repeats exceeded one second. We counted ordered lists separately per allocation, including preparation. These patterns become visible during execution, too late to use directly for admission.

During the corresponding pauses in token delivery, the server accumulated roughly one CPU-second per second of elapsed time. Median sampled GPU utilization was zero, although some samples showed activity. The logs measure when messages arrived. They cannot identify the active CPU function, establish compilation or measure a GPU kernel.

The next test should randomize fresh versus reused caches across new processes and record host stacks and CUDA calls in separate diagnostic runs. Repeat without tracing to quantify observer overhead. Keep the same arrival schedule and verify which request patterns actually occurred.

### EP42 Memory Intelligence

**GPU and TPU research proposal.** This heading preserves the original roadmap link. The CPU study numbered EP42 is covered [below](#ep41-source-identity). EP45 measured logical transfer rates in separate copy tests. Inference traffic and energy attributable to memory alone remain unknown.

Can we reduce the data moved per correct, timely answer without making other requests wait longer?

![Illustration. Two workloads each hold one block in memory. One reads it once across the observed interface and the other reads it four times.](memory-traffic.svg)

A memory snapshot can look identical in both cases. To distinguish them, we need to know which interface the data crossed and over what interval.

| Question | Evidence needed |
|---|---|
| How much space did the workload occupy? | Bytes in use at a given time and peak occupancy over the run. |
| How much data moved? | Bytes read and written across one named interface. |
| How fast did it move? | Those bytes divided by elapsed seconds in the same window. |
| Did it save energy? | Comparable energy readings with the same coverage, arrivals, quality checks and deadlines. A board meter covers more than memory. |

#### TPU measurement

**Exploratory · No TPU result reported here.** The first question is what a researcher can actually observe. Google's [TPU monitoring library](https://docs.cloud.google.com/tpu/docs/tpu-monitoring-library) describes high-bandwidth memory (HBM) usage and compute activity. The available metrics depend on the runtime. We will check their units and update intervals before interpreting short events.

If a runtime exposes only memory occupancy and timing, we can study how much fits and how long requests take. Traffic and energy remain unknown. Even with a device energy reading, attributing joules to memory alone requires separate evidence.

**What would count as progress?** Compare prompt processing and token generation separately, then check the whole service. Count traffic from failed and late requests too. Divide total bytes at the chosen interface by the number of correct, on-time answers. If none qualify, the ratio is undefined. Report energy separately wherever a meter supports it.

[Memory measurement boundaries](publications/memory-boundaries.md) · [Accelerator architecture](playbook/accelerators.md#follow-one-tensor-through-the-hierarchy) · [Vision](vision.md#memory-intelligence)

### EP41 Source identity

**CPU follow-ups · EP41–44.** Can a service identify the right recipient when the order of the rows changes? In the [CPU follow-up](research-progress.md#did-the-service-find-more-correct-amounts), a higher score hid a persistent weakness in selecting the right amount.

| Challenge | What a reliable answer should do |
|---|---|
| Same question, rows reversed | Follow the same recipient in either position. |
| Different recipients, equal amounts | Identify the right source even when the number alone would pass. |
| Missing or contradictory evidence | Decline explicitly and keep failures and timeouts separate. |

EP41 reduced sensitivity to row order but lost some previously correct answers. In EP42, checking conflicting evidence still lost one previously correct number. EP43 and EP44 tested which instruction applied when a payment was suspended, released or cancelled. A structured record can state exactly when a hold expires. A message in ordinary language can leave the scope uncertain.

These internal CPU tests support further evaluation on independently written examples. They establish neither safe use on free text nor a reduction in energy use. Summary only, with no public raw replay.

### EP39 Who received the payment?

**Initial CPU study and internal follow-up complete.** The [A100 and H100 study](research-progress.md#which-results-repeated) reproduced some of the same mistakes on both devices. Consider two invented requests. One asks about paying a trainer to teach staff. The other asks about paying staff to attend training. The words overlap, but the recipient changes.

Our first CPU study improved overall correctness on authored examples. A fresh run still missed a previously correct answer when a request timed out. The [follow-up evaluation](research-progress.md#did-the-service-find-more-correct-amounts) tracked which answers changed and separated justified refusals from correct amounts. Deployment remains on hold.

### EP40 Accounting for energy

**Completed · Offline analysis of existing GPU measurements.** How much did energy use change, and how much did the service improve at answering on time?

```mermaid
flowchart TD
    A[Matched service windows] --> B[GPU board joules]
    A --> C[All requests]
    C --> D[Correct and on time]
    C --> E[Late, wrong or missing]
    B --> F[Joules per timely correct reply]
    D --> F
    E --> G[Report separately]
    classDef energy fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef useful fill:#dcfce7,stroke:#15803d,color:#14532d
    class B energy
    class D,F useful
```

The [replay at different loads](research-progress.md#what-changed-the-energy-ratio) separates service energy, answer quality and deadline effects. We measured CPU timing overhead separately. Local CPU measurements cannot establish the total energy used by a different host. If no reply qualifies, the ratio is undefined.

### EP36 Finding and interpreting evidence

**Completed study · H200 and B300.** Can a model help a program answer unfamiliar questions without turning a justified refusal into a wrong answer? The [latest burst tests](research-progress.md#who-waits-less) show why we also need to track who benefits when a queue shrinks.

Consider an invented example. A report says a train arrived seven minutes earlier than expected. A system can find “seven minutes” and still report a delay. We want to distinguish finding the right passage, interpreting the direction of the change and calculating the answer.

| Question | How to evaluate it |
|---|---|
| Does the model help? | Give the strongest simple program and the model-assisted service the same unfamiliar records. Count newly correct answers, lost correct answers and new errors separately. |
| Can the service recognize uncertainty? | Include missing facts, corrections and contradictory statements. Score justified refusals separately from missed answers. |
| Who benefits during a burst? | Match arrivals and deadlines. Check waiting and processing time separately for requests that use the model in both runs. |
| Does the result repeat? | Repeat the same comparison on the second GPU. Use different examples to test generalization. |

An improvement must preserve correct answers and avoid new wrong numbers. We will assess energy separately where service quality and measurement coverage allow a fair comparison. [How we evaluate fallback](research-progress.md#when-does-fallback-help)

### Power management and recovery

A response tells us when the user received an answer. To learn when the hardware settled, we also need a comparable idle reference. Energy measured after the reply includes the cost of keeping the service available. Only a controlled comparison can tell us how much we could save.

[Replay the synthetic recovery example](../verification/BOARD.md#when-does-stopping-at-the-final-reply-pick-the-wrong-winner) with `python -I verification/recovery.py`. Service A uses 8 J less through the final reply. Over the full ten seconds, service B uses 24 J less. Both deliver two qualified answers.

![Synthetic energy comparison. A uses 40 J before the final reply and 49 J afterward. B uses 48 J before and 17 J afterward.](figures/response-tail.svg)

**What remains open.** Can we reproduce a benefit on physical hardware while preserving each required outcome and deadline? A fast polling loop can return the same reading many times. We need to understand the meter’s time resolution and the cost of observation before attributing energy to a short event.

[Explore measurement limits](board-power-validation.md) · [Discuss a research collaboration](dataset-access.md)

## Predictive inference priorities

Can operators anticipate when a workload will miss its service targets? We are interested in how well predictions hold up as traffic, models and hardware change.

## Hardware Advisor experiments

The proposed [EnergyPilot Hardware Advisor](product-roadmap.md#energypilot-hardware-advisor) asks when a team should tune its current system and when more accelerator capacity would help. Areas of interest include memory use, responsiveness under load, reliability and cost per useful answer.

RTX 5090, H200 and AMD Instinct MI300X illustrate the range of systems of interest. A device name alone cannot predict the best choice for a workload. No comparative ranking is implied.

**H200 research update · 22 December 2026.** [Read the service trial summary](research-progress.md#h200-service-readiness-and-recovery). The next comparison should separate startup time from steady service and check that the same workload finishes correctly before comparing recovery energy. The cost of startup still belongs in the total.

## AMD Instinct replication

Would a finding on one platform hold on another? A fair comparison depends on equivalent work and comparable measurement boundaries. We welcome [independent replication proposals](dataset-access.md).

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

We are exploring how to compare services under realistic demand, including the effect of the measurement tools themselves. The [public examples](../verification/README.md) illustrate the questions. They do not establish deployment performance.

## Measurement Overhead

How much does observation affect the system being measured? An energy claim needs evidence that the measurement process did not create the apparent benefit.

## Scheduling Intelligence

Does speeding up one response delay another? Our [synthetic queue example](evaluation-methodology.md#should-we-spend-longer-on-one-answer) shows why operators need to consider everyone waiting for service.

## Silicon Intelligence

Which hardware observations can help explain where time and energy go? [Hardware evidence and limits](silicon-intelligence.md) explains what public tools can support.

## Diagnostics and fault tolerance

### EP27 Inference observability and recovery

**Planned research.** A user waits a minute for an answer. Did the request spend that minute in a queue, waiting for the model to load, generating tokens or recovering from an interruption? We want to show how much of the wait each stage explains and where the evidence runs out.

```mermaid
flowchart TD
    A["Slow or interrupted request"] --> B["Reconstruct the timeline"]
    B --> C{"Enough evidence to explain the delay?"}
    C -->|Yes| D["Identify the affected stage"]
    C -->|No| E["Mark unexplained time and missing signals"]
    D --> F["Check affected requests after recovery"]
    E --> F
    F --> G{"Correct service restored?"}
    G -->|Yes| H["Measure time to recovery and lost work"]
    G -->|Unclear or no| I["Keep the incident open"]
```

| Question | What we plan to measure |
|---|---|
| Where did the time go? | Queue wait, startup, time to first token, generation, retries and unexplained time. Count overlapping intervals only once. |
| Did a fault interrupt service? | Time to detection, requests delayed or lost, and completed work preserved. Keep false alarms visible. |
| Did recovery work? | Time from detection to verified restoration, correct replies within deadline, and missing or duplicate results. Include unresolved incidents in the report. |
| What did the interruption cost? | Repeated work, extra compute time and energy attributable to failure or recovery. Report shared energy separately when individual costs cannot be isolated. |
| Can we trust the diagnosis? | Trace coverage, missing readings and the [overhead of monitoring](#measurement-overhead). Distinguish an observed delay from its suspected cause. |

**An example of the accounting.** In a hypothetical 60-second request, suppose the recorded stages cover 45 distinct seconds after removing overlap. The unexplained share is (60 − 45) ÷ 60 = **25%**. The missing 15 seconds remain unassigned until further evidence explains them.

Recovery of service and [return to idle power](#power-management-and-recovery) answer different questions. A restarted process can still miss deadlines. A service can deliver correct answers while its hardware remains busy. [See the proposed incident report](product-roadmap.md#incident-review).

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

The Atlas separates two questions. The **Captured Evidence Matrix** asks what ran and what verification supports. A failed trial can have verified records and still supply no usable energy estimate. The **Pending Scenario Matrix** asks which comparison to run next, which controls it needs and what would invalidate it. The goal is physical accelerator measurement with auditable task outcomes. The following families describe proposed coverage.

- **Agentic inference.** Grow context over multiple turns with high prefix reuse. Vary tool pauses, sub-agent bursts and concurrent sessions. Compare KV retention, recomputation and memory offloading.
- **GPU execution.** Compare kernel launches, fusion and persistent execution. Investigate SRAM locality, L1/L2 reuse, memory bandwidth, PCIe transfers and idle gaps with supported counters. Allocation size alone cannot establish traffic.
- **Inference efficiency.** Separate prefill and decode. Vary scheduling, batching, quantization or speculative decoding one at a time. Record thermal behavior, power-state transitions and dynamic voltage and frequency scaling (DVFS).

### Accelerator scenario coverage

**Planned comparisons.** Each row defines a test to run or extend. A test on one stack leaves the other stacks open. Start with one representative workload per family. Reuse existing traces for scoring and schedule checks before renting hardware.

| Order | Scenario | Change one thing | What could overturn the result? |
|---|---|---|---|
| 1 | Cold start and shape changes | Repeat A, introduce B, return to A | Compilation or transfer time charged only to one arm |
| 1 | Interactive chat | Short prompt with short versus long generation | Slow token gaps hidden by throughput |
| 1 | Long context and retrieval | Move the same evidence from start to middle to end | Fast answers that cite the wrong source |
| 1 | Shared prefixes | Replay the same inputs with reuse disabled and enabled | Cache misses, eviction or a slower unrelated request |
| 1 | Bursts and continuous batching | Fixed arrivals, one versus four in flight | Timeouts, queued work or a pause after warm-up |
| 1 | Idle and resume | Sweep gaps between identical requests | Wake-up delay or energy outside the service window |
| 2 | Agents and tools | Replay tool waits, cancellation and resumption | Stale state, duplicate actions or retained memory |
| 2 | Embeddings and reranking | Vary batch size on a fixed corpus | Lower recall at k or slower tail latency |
| 2 | Vision and language | Change image resolution for the same question | Lost visual details or excluded preprocessing |
| 2 | Reasoning and speculative decoding | Compare decoding policies at a fixed answer criterion | Rejected drafts or extra tokens consume the gain |
| 2 | Precision and quantization | Change one supported format on the same model | Accuracy loss or conversion overhead |
| 2 | Mixture of experts | Balanced versus concentrated routing | Expert imbalance, dropped tokens or transfer stalls |
| 2 | Memory and host transfers | Resident versus streamed inputs at equal work | Host copies dominate or HBM capacity is mistaken for traffic |
| 2 | Mixed tenants | Add background batch work to interactive traffic | One tenant monopolizes service or misses deadlines |
| 2 | Fault recovery | Inject a controlled cancellation or worker restart in isolation | Late duplicate output, abandoned work or incomplete recovery |
| 3 | Distributed inference | One versus multiple devices at fixed total load | Collective waits or idle replicas erase the benefit |
| 3 | Split prefill and decode | Compare colocated and separated workers | KV transfer, network queuing or missing device energy |
| 3 | Training and fine-tuning | Fixed update batch with and without checkpointing | Lower validation quality or uncounted recovery work |

**Order 1** uses a single accelerator where possible. **Order 2** requires a suitable model, runtime or isolated test environment. **Order 3** needs dedicated access or a partner. A row can be designed and priced while execution remains deferred.

~~~mermaid
flowchart TD
    A["Freeze inputs, arrival times and answer checks"] --> B["Replay scoring and failures offline"]
    B --> C["Run one device with native telemetry"]
    C --> D["Check outputs and timing"]
    D --> E["Report service results with missing metrics marked"]
    D --> F["Validate electrical scope and time coverage"]
    F --> G["Report energy only for supported windows"]
~~~

#### TPU comparison sequence

| Test | Minimum evidence | Reporting boundary |
|---|---|---|
| TPU-01 · Inventory | Device kind, topology, JAX and libtpu versions, available metrics, units and update periods | Missing readings stay unknown |
| TPU-02 · Shape reuse | Synchronize inputs, separate lowering, compilation and completed execution, then check values after returning to the first shape | A matrix operation tests the runtime only |
| TPU-03 · Inference | Same model revision, tokenizer, inputs, output limits, arrival trace and answer checks as a GPU run | Report precision, padding and runtime differences alongside results |
| TPU-04 · Load | Repeat short, long and mixed requests under fixed arrivals and vary idle gaps | Include missed deadlines and recovery, keep compilation visible |
| TPU-05 · Scaling | Record mesh, sharding, per-chip work and collective time on multiple chips | Defer until multi-chip access is available |

Use the [TPU monitoring library](https://docs.cloud.google.com/tpu/docs/tpu-monitoring-library) to discover metrics on each runtime. Its default five-second duty-cycle interval can span multiple requests. A snapshot cannot locate a short stall. Follow [JAX timing guidance](https://docs.jax.dev/en/latest/benchmarking.html) for asynchronous dispatch and collect [XProf traces](https://docs.jax.dev/en/latest/profiling.html) in separate diagnostic runs with a tracing-off control.

For each scenario track NVIDIA CUDA, AMD ROCm and Google TPU separately. Record planned, offline checked, attempted, measured or independently repeated, with an evidence link for each advance. Mark unsupported features separately. Report time to first token, token gaps, end-to-end latency, failures and correct answers per second where applicable. Only compare energy over equivalent electrical boundaries with validated readings. Leave joules per timely correct answer undefined when no answer qualifies or energy is unavailable.

### Inference under resource constraints

**Proposed experiments.** Start with a familiar task. Summarize the same document on a quiet laptop, then repeat during a simulated video call. Keep the answer checks, arrival times and deadlines fixed. Check video frame deadlines too. A fast summary that freezes the call fails the test.

| Question | Change one condition | Watch for |
|---|---|---|
| How much memory does the next turn need? | Lower the memory available to the inference process in steps, with a fixed swap policy. | Peak resident memory, cache growth, paging, rejected requests and out-of-memory exits |
| Can another app keep up? | Introduce a bounded synthetic load, first CPU work, then memory traffic, then storage activity in separate runs. | Time to first token, pauses between tokens, missed deadlines in both apps and recovery after the load stops |
| Does the energy budget last? | Give each policy the same task stream and energy allowance. Count startup, service, idle time and recovery. | Correct answers delivered on time, unfinished work and total energy at the same measurement boundary |
| Can two users share an accelerator? | Add a second synthetic workload on a test GPU. Vary its memory footprint separately from its compute demand. | Device memory, queue delay, throughput and correct answers for each user |

A 12 GB phone and a 16 GB laptop describe installed capacity. Record what the system and other apps already use. A process limit on a laptop can reproduce memory pressure, but it cannot establish phone performance or battery life. Report host RAM and GPU memory separately where they are distinct. Count shared allocations once.

Run identical controls first to measure natural variation. Then alternate quiet and loaded trials in both orders. Keep enough memory available for the host, stop the synthetic load if the device becomes unresponsive and retain failed trials. Repeat on a physical device before making a device-specific claim.

[Why a skipped call may leave the GPU idle](research-progress.md#does-skipping-a-call-free-up-the-gpu) · [How we check a power reading](board-power-validation.md)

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
| [NVIDIA HGX B300](https://docs.nvidia.com/reference-architectures/hgx-ai-factory/components) and an H200 reference | Reserved Blackwell Ultra time, first on one GPU and then on a dedicated multi-GPU node, with topology, telemetry and repeat windows | For a rights-cleared 70B-class dense model, where does longer context or increased concurrency change the preferred placement? See [MoE Intelligence](#moe-intelligence) for the related research question. |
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

Progress through observation, matched interventions, offline evaluation, simulation, shadow recommendations and human-reviewed changes. The read-only Observatory supplies hardware evidence for these studies. Measured throughput, qualified completion and energy eligibility belong in the same report.

## From observations to decisions

Record supported readings first. Freeze the task oracle, deadlines and assignment unit before comparing policies. Require repeated independent groups and overlap before estimating counterfactual performance. Test a simulator on unseen traces before using it for shadow recommendations. Any physical intervention requires separate authorization and restoration checks. The [Observatory](../tools/gpu-dvfs-observatory/README.md#offline-coverage) remains read-only.

## Model and runtime comparisons

How do model and runtime choices affect answer quality, responsiveness and energy use? See the [public evaluation principles](evaluation-methodology.md#reasoning-efficiency).

## MoE Intelligence

**Open research question.** When can a mixture-of-experts (MoE) model deliver more correct, on-time answers per joule than a dense model?

An MoE model uses a subset of its experts for each token. We want to understand when that selective use of computation translates into energy savings for the service as a whole, and how the answer varies across workloads and hardware.

## Research vision: learning to predict inference energy

Could a compact model help operators anticipate energy and service trade-offs? This is an open question. A useful forecast would need to work on unfamiliar workloads and make uncertainty visible. No trained model or savings claim is announced.

## Autonomous research loop

We are exploring how human-supervised research tools could help teams choose useful questions and learn from inconclusive findings. Any recommendation would need independent evidence and human review before deployment.

**Interested in collaborating?** [Describe the engineering question](dataset-access.md) without sharing confidential material. The public roadmap describes goals. Private methods, datasets and experimental plans stay with the lab.
