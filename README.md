# AI Inference Power & Energy Lab

EnergyEval checks **how much energy a service uses per correct, on-time answer**. Inspect token delivery, verify which evidence a reply used and count the energy spent on failures.

[Stream inspector](verification/README.md#inspect-a-stream) · [Verification kit](#verify-the-score) · [Board measurement](#can-you-trust-the-board-joules) · [Claim ledger](docs/research-progress.md#public-claim-ledger)

## What if the number is right but the answer is wrong?

[![Synthetic comparison. Service B finishes sooner and uses 10 J instead of 12 J. Returning a matching count for the wrong depot raises its energy per qualified answer from the reference’s 4 J to 5 J.](docs/figures/qualified-stream.svg)](verification/README.md#inspect-a-stream)

North and South each have 28 parcels. Service B reports South when asked about North. Checking the number alone would credit the wrong depot and reverse the ranking.

**[Open the offline inspector](verification/stream.html)** from a local checkout. Select a request, change the first-token and completion limits, or correct the depot. [Reproduce all 182 settings in C](verification/README.md#inspect-a-stream). The timestamps and energy are invented.

## What happens when a whole window fails?

In this synthetic example, all nine replies arrive on time. Five give the wrong number.

[![Three simulated windows use 30, 20 and 10 joules. Three, one and zero replies qualify. All 60 joules count, so each of the four qualified answers costs 15 joules on average.](docs/figures/pooled-answers.svg)](verification/README.md#pencil-check-for-pooling)

**The last window adds 10 joules and no correct answers.** Counting it raises the cost from 12.5 to 15 joules per qualified answer (JQA). Sum the energy across complete, nonoverlapping windows with the same contract and configuration, then divide by the total number of correct, timely answers. With zero qualified answers, JQA is undefined. Missing energy or an incomplete trace withholds the pooled score.

## Can you trust the board joules?

[![Four synthetic seconds of board power. The rail integral is 960 J, the sampled device estimate is 936 J and the device counter reports 912 J.](docs/figures/board-window.svg)](docs/board-power-validation.md#check-the-four-second-example)

**Why does the counter read 5% lower?** In this worked example, the gap is 48 J. Before attributing it to the device, check whether both clocks cover the same interval, every powered input is measured and the gap exceeds the uncertainty. The example uses invented readings. No board has been calibrated by this exercise.

| RTX 3090 bench kit | What to do with it |
|---|---|
| [Measurement guide · 14 pages](docs/GPU-Board-Power-Measurement-Guide-Revised.pdf) | Choose instruments, align rail samples with NVML and calculate uncertainty. |
| [Wiring field card · 2 pages](docs/RTX-3090-Wiring-Field-Card.pdf) | Match the exact board layout to the slot and auxiliary inputs before setup. |
| [Fillable bench record · 1 page](docs/RTX-3090-Bench-Record.pdf) | Download the blank PDF, record one window locally and keep completed copies out of Git. |

[Check the arithmetic by hand](docs/board-power-validation.md#check-the-four-second-example) · [See why a service saving can disappear](docs/board-power-validation.md#count-the-whole-lifecycle) · [Replay the synthetic benchmark](docs/board-power-validation.md#synthetic-demonstration)

<details>
<summary><strong>Can a meter miss a spike even when the sampling interval passes?</strong></summary>

[![Synthetic conformance test. A single new power reading changes a four-joule agreement into a 12.5% disagreement.](docs/figures/board-midpoint.svg)](verification/BOARD.md#what-can-happen-between-samples)

[Replay the midpoint test](verification/BOARD.md#what-can-happen-between-samples) with the Python and C++ readers. Both input series satisfy the cadence rule. Only one passes the agreement check.

</details>

## What counts as a correct answer?

EnergyPilot is building tools to trace an AI answer back to its evidence, check its deadline and account for the energy used to serve it. EnergyEval is the public verification kit.

![Fictional rail journey. A timetable feeds two displays showing 08:10. A separate track sensor records departure at 08:17.](docs/figures/departure-evidence.svg)

Suppose a model answers **08:10** twice. Both replies are fast. Both answer the wrong question. The timetable establishes intent. The sensor records what happened. In this example, the grader uses the recorded departure, so neither reply qualifies and both still cost energy. Without a trustworthy departure record, leave correctness unresolved.

[Check the scoring rules](verification/SPEC.md) · [Run the examples](#verify-the-score)

## Does removing history help?

[![A synthetic courier task. Removing an expired instruction fixes one choice but another correct answer arrives a millisecond late. Both runs qualify three of four replies.](docs/figures/context-pairs.svg)](docs/evaluation-methodology.md#context-pairs)

**The same total can hide a different failure.** [Replay the four pairs](docs/evaluation-methodology.md#context-pairs) and see why a missing power sample prevents an energy comparison even when both meters agree.

## When does preparation pay off?

[![Synthetic restart timeline. Preparing once takes 12 seconds. At three restarts the two paths tie. At four, preparation saves four seconds.](docs/figures/restart-payback.svg)](verification/restarts.html)

**Time and energy can give different answers.** At four restarts this example saves 4 seconds but uses 50 extra joules for the same 40 qualified answers. Energy rises from 10 to 11.25 J per qualified answer. [Open the interactive comparison](verification/restarts.html) locally to vary restart counts and cold fallbacks. Count only successful reuses toward payback. All values are illustrative.

## Verify the score

From a checkout with Python 3.10+, run the commands below. They need no installation, network, model or GPU.

~~~sh
python -I verification/reference.py verification/cases/keep-zero.json --pin 3fcbf7f55872d8d3f6a8e0443d98eb0dd727015804943b39354ca9b47fbf82c2
python -I verification/conformance.py
~~~

Expect `POOLED`, 60,000 mJ, 4 qualified answers and `"jqa": [15, 1]`. The audit succeeds even though two windows fail the requirement that every reply qualify. The second command checks all 21 synthetic cases.

**Try it offline.** Open [verification/pool.html](verification/pool.html) from your checkout. Switch between two windows, three windows and no correct replies. Each view includes the [original record](verification/cases), answer key and a command to verify it.

| Inspect | Start here |
|---|---|
| What counts | [Correctness and deadlines](verification/SPEC.md#ev-qual) · [Gross energy](verification/SPEC.md#ev-energy) · [Pooling](verification/SPEC.md#ev-pool) |
| How a timely reply can lose its energy score | [First-token timing and a missing recovery sample](verification/README.md#when-can-a-correct-reply-lose-its-energy-score) |
| How to reproduce it | [Input schema](verification/input.schema.json) · [Output schema](verification/output.schema.json) · [Python verifier](verification/reference.py) · [C++ reader](verification/cpp/README.md) |
| What the evidence supports | [Claim ledger](docs/research-progress.md#public-claim-ledger) · [Recount the checks](verification/README.md#check-the-evidence-coverage) · [Physical review](docs/physical-review.md) |

**8 of 56 claims have runnable checks across 7 distinct commands.** They cover simulations and synthetic records. The public hardware summaries do not include raw captures for independent physical replay.

[CPU benchmark](#run-the-cpu-benchmark) · [Qwen burst command](docs/gpu-quickstart.md) · [Compatibility](docs/gpu-quickstart.md#compatibility-and-disclosure) · [Findings gallery](docs/findings-gallery.md) · [Contribute](CONTRIBUTING.md)

## Research archive

<details>
<summary><strong>Agent and CPU studies · Decisions, timing and the request inspector</strong></summary>

**How much energy does it take to deliver a correct AI answer on time?**

EnergyEval is an open benchmark for tracing inference requests, checking deadlines and measuring energy per useful answer. Try the examples on a CPU, then explore what the hardware studies found.

[![34 role votes changed but all 32 team winners stayed the same. Nine of those winners were optimal.](docs/figures/decision-shift.svg)](docs/evaluation-methodology.md#outcome-lab)

**[Try Outcome Lab](verification/outcome_lab.html)** · Switch between individual votes and team decisions. See why the same round can improve one score and leave the other unchanged. [Read the illustrated guide](docs/evaluation-methodology.md#outcome-lab) or [check the arithmetic in C](verification/outcome.c). The vote counts come from a published study. The energy slider is hypothetical. [Test how a wrong answer or a missing sample changes the energy decision](docs/research-release.md#verify-the-cheaper-answer).

[Try the inspector](#quick-start) · [Hardware findings](#findings-from-gpu-inference-lab) · [Research roadmap](#research-roadmap) · [Work with the lab](#work-with-the-lab) · [v0.7.0](docs/RELEASE-0.7.0.md) · [Research findings gallery](docs/findings-gallery.md)

**[Which replies count?](verification/README.md#which-replies-count)** Move two deadlines by one millisecond in a synthetic stream. See why the same four replies earn a different score, then check the exported records in Python or C++.

**[Explore twenty minutes of service](verification/service_window.html)** · Four clients overlapped for 99.96% of the window. Reply counts fell from 518 to 335 across equal halves. [See what counted as useful work](docs/research-progress.md#how-much-work-survived-the-window).

**[When would skipping review lose a correction?](docs/research-progress.md#when-would-skipping-review-lose-a-correction)** · Four roles agreed on 87 proposals across two studies. Of those, 57 were wrong.

**[Did the team change its route?](docs/research-progress.md#did-the-team-change-its-route)** · The cheapest eligible option changed every time. Seven roles sharing one model kept their original choice in 37 of 37 paired decisions on Graviton4.

**[When all seven roles agree](docs/research-progress.md#when-all-seven-roles-agree)** · All seven roles selected the same option in 13 of 26 cases. In 8 of those 13, that option was wrong. See how a small model handled five synthetic tasks on Graviton4.

**New on Graviton4** · [Who gained a place in the queue?](docs/research-progress.md#who-gained-a-place-in-the-queue) A scheduling change admitted 43 more requests overall, while 471 previously admitted requests lost their place in a synthetic workload.

## Can a team reject a plan that fails a check?

**12 of 12 flagged plans still won the final vote.** In a 20-minute Graviton4 test, 16 teams of eight agents managed simulated service disruptions. Teams picked the cheapest workable plan in 9 of 32 completed updates.

**Four requests stayed in flight for almost the entire window. Yet 67.75 seconds passed between valid replies.** Available memory fell to zero, Linux killed a model server, and replies resumed before the cutoff.

**What changed after review?** Agents changed 34 of 256 individual votes. No team changed its winning plan. Across the full window, the service returned **42.65 valid replies per minute** and delivered **0.45 correct team decisions per minute**. [Check the arithmetic](docs/research-progress.md#how-many-correct-decisions-did-the-teams-deliver-per-minute).

[Try the offline agent dashboard](verification/README.md#agent-diagnostics) or [run the C example](docs/research-progress.md#can-replies-resume-while-correct-decisions-stay-flat). Both use a separate synthetic workload.

![Memory pressure, sparse samples and a gap between completions near the end of the measured window.](docs/figures/sustained-memory.svg)

[Inspect the 20-minute timeline, team votes and scoring](docs/research-progress.md#can-a-team-reject-a-plan-that-fails-a-check) · [Study roadmap](docs/research-roadmap.md#how-many-agents-can-finish-in-twenty-minutes)

## What changes when agents share clues?

**256 of 256 logical agents finished all three turns.** They identified the exact cause 108 times with one clue, 108 times after exchanging evidence and 108 times after seeing the team vote. Peak concurrency was 2 requests on one Graviton4 host.

[See the three-turn investigation, corrections, reversals and team outcomes](docs/research-progress.md#what-changes-when-agents-share-clues).

**[Which lantern leads the parade?](verification/README.md#which-lantern-leads-the-parade)** A fictional guide names the right lantern four times and the right person only twice. Change one verb and [score both parts in C](examples/parade.c).

**[Can you follow the evidence when the letters change?](verification/README.md#which-gallery-holds-the-vase)** In a synthetic museum exercise, two guides get the same number of answers right. One always says A. The other always sends visitors to the Sun gallery. Swap the key and move the vase to tell them apart.

**[Does the second agent have an advantage?](verification/README.md#does-the-second-agent-have-an-advantage)** Try a synthetic tide gauge. Reverse the serving order, then [compare joules per token and per timely answer](verification/README.md#can-higher-power-cost-fewer-joules-per-timely-reply). A 25 ms change in the deadline flips which schedule wins.

**[Which seat is yours?](verification/README.md#which-seat-is-yours)** Separate a harmless change of order from a real change of evidence with a synthetic ticket exchange.

**[Which wrong reply arrived first?](verification/README.md#which-wrong-reply-arrived-first)** Sort a fictional cinema log by dispatch or reply time. Hide one receipt to see what the log can tell you about a sign pointing visitors to the wrong hall.

## When should a model hand off a decision?

**The same messages produced different permission decisions when we reordered the choices.** Qwen3 0.6B changed its answer in 45–48 of 48 groups per host when we rotated the list in the instruction. When only the allowed output list rotated, answers varied in 2–4 of 48 groups.

![The small model changed its permission decision in 45–48 of 48 groups with instruction rotations and 2–4 of 48 with output rotations.](docs/figures/v36-overview.svg)

[See all four tests of evidence, permission rules, fallback calls and CPU cost](docs/research-progress.md#when-should-a-model-hand-off-a-decision).

## Does hiding a distractor help?

**Qwen3 0.6B got 34 of 36 right on all three CPU hosts with every record visible.** When we hid an irrelevant record and kept the numbering fixed, it got 24–25 right. When we hid the decisive record instead, it never declined to answer.

![The third position fell from ten correct answers out of twelve to three on Graviton4 and Intel and two on AMD when one distractor was hidden.](docs/figures/v31-position.svg)

[Explore the four tests of record order, missing evidence, simulated permissions and independent prompting](docs/research-progress.md#does-hiding-a-distractor-help).

## Can a model tell when evidence is missing?

**Two workers agreed 140 times. In 96 of those agreements, they chose the same wrong record.** We tested the same 48 questions across Graviton4, Intel Xeon and AMD EPYC with identical model settings.

![Two parallel workers chose the same wrong record on 31, 32 and 33 questions out of 48 across the three hosts.](docs/figures/v29-agreement.svg)

[See what changed when we removed one record, switched CPUs and replayed a scheduler](docs/research-progress.md#can-a-model-tell-when-evidence-is-missing).

## When should a model ask for help?

A larger model solved 22 of 48 new questions. Even a selector with the answer key could reach only 25 by choosing between the two measured routes. **On 23 questions, neither route produced a correct destination with decisive evidence.**

![The two routes offered an exact answer on 20 of 48 calibration questions and 25 of 48 new questions.](docs/figures/v18-overlap.svg)

The learned rule used 96 calls and deferred every question. [See the Graviton4 results, including coverage, errors and time](docs/research-progress.md#when-should-a-model-ask-for-help). These synthetic tests measured inference work and answer quality. Electricity use remains unmeasured.

## Who waited longer for the first token?

**At 8,192 input tokens, 69 of 96 requests waited longer.** Serving requests with less estimated work first cut the overall median wait from 166.94 to 99.58 ms. The longest prompts made up 3.1% of the test.

![First token received by a local coordinator. Of 3,072 matched requests, 2,095 improved. Most requests at each length from 2,048 tokens up took longer. At 8,192 tokens the 95th percentile rose from 1,310.58 to 1,765.87 ms.](docs/figures/first-token-receipt.svg)

Six CPU workers ran a tiny policy model on synthetic requests. We would check waiting times by prompt length before changing the queue.

**What if the cache no longer fits in memory?** In a separate test with 12 MiB of extra address space, two of six runs finished in RAM and all six finished with a file. At 128K input tokens, the median time to the final token was 1,654 ms with the file and 237 ms in RAM without the added limit. The file preserved all six incorrect decisions.

[See the matched requests](docs/research-progress.md#who-waited-longer-for-the-first-token) · [What did a larger cache save?](docs/research-progress.md#what-did-a-larger-cache-save) · [The 128K test](docs/research-progress.md#what-happens-when-the-cache-outgrows-memory) · [Next tests on edge devices](docs/research-roadmap.md#a-year-of-edge-inference-tests)

## Should idle agents keep checking for work?

**Waiting for a message used about 39% less CPU time in both runs.** The deadline result changed direction. Waiting cut late replies from 100 to 21 in the first run. In a smaller repeat, 19 replies were late with waiting and 15 with polling.

![Six agents on synthetic workloads. Waiting used 39.36% and 38.65% less CPU time than polling. Late replies fell by 79 in the first run and rose by four in the repeat.](docs/figures/agent-wait.svg)

We measured six local agents and their coordinator on a shared CPU system. A small classifier handled synthetic requests. No generative model ran, and no meter recorded electricity use. [See the matched comparisons and what happened during silence](docs/research-progress.md#should-idle-agents-keep-checking-for-work).

## Would four workers finish faster?

**Four workers used 14.9% more CPU time and delivered the same answers.** In a laptop test, one worker spent only 3.79 of 45.20 seconds doing the part we could split across threads. Preparing the evidence and checking the answers took the other 91.6%.

![Measured service time for one, two, four and adaptive workers. Four took 46.74 seconds against 45.20 for one. All configurations returned the same decisions.](docs/figures/worker-time.svg)

This test ran a C program on 4,096 synthetic documents. The workers shared a CPU. No language model ran. **We kept one worker as the reference.** [See the timing breakdown](docs/research-progress.md#where-did-the-time-go) · [Find the 512 missed answers](docs/research-progress.md#which-answers-did-the-checks-withhold) · [Read the power meter](docs/research-progress.md#what-did-the-laptop-meter-measure)

## What did 200 extra model calls buy?

In a separate CPU study, adding Qwen confirmation sent 22 timely correct answers to review and prevented no unsafe answers. [Compare the two approaches](docs/research-progress.md#what-did-model-confirmation-change) or [explore the earlier 18-document study](docs/research-progress.md#when-did-a-model-check-help).

**Can an agent recover when resources run out?** A learned policy passed every development case in simulation. With no spare memory in three held-out families, it passed just 17 of 300. [See how a simple repair rule compared](docs/research-progress.md#what-happened-without-spare-memory).

## Would you ship the faster result?

![CPU study with 15 eligible actions per policy. Reuse took 1,030 ms at the median and qualified six actions. Selective retries took 973 ms and qualified three. Always retrying took 3,474 ms and qualified none.](docs/figures/retry-deadline.svg)

**We would keep automatic retries off.** On one CPU, we tried asking the model again when its top choices were close. The median fell by 57 ms, yet all three retries missed the original deadline. Across the same 18 synthetic requests, total time rose from 25.45 to 31.19 seconds, including preparation and excluding server startup.

Reusing earlier computation also needs a quality check. In a separate six-document test, changing one runtime setting sent two previously correct answers to review. [See the retry comparison](docs/research-roadmap.md#when-does-a-retry-help) and [the cache experiment](docs/research-roadmap.md#can-a-runtime-setting-change-the-answer). These CPU studies measured neither GPU behavior nor energy savings.

## Did the specialists improve on the rules?

**The permission check settled 16 of 32 handoffs. The specialists settled none of the other 16.** With the models unloaded, checking permission first cut requests from 256 to 128 and overall decision time from 347.7 to 274.5 seconds. A rules-only replay reached the same final decisions as the guided team with zero model calls.

![Guided dispatch and the offline rules each got all eight permission pairs right. No system got both sides of any preference pair right.](docs/figures/v15-twins.svg)

The harder cases still had two valid destinations. On those, the guided team took 57% longer in the cold run. [See the paired challenges, response pattern and measured cost of waiting for more votes](docs/research-progress.md#did-the-specialists-improve-on-the-rules).

## Can a smaller team stop early?

**All four policies agreed on 20 handoffs and got 13 of them wrong.** In a Graviton4 test, two specialists could stop the team early if they agreed. With fixed answer order, the staged team used 135 calls instead of 209 and got nine of 24 cases right, up from seven. It also took 32.5 seconds longer in total.

![Across 24 handoffs, all four policies agreed correctly on seven, sent work incorrectly on eight and held unnecessarily on five. Four handoffs produced different decisions.](docs/figures/v14-agreement.svg)

A site can have enough capacity and still lack permission to receive the job. **Keep automatic dispatch off.** [See where the time went, how run order affected the comparison and which errors survived every policy](docs/research-progress.md#can-a-smaller-team-stop-early).

## Did a second model earn its calls?

**The reviewer answered HOLD on all 40 handoffs.** We ran the same 32 synthetic incident reports twice on Graviton4, once with a competing process using memory. In each run, 12 reports were complete enough to route directly. Of 20 handoffs, eight justified a hold. The system withheld the other 12 decisions. A fixed HOLD reply followed by the same checks reproduced every outcome.

![Both conditions delivered 12 correct routes and eight justified holds. Twelve decisions in each remained unresolved.](docs/figures/v13-decisions.svg)

Under memory contention, the scheduler reduced concurrency from eight workers to two without a failed call. [Explore the matched timings, the label experiment and a replay that recovered more decisions](docs/research-progress.md#did-a-second-model-earn-its-calls).

## Does more parallelism improve a decision?

**The team ran 3.46× as fast and made the same six mistakes.** Eight specialists reviewed each of eight synthetic incidents on Graviton4. Increasing the number allowed to run together from one to eight cut total decision time from 227.7 to 65.8 seconds. The lead always chose A. Only two cases called for A.

![Comparison of four worker caps and a separate simulated memory test. Each policy completed all 72 model calls and got two of eight decisions right.](docs/figures/graviton-v12.svg)

The fastest cap used 19% more guest CPU time than serial across these cases. Repeated prompts affected timing. [See every paired result, the memory checks and what happened when invalid proposals were withheld](docs/research-progress.md#does-more-parallelism-improve-a-decision).

## When can an incident team skip inference?

On 32 synthetic routing decisions, a parser and an eligibility check solved all 32 without model calls. Eight parallel specialists and a lead solved 8 with 288 calls. The rules depended on a predictable input format. A separate test found that extra spaces could hide a conflicting update.

![Correct, incorrect and withheld decisions, model calls and selective verification flow](docs/figures/graviton-v11.svg)

[See the eight-worker timeline, format failures and V11 results](docs/research-progress.md#when-can-an-incident-team-skip-inference)

## When holding looks like accuracy

A reviewer that always declined to choose scored 25% overall. It handled all 72 evidence conflicts correctly and missed every one of the 216 requests with an eligible plan.

![Correct plans, incorrect plans and unnecessary holds on Graviton4](docs/figures/graviton-v10.svg)

[Explore V10 results, shared errors and CPU time per correct decision](docs/research-progress.md#when-holding-looks-like-accuracy)

## Can a team agree and still be wrong?

In 144 deployment decisions on Graviton4, the first two adaptive agents agreed 58 times. On 47 of those occasions both were wrong. In all 47, they chose C. [See what the final reviewer did](docs/research-progress.md#what-happened-after-a-wrong-agreement).

![Model calls, accuracy and answer concentration for three multi-agent policies](docs/figures/graviton-v9.svg)

[Review the conflict test, rules baseline and limitations](docs/research-progress.md#can-a-team-agree-and-still-be-wrong)

## Can a second review undo a correct answer?

On Graviton4, a second model call corrected 189 decisions and spoiled 200 correct ones. Checking the first answer against structured facts cut model calls by 18.4% while leaving 446 of 1,008 decisions unresolved.

![Graviton4 paired comparison of model calls, correct answers, wrong answers and unresolved reports.](docs/figures/graviton-v8.svg)

[See the paired timings, repeated reports and limitations](docs/research-progress.md#when-does-a-second-review-help)

## When does inference help?

**[Which decision should get a second look?](docs/research-progress.md#which-decision-should-get-a-second-look)** With 64 simulated perfect reviews, checking larger branches first recovered 134 of 143 eligible approvals, up from 125 in file order.

### When can an agent skip review?

![On 102 visits, verification alone stopped 37 correct proposals and zero wrong ones. All policies finished with 40 correct answers.](docs/figures/v7-review.svg)

**V7 replay.** Requiring agreement as well as verification would send seven more correct proposals to review. Verification alone identified 2,797 recorded review tokens that could have been skipped. The other 65 visits included three useful corrections and 62 failures. The verifier checks complete rules for these tasks. This replay holds later inputs fixed and excludes verifier overhead. It measures neither live speedup nor energy savings.

[Study and limitations](docs/research-progress.md#when-would-skipping-review-lose-a-correction) · [Try the synthetic energy comparison](docs/v7.html) (download the HTML and open locally) · [Rebuild the chart](tools/draw_v7.py)

### What changed after fine-tuning?

**Fireworks follow-up.** Fine-tuning improved answer ranking from 48 to 75 correct out of 108. It also introduced seven prohibited switch recommendations across five synthetic reports. EnergyPilot keeps the rules check in control.

![Inkling 2 Small solved 10 of 36 reports in all label orders before training and 16 after. Nearest text solved 15 and structured rules solved 36.](docs/figures/fw02.svg)

[See the breakdown by task and the failure cases](docs/research-progress.md#did-fine-tuning-improve-energy-decisions) · [Rebuild the chart](tools/draw_fw02.py)

**Earlier pilot.** We trained Inkling 2 Small to diagnose delays in synthetic job reports. Its scores improved on every supplied answer. A rules parser already solved all 128 cases, so a stronger test will need independently written reports and freely generated answers.

![Fireworks pilot on 128 held-out reports. The scores use supplied answers and do not measure generated accuracy.](docs/figures/fireworks-pilot.svg)

[Fireworks pilot and scoring method](docs/research-progress.md#what-did-the-fireworks-pilot-learn) · [Prediction tests on Graviton4, RTX 3090 and H200](docs/research-progress.md#how-well-did-predictions-transfer)

![A100 study of 48 synthetic requests. Direct Qwen answered 10 correctly and 38 incorrectly. Rules with a model check answered 25 correctly and sent 23 for review. Expanded rules answered all 48 correctly.](docs/figures/routing-outcomes.svg)

**The combined approach avoided wrong answers but deferred three cases that direct Qwen got right.** Compared with direct Qwen, the combined approach kept seven correct answers and gained 18 others on this fixed set. The rules and vocabulary were designed together. [See the A100 comparison](docs/research-roadmap.md#when-can-rules-handle-the-whole-task) and [what happened on 16 unfamiliar documents](docs/research-roadmap.md#ep65-where-does-a-model-add-value).

| What we observed | Why it matters |
|---|---|
| **74.607 s to 1.569 s for a successful health check.** | On [one T4 host](docs/research-roadmap.md#how-fast-did-the-t4-server-restart), reusing a populated CUDA cache shortened restart time. These medians exclude the seed run. |
| **A health check passed in 2.03 seconds. All 16 service requests timed out.** | On one [A100 restart](docs/research-roadmap.md#when-is-a-restarted-worker-ready), the server could respond to a health check before it could handle a burst. |
| **A faster handoff cost 35 cancellations.** | In a [threaded CPU test](docs/research-roadmap.md#what-can-go-wrong-while-waiting-for-a-batch), taking ready work earlier left less time to cancel it. |
| **A 40.5 J saving became a 1,137.4 J increase.** | Counting preparation reversed the result for [one A100 comparison](docs/research-roadmap.md#what-changed-when-we-counted-preparation). Both sides delivered 48 correct answers on time. |

These are study summaries. The [verification kit](verification/README.md) explains what readers can independently check. The example below uses synthetic data.

### Can we trust a lower reading?

In [10,000 simulated decisions](docs/research-progress.md#when-should-a-lower-energy-reading-change-a-decision), accounting for measurement uncertainty avoided 193 bad switches and passed up 1,077 good ones. The guarantee depended on the assumed error bound.

![Three ways of comparing candidates under simulated meter error. The linked study gives the exact counts.](docs/figures/meter-uncertainty.svg)

### How we count useful work

![Synthetic comparison at 500 ms. A uses 120 J for 12 timely answers. B uses 96 J for nine timely answers. Replies 10, 11 and 12 miss the deadline.](docs/figures/deadline-comparison.svg)

Service B uses **20% less energy** but spends **6.7% more per correct, timely answer**. Divide the full window’s energy by the number of answers that qualify to get joules per qualified answer (JQA). A uses 120 ÷ 12 = **10.00 J** per qualified answer. B uses 96 ÷ 9 = **10.67 J**. Energy spent on late replies still counts.

## Quick start

Use Python 3.10+ in a virtual environment. The synthetic examples need no GPU, model weights or credentials.

~~~sh
git clone https://github.com/manishklach/ai-inference-energy-lab.git
cd ai-inference-energy-lab
python -I verification/inspector.py report.html
~~~

Open **report.html** in a browser. In **Overview**, select a late **XB** request, then open **Neighbors**. XB still takes 35 ms to process. The previous request delayed its start. [Follow the walkthrough](verification/README.md#request-inspector).

To reproduce the chart above, run these commands from the same checkout.

~~~sh
python -m pip install .
python -I tools/useful_work_demo.py
~~~

**Try a different deadline.** [Rescore at 550 ms](verification/README.md#challenge-a-claim). One more reply qualifies. B now uses 9.60 J per qualified answer, beating A on energy while still missing two deadlines.

</details>

<details>
<summary><strong>Hardware findings · GPU studies, replication and limits</strong></summary>

## Explore the evidence

![Include idle time and retries in board energy, then divide by correct answers delivered on time.](docs/visuals/hero-more-intelligence-per-watt.svg)

*Measurement concept · Include all work in a shared window and count only correct, timely answers.*

**What can I check myself?** The [replay guide](verification/README.md#check-the-evidence-coverage) separates runnable examples from hardware summaries. The one-window challenge uses synthetic data. We have yet to publish a physical capture that lets readers recompute board joules per correct, on-time answer.

| I want to… | Start here |
|---|---|
| Run a benchmark | [CPU examples](#run-the-cpu-benchmark) · [NVIDIA setup](docs/gpu-quickstart.md) |
| Verify a result | [One-window challenge](verification/README.md#one-window-challenge) · [Evidence ledger](docs/research-progress.md#public-claim-ledger) |
| Diagnose a slowdown | [Queueing](docs/traffic.md#when-the-queue-spends-the-deadline) · [GPU timeline](docs/kernel.md) · [Failure analysis](docs/gpu-failure-intelligence.md) |
| Evaluate an optimization | [Efficiency playbook](docs/playbook/README.md) · [Power measurement](docs/board-power-validation.md) |
| Understand the project | [Vision](docs/vision.md) · [Current capabilities](docs/product-capabilities.md) · [Publications](docs/publications/README.md) |

**Where we test.** We tested A100 and H100 on RunPod, H200 on RunPod and Modal, and B300 on Modal. [What replicated across environments?](docs/research-progress.md#where-we-test)

## Findings from GPU Inference Lab

![A100 board energy fell in all eight pairs, averaging 5.80% by counter and 6.78% by integrated power.](docs/figures/a100-paired-energy.svg)

**What did 32 fewer model calls buy us?** Timely correct answers rose from 24 to 48 across 128 requests per policy. Both policies sent every reserved case for review. [See the run order, readings and answer breakdown](docs/research-progress.md#which-requests-benefited-from-skipping-inference).

![All 92 late requests clustered in seven four-way windows across four GPU types. Each row is a separate allocation.](docs/figures/inference-windows.svg)

[Power during a burst](docs/research-progress.md#which-requests-benefited-from-skipping-inference) · [Concurrency and energy per answer](docs/research-roadmap.md#can-one-successful-burst-establish-readiness) · [Explore the deadline clusters](docs/research-progress.md#where-did-deadlines-slip) · [Why two RTX energy readings diverged](docs/research-progress.md#can-two-readings-agree-for-the-wrong-reason) · [What 20 model calls added on CPU](docs/research-progress.md#did-the-model-add-a-verified-answer)

**Monitoring can miss the very readings it is meant to collect.** During Qwen inference on one RTX 5090, inline PCIe queries coincided with 24 skipped power readings out of 214. A separate collector skipped zero out of 212. [See all six blocks and the timing test](docs/research-progress.md#when-does-monitoring-miss-a-reading).

**Can an energy total pass while both phases fail?** On one RTX 5090, all six held-out 600 ms memory pulses passed the combined check. None passed either phase alone. [See the diagnostic](docs/research-progress.md#can-a-passing-total-hide-two-failed-checks) and [compare six groups of inference measurements](docs/research-progress.md#does-agreement-survive-a-closer-look).

**Hardware summaries** · These studies used different workloads and runtimes. The public examples cannot independently reproduce the underlying traces or rank the devices.

| Study | What changed? | What to check |
|---|---|---|
| [A100 · Did fewer model calls help?](docs/research-progress.md#which-requests-benefited-from-skipping-inference) | Both board readings fell in all eight pairs. The extra timely answers came entirely from controls. | Check the reserved requests separately. The RTX 5090 repeat stopped before scoring. |
| [A100 and H100 · Answer quality under load](docs/research-progress.md#which-results-repeated) | On both GPUs, more correct replies arrived on time when fewer requests needed the model. | Separate wrong numbers from missed answers. |
| [B300 and H200 · Waiting in line](docs/research-progress.md#who-waits-less) | During short bursts, requests that still used the model waited less when other requests skipped it. | Compare the same requests and separate waiting time from execution time. |
| [H200 · When does fallback help?](docs/research-progress.md#when-does-fallback-help) | Asking a model to handle unresolved requests recovered some answers and introduced errors. | Count wrong answers separately from unanswered requests. |
| [H200 · Which answers changed?](docs/research-progress.md#which-answers-changed) | Simpler processing corrected some rule-based answers. A shared model error remained. | Compare the same requests before and after a change. |
| [H200 · Service quality](docs/research-progress.md#ep25-fewer-model-calls) | More correct answers arrived on time with fewer model calls. Energy savings remain unverified. | Check tail latency and meter coverage. |
| [RTX 3090 · Traffic](docs/research-progress.md#public-claim-ledger) | Spacing requests increased board energy per completed answer. Bursts reduced that cost but made followers wait. | Include idle time and queue delay. |
| [MI300X · Decoding](docs/research-progress.md#public-claim-ledger) | Changing how draft tokens were checked changed the answer on two prompts. | Verify the output before comparing speed. |

<a id="a100-study"></a>

### A100 and H100 study

**When should a service decline to give a number?** We repeated the same synthetic ledger questions on an A100 and an H100. Under load, selective model use delivered more correct replies on time on both GPUs. It also repeated the same wrong answers. A more cautious approach gave fewer wrong numbers but left more answerable questions unresolved.

For example, a payment amount can appear in a ledger and still belong to the wrong department. The diagram shows how we score valid replies. Missing or malformed replies never earn credit.

```mermaid
flowchart TD
    A[Ledger question] --> V{Valid reply received?}
    V -->|No| X[Failed request]
    V -->|Yes| B{Contains a number?}
    B -->|Yes| C{Correct amount for this department?}
    B -->|No| D{Was abstention correct?}
    C -->|Yes| E{Within deadline?}
    C -->|No| F[Wrong number]
    D -->|Yes| E
    D -->|No| G[Missed answer]
    E -->|Yes| H[Timely correct response]
    E -->|No| I[Late response]
    classDef good fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef error fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
    classDef missed fill:#fef3c7,stroke:#b45309,color:#78350f
    class H good
    class F error
    class G,I,X missed
```

**CPU follow-up.** The service improved its score by declining more questions that lacked a definite answer. It returned the same number of correct amounts. [See how reversing two rows exposed a remaining error](docs/research-progress.md#did-the-service-find-more-correct-amounts).

**Energy and scope · 23 December 2026 · Summary only.** On both boards, we measured fewer GPU joules per timely correct response during service. [See what repeated and why the ratio changed](docs/research-progress.md#which-results-repeated). This comparison excludes host CPU energy and post-service recovery. Whole-system savings and performance on unfamiliar workloads remain open questions. The physical traces are private.

<details>
<summary><strong>RTX 3090 and MI300X · View charts, sample sizes and limitations</strong></summary>

### RTX 3090 · What does idle time cost?

![Median GPU-board joules per completed answer: 291.9 back-to-back, 318.4 evenly spaced, and 296.4 in bursts.](docs/traffic-energy.png)

A warmed Qwen3-0.6B worker answered the same nine requests in each 18-second window. Every answer reached 128 tokens and matched its control. Sending one request every two seconds used **9.1% more board energy per answer** than sending them back-to-back, with the idle tail included. Grouping three requests every six seconds brought energy close to the back-to-back result, but queued followers waited a median **612 ms** for their first token. Each schedule ran three times on one board.

### MI300X · When does speculative decoding change an answer?

![Code throughput in the instrumented MI300X experiment: target only 222.1 tok/s, GPU drafting 151.7, and GPU drafting with serial verification 97.6.](docs/verification-speed.png)

In a separate llama.cpp experiment, we used a quantized Qwen2.5-7B target and a 0.5B drafter. At code token 205 and prose token 133, two next-token scores were close enough that verifying several draft positions together reversed their ranking. Verifying one position at a time restored the target-only scores. Across CPU and GPU drafting, **all 12 patched answers matched all 512 target-only tokens**. Default verification matched 0 of 12. The graph shows the code prompt with GPU drafting, using medians from three instrumented runs. The exactness result covers these two prompts.

</details>

<details>
<summary><strong>Evidence inventory · What was measured and what was excluded?</strong></summary>

## Research at a Glance

| Evidence | What it covers |
|---|---|
| Historical research | RTX 3090, H200, B300 and MI300X studies of startup, serving, memory and failures. There is no verified lifetime total here. |
| [Audited selection, 13 December 2026](docs/research-progress.md#counting-the-research-subset) | **6 leases · 3 accelerator types · 2 checkpoints · 7 workload labels**. The inventory separates 70 window records from 100 request records and 72 CPU-only process trials. |
| [Public replay](examples/traffic) | One pinned synthetic burst fixture. Additional [failure](docs/gpu-failure-intelligence.md), [kernel](docs/kernel.md) and [sensor](docs/gpu-dvfs-observatory.md) examples have distinct boundaries. None certifies a physical measurement. |

Of the 70 audited windows, **37 had internally consistent energy observations, 25 were invalid and 8 unavailable**. Consistency alone says nothing about answer quality. The [counting rules](docs/research-progress.md#counting-the-research-subset) separate these statuses from execution verdicts.

<a id="research-findings"></a>

## What We've Discovered

**Historical observations · restricted evidence.** Each row answers a different question. Do not rank devices across these studies. The [evidence guide](docs/research-progress.md#five-research-findings) separates each observation from the public checks you can run.

| Question | Observation and decision |
|---|---|
| When does idle time matter? | [RTX 3090](#findings-from-gpu-inference-lab) spacing raised median board energy per completed answer by 9.1% versus back-to-back arrivals (three windows per schedule on one board). Bursts reduced that cost but followers waited. Compare the whole window and user latency together. |
| Can faster verification change output? | On [two MI300X prompts](#findings-from-gpu-inference-lab), parallel draft verification changed a close token choice. Serial checks restored exact output at a throughput cost. Check token IDs before celebrating speed. |
| What does a decode step cost? | [H200 ENERGY-07](docs/research-progress.md#phase-boundaries) separated full prompt processing from one fixed-depth decode step. Prompt energy exceeded single-step energy on that placement. Neither unit prices a complete answer. |
| Does buffer reuse remove all setup cost? | [Host initialization](docs/research-progress.md#memory-placement) varied with CPU thread count in H200 tests. Time setup and restoration separately before attributing a delay to GPU memory. |
| When should we withhold a comparison? | [H200 ENERGY-06](docs/research-progress.md#an-incomplete-comparison) lost required diagnostic coverage before completing both orders. Keep the incomplete verdict. Under the [RTX traffic rules](docs/rtx-public-01.md), even a complete run with zero qualified answers has no ratio. |

</details>

## Inference under resource constraints

**What did skipping four model calls cost?** In a separate six-case laptop test, selective execution delivered four correct numbers within five seconds, up from two with shorter prompts alone. It also withheld a correct answer. [See which cases changed](docs/research-progress.md#what-changed-when-we-skipped-model-calls).

**Shorter input helped, but eight answers still failed the test.** On one laptop CPU, selecting records cut total monitored time by 78.8%. Correct answers within five seconds rose from 0 to 4 out of 12 synthetic cases. [See the paired results and limitations](docs/research-progress.md#how-much-did-shorter-input-help-on-a-laptop).

Can a laptop keep answering while you join a video call? A model that fits on a quiet device may run out of room as the conversation grows. What matters is how much memory the next request can use while other apps stay responsive.

![Hypothetical 16 GB device with a 6 GB inference footprint. As system and app use grows from 6 to 9 GB, spare memory falls from 4 to 1 GB.](docs/figures/shared-memory-budget.svg)

*Illustration only. The memory allocations are invented for this example.*

On [one RTX 3090](#rtx-3090--what-does-idle-time-cost), spacing out the same requests changed energy per answer. We want to ask a related question on shared devices. **How many correct answers arrive on time within a fixed memory and energy budget, and what happens to the other apps?**

[Explore the proposed tests for phones, laptops and shared GPUs](docs/research-roadmap.md#inference-under-resource-constraints)

</details>

<details>
<summary><strong>Roadmap, visual library and collaboration</strong></summary>

## Research roadmap

EnergyPilot is our research program for improving useful work per joule. The public tools support offline investigation. They do not control production GPUs.

| Research question | Direction |
|---|---|
| How many agents can finish a joint investigation in 20 minutes? | [CPU pilot and longer studies](docs/research-roadmap.md#how-many-agents-can-finish-in-twenty-minutes) |
| When should a service use rules, a model or human review? | [EP65 · Unfamiliar language](docs/research-roadmap.md#ep65-where-does-a-model-add-value) |
| Does the answer follow the evidence when rows move? | [EP41 · Source identity](docs/research-roadmap.md#ep41-source-identity) |
| Can we move less data and still answer on time? | [EP42 · Memory Intelligence and TPU measurement](docs/research-roadmap.md#ep42-memory-intelligence) |
| How can a service keep the answers it already gets right? | [EP39 · Who received the payment?](docs/research-roadmap.md#ep39-who-received-the-payment) |
| Why did energy per useful answer fall? | [EP40 · Accounting for energy](docs/research-roadmap.md#ep40-accounting-for-energy) |
| When does a model add value beyond a simpler program? | [EP36 · Finding and interpreting evidence](docs/research-roadmap.md#ep36-finding-and-interpreting-evidence) |
| Does an improvement survive unfamiliar or messy inputs? | [EP26 · Evaluation](docs/research-roadmap.md#ep26-evaluation-intelligence) |
| What failed, what survived and when did service recover? | [EP27 · Observability and recovery](docs/research-roadmap.md#ep27-inference-observability-and-recovery) |
| When does reuse or routing change the result? | [Prefix caching](docs/research-roadmap.md#ep19-prefix-caching-study) · [Mixture of experts](docs/research-roadmap.md#moe-intelligence) |
| Does skipping a model call free up GPU time? | [When to skip inference](docs/research-roadmap.md#when-can-we-skip-a-model-call) · [How to measure released capacity](docs/research-progress.md#does-skipping-a-call-free-up-the-gpu) |
| Would different hardware help? | [Hardware Advisor](docs/product-roadmap.md#energypilot-hardware-advisor) · [Silicon Intelligence](docs/silicon-intelligence.md) |

[Full research roadmap](docs/research-roadmap.md) · [Product roadmap](docs/product-roadmap.md) · [Measurement overhead](docs/research-roadmap.md#measurement-overhead)

## Visual research experience

The lab pairs executable benchmarks with a visual research experience: hero illustrations, scientific infographics, conceptual flowcharts, reproducible graphs and publication-candidate drafts.

| Destination | What it contains |
|---|---|
| [Research findings gallery](docs/findings-gallery.md) | Thumbnails, graphs and explanations for each public finding, with source, units, boundaries and limitations. |
| [Technical publication library](docs/blog/) | Eight publication-candidate drafts, each with a cover illustration, diagrams, public evidence and stated limitations. |
| [Visual assets](docs/visuals/) | Hero illustrations, infographics and flowcharts explaining the inference lifecycle, KV cache, measurement boundaries and the research loop. |
| [Reproducible graphs](tools/viz/generate_graphs.py) | Scripts that render the gallery graphs from [`tools/viz/public_evidence.json`](tools/viz/public_evidence.json). |

No theme is imposed; figures use neutral backgrounds and accessible labels so they read in any interface. Conceptual illustrations are labeled as such; only numbers already published in this repository appear in graphs.

## Work With the Lab

We welcome independent replication, compute grants and access to [measurement facilities and accelerators](docs/research-roadmap.md#hardware-access-and-research-grants).

### Private evidence and access requests

[Propose a collaboration](https://github.com/manishklach/ai-inference-energy-lab/issues/new?title=Research%20collaboration) with a brief, nonconfidential question. Keep prompts, logs, traces, customer data and attachments out of public issues. [Read the access policy](docs/dataset-access.md).

### Contribute

[Contributing guide](CONTRIBUTING.md) · [Challenge a score](CONTRIBUTING.md#challenge-the-score) · [MIT license](LICENSE)

</details>

## Technical reference

Expand a topic for commands, diagrams and review protocols.

<details>
<summary><strong>CPU benchmarks · Traffic, scheduling and coding</strong></summary>

## Run the CPU benchmark

Run three **synthetic controls** in [v0.5.0](docs/RELEASE-0.5.0.md). Each tests a different workload and energy boundary. Their scores cannot rank hardware.

| Runnable example | Verified outcome | Simulated energy |
|---|---|---|
| [Serial traffic](docs/traffic.md) | 3/9 qualified | 180 J ÷ 3 = **60 JQA** |
| [Scheduled stepping](docs/traffic.md#scheduled-stepping) | 2/4 qualified | 20 J ÷ 2 = **10 JQA** |
| [Coding task](examples/coding) | 1 verified task after repair | **8 JQT** including 5 board J counted once |

**Python 3.10+ · synthetic workload · no GPU, credentials or model weights.** In an activated virtual environment:

~~~sh
git clone https://github.com/manishklach/ai-inference-energy-lab.git
cd ai-inference-energy-lab
python -m pip install .
python -I tools/demo.py trial
python -I tools/step_demo.py steps.json
python -I tools/audit_step.py steps.json
python -I tools/audit_coding.py examples/coding/task.json
~~~

Use fresh output paths each run. The serial demo freezes three bursts of three requests, verifies the result against a published digest and changes a temporary copy. Both verifiers must reject the edit.

| What to look for | Expected result |
|---|---|
| Task and service | Both **FAIL** by design. Five answers are correct but late. One is wrong and late. |
| Qualified work | 3 of 9 deliver the exact digit and end token within the 500 ms first-token and 1,000 ms completion deadlines. |
| Energy | 180 simulated J ÷ 3 = **60 simulated J per qualified answer**. The 48 J idle tail is already included. |
| Evidence | Independent replay succeeds even though the service fails. The original files remain in `trial/`. |

> **[When can you compare results?](docs/research-progress.md#when-to-withhold-a-comparison)** Synthetic replays test the verifier. The [claim ledger](docs/research-progress.md#public-claim-ledger) limits what historical hardware summaries support. Proposed tests need independent physical validation.

Inspect `trial/plan.json`, `trace.json` and `report.json`. To replay on a second machine, transfer the directory and run `python -I tools/audit_traffic.py trial` from a trusted checkout. [Individual CLI steps and pinned digest](docs/traffic.md) · [v0.4.0 release notes](docs/RELEASE-0.4.0.md).

![Synthetic request counts. Three qualified, five late only, one incorrect and late.](docs/qualification.svg)

</details>

<details>
<summary><strong>Verification · Replay commands, independent readers and full test suite</strong></summary>

| Question | Try it offline from the checkout |
|---|---|
| Why did four correct answers arrive late? | Run `python -I verification/inspector.py report.html`. Open the file and select **Inspect upstream requests**. Use **Paired decision** for [a separate nine-offer case](docs/evaluation-methodology.md#should-we-spend-longer-on-one-answer). |
| Can an independent reader verify the score? | [Replay the one-window challenge](verification/README.md#one-window-challenge), then tighten a deadline. See the [physical collection protocol](docs/physical-review.md) for the separate hardware requirements. |
| Can saving energy delay another request? | Run `python -I verification/decision.py`. The synthetic alternative saves one joule and delays a peer by 75 ms. Expect **WITHHOLD** and exit code 2. [Inspect the decision](verification/README.md#trace-to-decision). |
| Can improving one answer hurt its neighbors? | Run `python -I verification/neighbors.py`, then repeat with `--shift 25`. [Follow the queue](docs/evaluation-methodology.md#the-cost-of-one-better-answer). |
| How does expert routing affect service? | Run `python -I verification/routing.py review.html`. Open the file and [inspect a synthetic missed deadline](docs/silicon-intelligence.md#routing-and-service). |
| Could measurement change the verdict? | [Compare two disagreeing meters](docs/evaluation-methodology.md#when-meters-disagree), then run `python -I verification/recovery.py` to [include the energy after the last reply](verification/BOARD.md#when-does-stopping-at-the-final-reply-pick-the-wrong-winner). |

Run `python -I verification/decision.py explain --request peer` and compare the [two timelines](verification/README.md#eight-operator-questions). Then [challenge the result](verification/README.md#trace-to-decision) with a wrong digest. Check the [claim ledger](docs/research-progress.md#public-claim-ledger) before drawing conclusions about physical hardware.

For the full CPU review from a Git checkout with Python 3.10–3.12, install both distributions. The base benchmark needs no third-party dependencies. The review extra installs JSON Schema and Z3. The second path installs the Observatory package.

~~~sh
python -m pip install ".[review]" ./tools/gpu-dvfs-observatory
python -m pip check
python -m unittest discover -s tests
python -m unittest discover -s tools/gpu-dvfs-observatory
python -I tools/check_docs.py
python -I tools/draw_decision.py --check
~~~

![Client to independent replay, with hardware and recovery boundaries](docs/decision-system.svg)

The client supplies demand. Service and board observations meet at verification. The [CPU example](verification/decision.py) scripts the serving path. Live control is outside its scope.

**Implement your own check** · [Draft specification](verification/SPEC.md) · [Executable model and limits](verification/MODEL.md) · [Independent conformance kit](verification/README.md#implement-a-compatible-reader)

</details>

<details>
<summary><strong>GPU diagnostics · NVIDIA setup, RTX profiling and memory</strong></summary>

## Run on an NVIDIA GPU

The optional [Qwen burst harness](docs/gpu-quickstart.md) reports caller latency, throughput and optional board joules per **completed** answer. For strict qualification see the [scheduled RTX protocol](docs/rtx-public-01.md). No physical bundle ships here.

## RTX execution profiling

**Does a faster GPU trace mean more useful answers per joule?** A request can finish sooner while the board spends longer waiting for the next arrival. Our experimental RTX workflow checks both effects.

| Question | What the lab checks |
|---|---|
| Where did time go? | Separate queueing, prompt processing, cached token steps and tool waits. Inspect kernel launches and memory copies in a separate diagnostic pass. |
| Did observation change the result? | Compare matched runs with and without timing instrumentation. Keep the detailed profiler pass outside scored energy windows. |
| Did useful work improve? | Verify exact outputs and deadlines, count late and failed requests, and compare eligible board energy across complete traffic windows. |

[PyTorch Profiler](https://docs.pytorch.org/docs/stable/profiler.html) records execution events. The lab built the workflow that links those diagnostics to workload controls, qualification decisions and signed evidence replay. A gap in recorded GPU activity alone cannot identify its cause. Board readings cannot assign joules to individual kernels.

**Public starting point** · [Inspect a synthetic kernel trace](examples/kernel/synthetic.json) with the [trace analyzer](energybench/kernel_trace.py). The RTX collector, experimental traces and physical results remain private. The synthetic example demonstrates analysis only.

## Memory Intelligence

**Can saving energy make a service less efficient?** In this synthetic example an agent waits for a tool. Keeping its key/value (KV) cache avoids recomputation but ties up one of three slots. A peer misses its deadline.

~~~sh
python -m energybench.memory --sweep --export memory-run
~~~

After installation, choose a fresh output directory for each run and open `memory-run/index.html` offline. The explorer uses invented timings and energy costs. It needs no GPU or model.

![Synthetic example. Retain uses 22 J for three qualified tasks. Rebuild uses 26 J for four.](docs/memory-comparison.svg)

**Try one change.** Increase capacity from three slots to four. All four tasks now qualify under both policies. Retaining the cache costs 5.50 simulated J per qualified task and rebuilding costs 6.50. The [Playbook walkthrough](docs/playbook/agents.md#cache-lab) explains the assumptions and how to challenge them.

![Synthetic last peer completion. The delay from retention disappears at four slots for this workload.](docs/memory-capacity.svg)

</details>

<details>
<summary><strong>Board power · Meter disagreement and the reference simulation</strong></summary>

## Can we trust the power reading?

Two signals from one GPU can agree and still leave a scheduling decision unresolved. We ask three separate questions. **Is the run valid? How accurate is the meter? Can it resolve the difference between policies?**

[BOARD-REF-01](#board-ref-01-synthetic-board-power-demo) shows how those decisions can differ. The [instrument comparison](docs/board-power-validation.md#instrument-comparison) covers NVIDIA PCAT and Yokogawa WT5000. [Shared laboratory access](docs/board-power-validation.md#funding-options) is the proposed first step. The physical study remains unfunded.

## BOARD-REF-01 synthetic board-power demo

**Would sending requests in bursts save energy?** In this simulation the GPU counter favors bursts, but sampled power favors evenly spaced requests. Both pass the internal agreement check. An independent reference would help determine whether the difference is large enough to act on.

> **All readings and qualifications in this demo are synthetic.** This CPU example uses no GPU, model or physical instrument. The proposed RTX 3090 setup has not been calibrated.

![Synthetic median changes in joules per qualified answer. External reference −1.90%, counter −4.74%, sampled power +1.90%. The external interval crosses zero.](docs/board-reference.svg)

Each of 12 pairs compares bursts with evenly spaced arrivals. Each 18-second window assumes nine qualified answers and includes idle time. Negative values favor bursts.

| Simulated signal | Median change in joules per qualified answer |
|---|---:|
| External reference, summed across board inputs | −1.90% |
| GPU cumulative energy counter | −4.74% |
| Integrated GPU power samples | +1.90% |

**Verdict — `IMPROVEMENT_NOT_ESTABLISHED`.** To support a saving greater than 3%, the entire reference interval must fall below −3%. The interval runs from **−4.78% to +1.08%**, so even a small increase remains plausible.

### Run the board simulation

From the repository root with Python 3.10+ in a virtual environment, choose a fresh export filename.

~~~sh
python -m pip install .
python -I tools/board_reference.py --export synthetic-board.json
python -m unittest discover -s tests -p test_board_reference.py
~~~

The [demo](tools/board_reference.py) prints the first pair and the overall decision. Open `synthetic-board.json` to inspect all 24 windows, including rail voltages and currents, clock markers, counter readings and power samples.

### Proposed measurement architecture

~~~mermaid
flowchart LR
  S["PCIe slot rails"] --> M["External instrument"]
  A["Both auxiliary feeds"] --> M
  M --> E["Sum input power<br/>and integrate"]
  G["GPU telemetry"] --> C["Counter difference"]
  G --> P["Integrate power samples"]
  R["Runtime events<br/>and clock markers"] --> V["Align windows and verify<br/>joules per qualified answer"]
  E --> V
  C --> V
  P --> V
~~~

The external reference must cover every energized input exactly once. Missing a feed makes the board measurement incomplete. [See the proposed RTX 3090 apparatus](docs/board-power-validation.md#measurement-architecture) · [Review the uncertainty and decision rule](docs/board-power-validation.md#decision-rule)

</details>

<details>
<summary><strong>Architecture · Benchmark ecosystem and research tools</strong></summary>

## Where We Fit in the AI Benchmark Ecosystem

We combine task verification with service deadlines and gross energy. A zero qualified count or unresolved energy makes JQA unavailable. [GPU Observatory](docs/gpu-dvfs-observatory.md) provides read-only diagnostics and offline fixtures. EnergyPilot is a [research direction](docs/product-roadmap.md) for testing future decisions against verified alternatives.

In eval-driven development, the benchmark lifecycle covers versioned tasks, reproducible environments, agent trajectories and verifiers. [Harbor](https://docs.harborframework.com/) provides a framework for agent evaluations. [Terminal-Bench](https://www.tbench.ai/) tests agents on terminal tasks. [MLPerf Inference](https://github.com/mlcommons/inference) measures system performance under defined scenarios. These are reference points only. We claim no integration, compatibility, affiliation or endorsement.

Our [Playbook](#the-intelligence-efficiency-playbook) asks whether a performance-per-watt improvement survives a controlled comparison with fixed quality requirements and explicit measurement uncertainty.

[Findings](#what-weve-discovered) · [Architecture](docs/platform-architecture.md) · [Capabilities](docs/product-capabilities.md) · [Roadmap](docs/product-roadmap.md) · [Workload Atlas proposal](docs/research-roadmap.md#workload-atlas)

## Research mission

[From applications to silicon](docs/product-roadmap.md#decisions-the-roadmap-should-support) · [Energy-aware profiling](docs/kernel.md#energy-aware-profiling) · [Evidence limits](docs/research-progress.md#public-claim-ledger)

## Platform relationships

~~~mermaid
flowchart TD
  W["Frozen tasks and deadlines"] --> X["Inference execution<br/>CPU simulation"]
  X --> Q["EnergyEval<br/>Quality and service"]
  X --> F["Failure Intelligence<br/>Retain failed work"]
  Q --> J["Qualified work<br/>Gross window joules"]
  F --> J
  O["GPU Observatory<br/>Read-only telemetry"] -.-> J
  J --> V["Scientific Data Platform<br/>Evidence and separate replay"]
  K["Kernel and Memory Intelligence<br/>Experimental diagnostics"] -.-> V
  M["Memory lab<br/>Synthetic slot and deadline sweep"] --> S["Scenario comparison only"]
  S -.-> R
  V --> R["Research Intelligence<br/>Offline diagnosis"]
  R -.-> P["EnergyPilot<br/>Proposed actions for review"]
  T["Digital Twin<br/>Needs validation"] -.-> P
~~~

Solid arrows follow the CPU example, including failure accounting inside the service report. The [separate attempt audit](docs/gpu-failure-intelligence.md) and GPU tools run independently. Dotted links require validation or future integration. [Architecture](docs/platform-architecture.md) · [Capability map](docs/product-capabilities.md)

## Research tools and applications

| Decision | Try it | Limit |
|---|---|---|
| Can we accept a model revision? | [Task and service grading](docs/traffic.md) · [Evaluation principles](docs/evaluation-principles.md) | One arithmetic fixture cannot establish broader quality. [Human calibration](docs/product-roadmap.md#human-feedback--learning-promotion-gates) remains a research goal. |
| Did a serving change waste work? | [Failure audit](docs/gpu-failure-intelligence.md) · [Offline diagnosis](docs/autonomous-research.md) | Partial billing and missing readings must remain visible. |
| What might explain a slowdown? | [Kernel replay](docs/kernel.md) · [GPU Observatory](tools/gpu-dvfs-observatory/README.md) | Synthetic overlaps and read-only NVIDIA/AMD sensors cannot establish HBM or L2 traffic. |
| Can we reuse a trace? | [Evidence lifecycle](docs/scientific-data-platform.md) · [Dataset guides](docs/research-datasets.md) | Check provenance, rights and independence before reuse. |

</details>

<details>
<summary><strong>Reading guide · Playbook and publications by audience</strong></summary>

### Find your research question

| Reader | Inspect | Open question |
|---|---|---|
| App or agent developer | [Repair replay](examples/coding) | [What does a verified task cost with retries?](docs/playbook/agents.md) |
| Model researcher | [Exact oracle](tools/audit_useful_work.py) | [Will lower energy preserve held-out behavior and deadlines?](docs/playbook/models.md) |
| Inference provider | [Scheduled traffic](docs/traffic.md) | [When does load break service?](docs/research-progress.md#offered-load) |
| Runtime engineer | [Event replay](docs/kernel.md) | [Where does waiting occur?](docs/research-progress.md#reading-an-overlap-in-a-trace) |
| Chip architect | [Kernel timeline](docs/kernel.md#reading-a-cuda-timeline) | [What can memory counters distinguish?](docs/playbook/accelerators.md) |
| Operator | [Board inputs](docs/board-power-validation.md) | [What else is needed for facility sizing?](docs/product-roadmap.md#decisions-the-roadmap-should-support) |

## The Intelligence Efficiency Playbook

[Start with a design decision](docs/playbook/README.md) or read the [ten guiding principles](docs/playbook/manifesto.md).

- **AI labs** · [Model design](docs/playbook/models.md) — when do smaller weights or faster decoding change the answer?
- **Chip designers** · [Accelerator architecture](docs/playbook/accelerators.md) — which bottleneck should the next design address?
- **Operators** · [Inference systems](docs/playbook/systems.md) and [agentic AI](docs/playbook/agents.md) — when does batching or retaining state help users?
- **Reviewers** · [Measurement and verification](docs/playbook/measurement.md) — could uncertainty reverse the decision?

The [evidence index](docs/playbook/evidence.md) separates runnable demonstrations from restricted hardware findings and proposed tests.

## Research publications

For a first review, try [the five outcome categories](docs/autonomous-research.md), [overlapping events](docs/kernel.md) or [the limits of learning from human feedback](docs/autonomous-research.md#learning-readiness). The [inference energy series](docs/publications/README.md) covers board telemetry, useful-answer metrics, phase attribution, intermittent traffic, caching, verification, and datasets for accelerator design.

</details>

*More Intelligence per Watt — Measured, Verified, and Eventually Learned.*
