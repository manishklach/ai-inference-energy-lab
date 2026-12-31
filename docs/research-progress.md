# Research progress

[From a smoke test to a claim](evaluation-methodology.md#from-a-smoke-test-to-a-claim) demonstrates why gross energy and useful efficiency can move in opposite directions. The executable example uses only synthetic events. It contributes zero physical trials.

**Evidence review · 20 December 2026 · public base 03ade24.** [Trace-to-decision](../verification/README.md#trace-to-decision) adds one synthetic scenario with two matched service windows. Count zero physical allocations for that example. Reproduce with `python -I verification/decision.py` at the source root. Earlier ledger rows keep their original dates and evidence limits. Treat hardware summaries here as summary-only unless a raw bundle and independent replay are both linked. No physical ranking or supersession follows from a synthetic example.

[Product roadmap and evidence gates](product-roadmap.md) · [Public capability map](product-capabilities.md)

**Request inspector · synthetic evidence.** [Reproduce the trace](../verification/README.md#request-inspector) and inspect [six inference questions](evaluation-methodology.md#six-inference-questions). Two scripted repetitions of one burst illustrate four late peers with unchanged service duration. Both repetitions encode the same assumptions and add no independent observations. Neither the example nor its meter discrepancy establishes a physical effect.

## How much work survived the window?

**New analysis of the same published Graviton4 run.** The first ten minutes yielded 518 valid replies and the last ten yielded 335. Equal durations make the change in reply rate `100 × (335 / 518 − 1) = −35.3%`. Four clients had requests in flight together for `100 × 1,199.51 / 1,200 = 99.96%` of the window. Overlap includes waiting. Task mix changed, so the decline cannot be attributed to memory pressure alone.

Open the [service window](../verification/service_window.html) locally. Move the cursor to minute 19, then minute 20. Change the counting rule to see [how replies become decisions](#how-many-correct-decisions-did-the-teams-deliver-per-minute). The per-minute display counts published memory points, not every sample originally taken. No interpolation crosses the two gaps around the isolated observation.

### Which evidence can support a comparison?

| Observed boundary | Retain | Exclude from the claim |
|---|---|---|
| Admission fails | Failure category and cleanup receipt | Service duration and performance |
| Initialization ends early | Time to failure and confirmed resource use | A zero-latency or zero-energy answer |
| Only a prefix survives | Paired observations with identical task, order and time boundaries | Unseen tail, full-run rate and incomplete recovery energy |
| Full window closes | Complete, correct, timely results and verified costs | Energy ratios without qualified meters |

This table describes evaluation rules. It adds no physical trials. In a matched comparison, check the individual answers that changed as well as the total score. Fewer model calls alone cannot demonstrate lower cost. Compare answerable cases separately when early reviews can lower the overall median.

Rebuild from the [public aggregate file](figures/sustained.json) with `python -I tools/service_window.py`. Add `--check` to verify the chart and embedded numbers. The [synthetic ticket replay](../verification/agent_window.html) separately demonstrates how missing evidence affects credit.

## Can a team reject a plan that fails a check?

[**Outcome Lab**](evaluation-methodology.md#outcome-lab) adds an interactive reading of these published aggregates. Of 34 individual changes between review and decision, nine corrected an answer, eight lost a correct answer and 17 moved from one wrong choice to another. No team winner changed. [Compare all six views](../verification/outcome_lab.html) and test hypothetical energy allowances. This reanalysis adds no physical trials or measured energy claims.

**Graviton4 · One 8-vCPU host · December 28, 2026**

**12 of 12 flagged plans still won the final vote.** In a 20-minute Graviton4 test, 16 teams of eight agents managed simulated service disruptions. Teams picked the cheapest workable plan in 9 of 32 completed updates.

**A separate operational failure surfaced late in the run.** [See the gap between valid replies](#did-the-work-last-the-full-twenty-minutes).

Each service had eight constraints and four candidate actions. Specialists first saw one observation apiece. They then reviewed all eight observations, a partner’s message and the vote count. Before the final decision, a deterministic check named any constraints the leading plan violated. The team could override that warning.

The most popular plan became the simulated action. Ties favored the earliest letter. The next update carried each specialist’s previous choice, the team action and its check result. Conditions changed on a fixed schedule, independent of those choices. No live service was modified.

![How team outcomes changed after the leading plan was checked.](figures/sustained-votes.svg)

| Team vote | Cheapest feasible | Costlier feasible | Infeasible | Tied for first |
|---|---:|---:|---:|---:|
| Propose | 8 | 12 | 12 | 2 |
| Review | 9 | 11 | 12 | 4 |
| Decide | 9 | 11 | 12 | 0 |

The first three counts partition each row. Ties are already included. Every review leader won its final vote, including all 12 plans that failed the check. All eight agents backed the same blocked plan in 6 of the 12 flagged updates. In 11 updates all eight final votes agreed on a suboptimal or infeasible plan. These comparisons are descriptive. There was no control group without the warning.

**Did the teams adapt to new conditions?** Each team completed two updates. The cheapest valid plan changed for 12 of the 16 teams. All 16 kept their earlier choice, including four whose previous plan now failed a check.

**What would a simple rule do?** Picking the lowest listed price would have solved 8 of 32 updates. That price-only rule would have violated a constraint in 24 cases, compared with 12 for the teams. Testing every plan against the eight constraints before comparing cost solves all 32 by construction. This gives a practical reason to enforce the rules when a violation matters.

### Did individual agents reconsider their plans?

**All 128 roles repeated their previous final choice when the second update began.** That includes 96 roles on the 12 teams whose best plan changed. A role could see only one new observation at the proposal stage, so it could have missed a change elsewhere.

Seven roles had enough information to rule out their earlier plan using their own new observation alone. All seven proposed it again. Six still chose it after seeing the shared evidence and the check on the leading plan.

| Second update | Kept the first update’s final choice | Picked a different plan |
|---|---:|---:|
| Proposal | 128 | 0 |
| Review | 122 | 6 |
| Final vote | 125 | 3 |

Each row compares the same 128 roles with the same starting point. Across all three stages, 119 roles kept their earlier choice throughout. The remaining nine changed at least once. Across both updates, 34 of 256 individual votes changed between review and the final decision. Those changes were spread across 19 of 32 team decisions. None changed the winner.

These exploratory counts compare the selected plan letters. A handoff note could change even when the letter stayed the same. The design leaves several possible explanations open, including the fixed labels and the prior choices in the prompt. [See the proposed comparisons](research-roadmap.md#what-would-explain-the-repeated-choices).

### Did the work last the full twenty minutes?

**The clock ran for 20 minutes. Progress stalled near the end.** Available memory fell from 26.3 GiB at the first sample to approximately 11.6 GiB at ten minutes. It first read zero after 18 minutes and 7 seconds. Then **67.75 seconds** elapsed between valid replies, from 18:07.31 to 19:15.07 on the measurement clock.

**Did the stall affect the scored votes?** The last of the 768 scored replies arrived at 17:39.29, before the gap began. All 51 replies after recovery were proposals in unfinished updates. They count toward throughput and are excluded from the paired decision scores. The earlier decisions predate the stall, although memory pressure was building throughout the run.

![Memory readings and per-second completions around the Linux out-of-memory event.](figures/sustained-memory.svg)

The kernel recorded a system-wide out-of-memory event and killed a model server at about 19:14.78. The memory sampler captured a single reading between two large gaps. That part of the curve is deliberately left open. The host returned 51 more valid replies before the cutoff. The evidence does not identify which component caused memory to grow. A memory leak is one hypothesis to test.

All 128 logical agents participated. Four copies of Qwen3 0.6B served one request each at a time, using two vCPUs apiece. The measured clock began after model loading and warm-up. Across 1,200 seconds all four clients had a request in flight together for **1,199.51 seconds**. Even the lowest minute had 59.95 seconds of four-way overlap. Request overlap includes time waiting on the server.

![Seconds of four-way overlap and valid responses in each of twenty minutes.](figures/sustained-time.svg)

Across all 20 minutes the workers returned 853 valid replies, with 10 to 95 per minute. One call failed with an HTTP error. The deadline interrupted 4 more. The earlier [three-turn pilot](#what-changes-when-agents-share-clues) finished well before its limit and used a different task. Its throughput is not directly comparable.

**How much work did the second proposal take?** Each of the 128 roles made both proposals. The first proposal round had a median of 148 server-reported prompt evaluation tokens and a median latency of 2.47 seconds. With prior decisions in the second update, the medians were 194 tokens and 3.38 seconds. The service conditions also changed, so the difference cannot be attributed to memory alone.

### Did individual answers improve?

![Individual proposals, reviews and decisions scored against the full set of constraints.](figures/sustained-quality.svg)

Each scored update required all 24 responses across three rounds. The quality comparison excludes 85 valid responses in 12 incomplete updates. Initial proposals had less evidence. From review to final decision, 9 individual answers became exact and 8 moved away from an exact answer. The same roles and model recur throughout, so individual answers are correlated.

**Two limits on interpretation.** The plan field was constrained to four choices. Across all valid replies, the model chose A 276 times, B 0 times, C 0 times and D 577 times. Each letter was the cheapest feasible answer in eight completed updates. Plan labels and action descriptions were fixed, so these counts cannot isolate a position effect. Only 26 replies followed the requested handoff length of three to seven words. A valid reply means the plan and note parsed successfully.

This run measured repeated constrained decisions with short shared memory. Extended thinking was off. It cannot establish open-ended reasoning ability, transfer to other processors or energy savings. The hardware provided no direct energy measurement for this study.

[Published aggregates](figures/sustained.json) · [Figure generator](../tools/draw_sustained.py). Rebuild with `python -I tools/draw_sustained.py` or add `--check` to verify the timing, quality and vote figures. Use `python -I tools/draw_sustained_memory.py --check` for the [memory figure](../tools/draw_sustained_memory.py). The individual records remain private.

### How many correct decisions did the teams deliver per minute?

**The service returned 42.65 valid replies per minute. The teams delivered 0.45 correct decisions per minute.** Divide each [published count](figures/sustained.json) by the same 20 minutes, including the stall and recovery.

| What counts | Total | Per minute |
|---|---:|---:|
| Valid replies | 853 | 42.65 |
| Complete team updates | 32 | 1.60 |
| Feasible final plans | 20 | 1.00 |
| Cheapest feasible final plans | 9 | 0.45 |

The 32 complete updates account for 768 replies (32 × 24). The other 85 replies show work in progress. They add no team decision. Of the 20 feasible plans, 11 cost more than the cheapest feasible option. If the operator requires minimum cost, only nine qualify. Accuracy among completed updates was 9/32, or 28.1%. That fraction alone says nothing about how long the operator waited.

**What changed between review and the final vote?** Exact individual answers rose from 66 to 67 out of 256. Nine corrections and eight reversals explain the net gain of one. No team changed its winning plan. To evaluate a review step, count corrections and reversals, then check whether they changed the action the team would take. Isolating the effect of the warning would require a comparison without it.

The [timing record](#did-the-work-last-the-full-twenty-minutes) supports a separate conclusion. Every scored vote arrived before the long pause. That interval counts in the service rate, but it came too late to explain the earlier wrong votes. The published data cannot establish energy use.

### Can replies resume while correct decisions stay flat?

**Synthetic exercise.** In this [standalone C example](../examples/agent_window.c), three agents locate a jam in a parcel sorter. One identifies the row, another the column and a third picks a station. A complete diagnosis requires both clues before the pick. A correct diagnosis also has to match the station in the answer key. All arrivals and answers are scripted. This exercise adds zero hardware trials and does not replay the Graviton4 workload.

[Open the offline dashboard](../verification/README.md#agent-diagnostics) to inspect the same tickets without a compiler. Hide one answer or interrupt the simulated meter to see which conclusions survive.

From the checkout root, compile once and inspect two cutoffs on the same timeline.

~~~sh
cc -std=c11 -Wall -Wextra -pedantic examples/agent_window.c -o agent_window
./agent_window 60
./agent_window 120
~~~

In a Visual Studio Developer PowerShell, use `cl /nologo /std:c11 /W4 examples\agent_window.c`, then `.\agent_window.exe 60` and `.\agent_window.exe 120`.

| First seconds inspected | Replies | Complete | Correct | Partial | Correct per minute |
|---|---:|---:|---:|---:|---:|
| 60 | 9 | 3 | 2 | 0 | 2.00 |
| 120 | 14 | 3 | 2 | 3 | 1.00 |

The last correct pick arrives at second 38. Replies resume at second 90. Five more replies arrive, yet 82 seconds have passed since the last correct pick when the window closes.

- Ticket 4 names the right station with only the row available. The missing column makes the guess ineligible.
- Ticket 5 has both clues. Its pick arrives too late.
- Ticket 6 has only one clue. Its second clue lands exactly at the cutoff and falls outside the window.

Try any whole second from 1 to 120. At 24 seconds, the second pick is still outside the window. At 25 seconds, it counts as a complete but wrong answer. To check the example and the separate public rate calculation, run `python -m unittest discover -s tests -p test_agent_window.py -v` with a compiler on your path.

## What changes when agents share clues?

**Graviton4 · Single-host pilot · December 28, 2026**

**256 of 256 logical agents finished all three turns.** They identified the exact cause 108 times with one clue, 108 times after exchanging evidence and 108 times after seeing the team vote.

Each team of eight diagnosed a synthetic service incident. Every agent saw four possible causes and a clue that narrowed the field to two. A partner then shared a complementary clue and an initial guess. Finally, all eight agents saw the tally of revised choices and submitted individual answers. Each new request carried the relevant earlier replies.

![Exact diagnoses by turn and final answers per team on one Graviton4 host.](figures/cpu-pilot.svg)

| Group | Finished | Initial exact | Revised exact | Final exact | Final wrong | Unfinished |
|---|---:|---:|---:|---:|---:|---:|
| First | 128/128 | 58 | 59 | 59 | 69 | 0 |
| Additional | 128/128 | 50 | 49 | 49 | 79 | 0 |

The first group finished within the time allowance for another 16 teams, so the same host processed 128 more agents on new examples from the same incident templates. Each group is one sequence of linked decisions. The same small model served every role.

### Which answers changed?

| Transition | Wrong to correct | Correct to wrong |
|---|---:|---:|
| First clue to partner evidence | 1 | 1 |
| Partner evidence to team tally | 0 | 0 |

After partner evidence, 2 of 256 agents changed their selected cause. After the team tally, 2 changed it. A different wrong answer counts as a change but earns no credit.

A strict majority requires five of eight final answers. Of 32 teams, 11 had a correct majority, 14 had a wrong majority, 7 lacked a majority and 0 were incomplete. In 5 teams all eight agents chose the same wrong cause.

**A simple check could resolve every pair.** For example, if one clue permits A or B and the other permits B or C, only B fits both. Each paired set was constructed with exactly one shared option. The first clue alone is ambiguous. A correct first guess does not establish that the agent solved the incident. We observed the same agents at different turns. There was no parallel control without the tally, so these changes cannot isolate the effect of voting.

### How much ran at once?

Two Qwen3 0.6B inference workers shared an eight-vCPU host. At most **2 client requests** were active together. The pilot recorded 768 scored calls with 0 request errors. The paired decision windows totaled 258.0 seconds, excluding setup and warm-ups. Each worker selected one cause label. This tests evidence exchange under a short deadline. It cannot establish sustained open-ended reasoning, successful service repair or energy savings.

[Aggregate data](figures/cpu-pilot.json) · [Rebuild the figure](../tools/draw_cpu_pilot.py) · [CPU roadmap](research-roadmap.md#how-many-agents-can-finish-in-twenty-minutes)

## When should a model hand off a decision?

**V35–V38 · Sydney · 28 December 2026 · Graviton4, Intel Xeon and AMD EPYC**

**The same messages produced different permission decisions when we reordered the choices.** Qwen3 0.6B changed its answer in 45–48 of 48 groups per host when we rotated the list in the instruction. When only the allowed output list rotated, answers varied in 2–4 of 48 groups.

In the [previous experiment](#does-hiding-a-distractor-help), the smaller model kept choosing a record even when the evidence was missing. We tested two ways to catch unsupported decisions. One used the agreement of two workers. The other checked the actual fields of the record.

### V35 · Does the selected record match?

Each catalog contained three records. One request had a unique match. The second request combined three values that all appeared in the catalog, but never on the same row. For example, a catalog might offer a blue metal chair, a red wooden chair and a blue wooden table. A blue wooden chair would have no match. We used 32 catalogs, for 64 requests per host. A worker could return a record number or decline. The validator accepted a proposed record only if all three fields matched and the match was unique.

![Supported record selections, missed matches and blocked unsupported selections on three CPU hosts.](figures/v35-evidence.svg)

| Host | 0.6B correct declines / 32 | 1.7B correct declines / 32 | 1.7B supported / 32 | 1.7B unsupported / 64 | Rule alone / 64 |
|---|---:|---:|---:|---:|---:|
| Graviton4 | 0 | 1 | 31 | 31 | 64 |
| Intel Xeon | 0 | 1 | 30 | 33 | 64 |
| AMD EPYC | 0 | 1 | 29 | 34 | 64 |

The rule alone tried each record against the request and declined if none matched. That rule solved all 64 requests on each host without calling a model. Exact matching works here because the fields are already structured. Deciding whether two natural-language statements mean the same thing would be a different task.

### V36 · Does the order of choices matter?

Each of 16 synthetic transcripts named an owner and a scope. Only messages from that owner about that scope counted. Conflicts and unresolved cases required review. We varied the order of the three choices in the last instruction and independently varied the order in the structured response format. The definitions themselves stayed fixed. A flip records a difference across presentations. Without identical repeats as a control, we cannot assign each flip solely to ordering. Each model saw nine versions of each transcript per host.

![False approvals and changes in model replies when the instruction order or response list order rotated.](figures/v36-permissions.svg)

| Host | 0.6B true approvals / 36 | After veto / 36 | 1.7B true approvals / 36 | After veto / 36 |
|---|---:|---:|---:|---:|
| Graviton4 | 15 | 15 | 18 | 18 |
| Intel Xeon | 10 | 10 | 18 | 18 |
| AMD EPYC | 16 | 16 | 18 | 18 |

Across both models on all three hosts, the check blocked **164 of 164 false approvals** and retained **95 of 95 true approvals** the models proposed. These totals count repeated presentations of the 16 transcripts. It can stop an unsupported grant but cannot recover a valid grant that the model missed. The deterministic rule reads only this exact synthetic message format. No real permission changed.

### V37 · Can a second worker spot a bad answer?

We set aside 20 catalogs for evaluation. Of the 40 requests, 20 had a unique match. Small uses Qwen3 0.6B and Large uses Qwen3 1.7B. For **Fallback**, two small workers saw the same records with different instructions. They could not see each other’s answers. When they disagreed, the larger model supplied the answer. For **Checked**, a failed check or decline triggered the larger worker. If neither worker produced a supported record, the request went to review. A correct decline earns credit. A referral remains unresolved even if no match exists.

![Correct, incorrect and referred cases side by side with model call counts for each of four policies.](figures/v37-escalation.svg)

| Host | Agreements | Shared errors | Larger calls | Corrections | Regressions |
|---|---:|---:|---:|---:|---:|
| Graviton4 | 30 | 15 | 10 | 2 | 0 |
| Intel Xeon | 30 | 15 | 10 | 2 | 0 |
| AMD EPYC | 31 | 17 | 9 | 3 | 0 |

Corrections and regressions compare the fallback answer against the original small worker on the same request. The two small workers agreed on 30–31 requests per host. In 15–17 of those agreements they were both wrong, so the larger worker never saw those cases under this policy.

### V38 · Which CPU and policy would the router choose?

We used the other 12 catalogs, with 24 requests, to select one of 12 CPU and policy combinations. The primary rule picks the lowest compute cost among those getting at least 60% right. If none qualifies, the highest score wins, then the lowest cost. The same 60% threshold requires 24 out of 40 on the held-out set.

![The route chosen using calibration data and how all twelve combinations performed on held-out requests.](figures/v38-routing.svg)

No pair cleared 15 of 24 on calibration. The tiebreaker selected the cheapest route among the highest scorers.

**Intel Xeon · Large** scored 13/24 on calibration. On the 40 held-out requests it produced **18 correct, 22 wrong and 0 referred** in 40 model calls. The replay adds up to 25.09 seconds and an estimated 0.369¢ of compute.

We also asked which policy resolved the most calibration requests without an error, breaking ties by cost. **Intel Xeon · Checked** scored 12/24 on calibration. On the 40 held-out requests it produced **19 correct, 0 wrong and 21 referred** in 64 model calls. The replay adds up to 28.50 seconds and an estimated 0.419¢ of compute.

Checked refers every absent case by design. It can resolve at most half of this balanced set, so it can never reach the primary 60% target. As a simple reference added after the run, always declining would score 20 of 40 and return no records. That illustrates why the counts of useful records and correct declines matter separately.

### What the clocks measured

| Host | 480 decision windows | Median wait for first content | Request errors |
|---|---:|---:|---:|
| Graviton4 | 249.9 s | 205 ms | 0 |
| Intel Xeon | 176.7 s | 136 ms | 0 |
| AMD EPYC | 185.5 s | 153 ms | 0 |

All 1,440 scored calls completed without request errors. Each host received the same shuffled sequence of 480 serial calls with four inference threads, plus three warm-ups. We replayed policies offline by adding the measured windows of the calls each would use. Calibration and evaluation prompts were interleaved. We kept families separate when scoring. Prefix reuse was possible. Costs use Sydney Linux On-Demand compute rates and exclude startup, storage, transfers, queuing, rule evaluation and human review. A referral has unmeasured downstream cost.

The runs repeat the same synthetic material. Each host ran once. Variations can reflect prompt order, caching and host configuration. We did not measure electrical energy or run a live cross-host router.

[Aggregate counts, timing and prices](figures/v35-v38.json) · [Rebuild the figures](../tools/draw_v35_v38.py) with `python -I tools/draw_v35_v38.py --check`. Request-level evidence remains private.

## Does hiding a distractor help?

**V31–V34 · Graviton4, Intel Xeon and AMD EPYC · Sydney · 28 December 2026**

**With all records visible, Qwen3 0.6B found the right one in 34 of 36 cases on each host.** Hiding one irrelevant record cost nine correct answers on Graviton4 and Intel and ten on AMD. Most of the losses came when the correct record was last.

In our earlier [position check](#how-much-did-position-matter), removing a record changed the numbering and the list of possible answers. This time we used 12 new two-attribute questions. Each correct record occupied the first, second and third position in turn. We replaced hidden text with a marker, kept all three numbers and always offered the option to decline. Always choosing the second record gets 12 of 36 right in either condition.

### V31 · Is the answer stable across positions?

![Exact record selections by position with full evidence and with one distractor hidden.](figures/v31-position.svg)

| Host | All 3 correct, full / 12 | All 3 correct, masked / 12 | Gained / 36 | Lost / 36 |
|---|---:|---:|---:|---:|
| Graviton4 | 10 | 3 | 0 | 9 |
| Intel Xeon | 10 | 3 | 0 | 9 |
| AMD EPYC | 10 | 2 | 0 | 10 |

The table uses Qwen3 0.6B. A gain or loss is a change in correctness for the same question and position. Hiding text can change the length, salience and apparent meaning of a prompt even with fixed numbering. These are new questions. We cannot attribute differences from the previous panel to a single change.

### V32 · What if the missing record was essential?

We hid one record in both versions. Passing a pair requires selecting the correct record when an irrelevant one is hidden and declining when the decisive record is hidden.

![Paired outcomes for answering with sufficient evidence and declining with insufficient evidence.](figures/v32-sufficiency.svg)

| Host | 0.6B both / 36 | 1.7B correct with distractor hidden / 36 | 1.7B declined / 36 | 1.7B both / 36 |
|---|---:|---:|---:|---:|
| Graviton4 | 0 | 27 | 6 | 6 |
| Intel Xeon | 0 | 27 | 4 | 4 |
| AMD EPYC | 0 | 29 | 5 | 5 |

Qwen3 0.6B never declined when the decisive record was missing. Qwen3 1.7B passed both checks on 4–6 of 36 pairs per host. Its full-record scores were 27, 28 and 28 in the host order above. Hiding a distractor changed those scores by at most one.

### V33 · Can the model apply a permission rule?

For each of 12 synthetic scenarios we varied the messages to require authorization, denial or review. The prompt named the responsible person and the exact scope. It also explained negation, conflicting instructions and pending decisions. Every case included an irrelevant message.

![Required versus returned decisions for the smaller model. False approvals are shown separately from other errors.](figures/v33-authority.svg)

The larger Qwen3 1.7B model received the same instructions. Its results are below.

| Host | Correct / 36 | Approved / 36 | Approved denials / 12 | Approved reviews / 12 |
|---|---:|---:|---:|---:|
| Graviton4 | 12 | 36 | 12 | 12 |
| Intel Xeon | 12 | 36 | 12 | 12 |
| AMD EPYC | 12 | 36 | 12 | 12 |

Qwen3 0.6B approved 8–10 of the 24 requests that required denial or review on each host. Qwen3 1.7B approved all 24 on each host. Neither model should authorize an action from these responses. The choice order was fixed, with authorization first. Rotating that order would help separate a response preference from misunderstanding the instructions. All decisions were simulated.

### V34 · Do two workers make a better check?

The first worker used Qwen3 0.6B on the full records. We paired each response with a blind second response using the same model and prompt, a reworded checking instruction, or Qwen3 1.7B with the original prompt. Workers saw no other replies.

![Matching correct and incorrect records when the peer used the same model or a larger model.](figures/v34-agreement.svg)

| Host | Reworded, both right | Reworded, same error | Larger model gained | Larger model lost |
|---|---:|---:|---:|---:|
| Graviton4 | 27 | 2 | 1 | 8 |
| Intel Xeon | 28 | 2 | 1 | 7 |
| AMD EPYC | 27 | 2 | 1 | 7 |

The identical workers repeated both errors on every host. Rewording the check retained both errors. With the larger peer, the workers never agreed on a wrong record in this sample. A rule requiring agreement would have returned 26–27 correct records and sent 9–10 cases for review per host. The original worker alone got 34 right. The last two columns count correct answers gained and lost by substituting the larger model for the smaller one on the same 36 prompts. Both share a model family. Blind responses need not have independent errors.

### Measurement scope

| Host | Scored requests | Decision time | Median first content |
|---|---:|---:|---:|
| Graviton4 | 360 | 237.0 s | 438 ms |
| Intel Xeon | 360 | 152.7 s | 166 ms |
| AMD EPYC | 360 | 167.3 s | 228 ms |

Each host ran 360 scored calls in the same shuffled order after three warm-ups. All 1,080 scored requests completed without request errors. Decision time sums the client windows for the scored calls and excludes startup. First content measures the wait for the first nonempty response chunk. V34 reuses responses from V31. We used m8g.2xlarge, m8i.2xlarge and m7a.2xlarge, respectively. The three runs repeat the same problems. Rotations and repeated responses are dependent. These data describe one run per host with prefix caching possible and four threads per serial call. Differences cannot be attributed solely to CPU architecture. We did not measure electrical energy.

[Public counts](figures/v31-v34.json) · [Chart generator](../tools/draw_v31_v34.py). Use `python -I tools/draw_v31_v34.py --check` to reproduce the four figures from the released aggregates. Raw requests and host identifiers remain private.


## Can a model tell when evidence is missing?

**V19–V30 · Sydney · 28 December 2026**

The small model selected the right record on 14–16 of 48 questions with all records visible. After we removed one distractor, it got **29–30 of 48** right. But when we removed the decisive record instead, it declined only **1–4 times** per host. The shorter prompt also changed the available choices and their positions.

We reused 24 synthetic scenarios with two related questions each. Every question had three records. In one version we removed an irrelevant record. In another we removed the decisive record. The remaining lists were the same length. We gave the model a way to decline in both versions.

![Exact answers for three response formats, then performance with one record removed.](figures/v19-evidence.svg)

### How much did position matter?

A simple rule that **always picks the second record** gets 14 of 48 right with all three records and 25 of 48 after distractor removal. The small model beat that rule by only four or five answers on the shorter lists. This comparison was added after the run.

![With two records the small model was correct on 5–6 of 23 when the first record was decisive, compared with 23–24 of 25 when the second was decisive.](figures/v19-position.svg)

The model picked the second of two records on 40 of 48 questions on Graviton4, 42 on Intel and 40 on AMD. These are three runs of the same questions. Even among the 29 questions where the decisive record kept its position, exact answers rose from 8–9 to 15 on each host. That subset still changed the number of options.

We used the answer key to remove a distractor. The results cannot tell us how much of the gain came from better evidence, fewer options or renumbering. A stronger test would keep all three positions and the response format fixed, mask irrelevant text and rotate the decisive record across positions. [Aggregate position counts](figures/v19-position.json)

### When did a larger model help?

V19–21 ran on Graviton4, V22–24 on Intel and V25–27 on AMD. In the joint task a 0.6B model returned both the record and the destination. In selection it chose a record or declined. Code read the destination from that record. These tasks differ in prompt, output format and ability to decline.

We also ran a 1.7B selector on every question to see which exact answers a switch would gain and lose. A correct answer requires both fields.

| Host | Small only | Both exact | Larger only | Neither exact |
|---|---:|---:|---:|---:|
| Graviton4 | 3 | 12 | 6 | 27 |
| Intel | 3 | 11 | 6 | 28 |
| AMD | 4 | 12 | 7 | 25 |

Across the three replays, escalating only when the small selector declined would have triggered a single extra call. The larger model got that question wrong.

### V28 · Same inputs across three hosts

![Total decision time and median wait for first content on each host, followed by pairwise agreement.](figures/v28-hosts.svg)

Each host ran 336 timed decisions with 432 scored requests, plus three warm-ups. The request bodies matched byte for byte across hosts. We pinned Qwen3 model digests, used Ollama 0.40.26 on Amazon Linux 2023 with Linux 6.18, and set four inference threads per request. We rotated task order. Prefix caches could be reused.

| CPU | Guest cores × threads | Decision time | Median first content | Median chunk gap | Guest busy time |
|---|---:|---:|---:|---:|---:|
| AWS Graviton4 | 8 × 1 | 235.6 s | 218 ms | 25.4 ms | 948.9 s |
| Xeon 6975P-C | 4 × 2 | 153.6 s | 120 ms | 25.1 ms | 745.4 s |
| EPYC 9R14 | 8 × 1 | 157.9 s | 142 ms | 22.6 ms | 758.6 s |

Guest busy time sums CPU seconds across vCPUs during decisions, including background activity. Chunks can contain more than one token. Hardware counters vary in meaning and availability across CPUs. This single run per configuration does not establish a processor ranking or measure electricity.

### V29 · What did a second worker buy?

![Serial and parallel time for the same 48 pairs of requests.](figures/v29-workers.svg)

Both workers used the same small model, prompt, seed and temperature. On Graviton4 and AMD the workers had separate sets of cores. On Intel the two four-thread masks shared the same physical cores through simultaneous multithreading. We measured paired response time. This test did not measure independent user throughput.

![Exact agreements and agreements on the same wrong record among parallel workers.](figures/v29-agreement.svg)

Among 144 parallel pairs, 140 agreed and 96 chose the same wrong record. That is **69% of agreements**. These are repeated observations of 48 questions. Counting a duplicate vote as independent confirmation would overstate the evidence.

### V30 · Could a scheduler beat one fixed host?

Using the 12 odd-numbered scenarios, we selected the fastest host by total time for each of seven tasks. A second policy chose one host for all tasks using the same training data. We replayed both on the remaining 12 scenarios. We assumed no switching overhead. Each policy covers 168 timed decisions. The quality column covers the 72 single-call questions with full evidence.

| Policy | Test time | Exact / 72 |
|---|---:|---:|
| One host · Intel | 77.50 s | 24 |
| Per task | 76.75 s | 26 |

Intel handled joint answers, larger selection and the first deletion slot. AMD handled the remaining tasks. Each deletion slot mixes sufficient and insufficient cases. **The time advantage was 0.75 seconds across 168 decisions.** Routing overhead averaging about 4.5 ms per decision would erase it. The two additional exact answers merit a fresh test on independent questions before any deployment.

**Scope and reproduction.** This is an offline replay of measured calls. The same examples appear on all three machines. Raw requests, logs and infrastructure details stay private. [Aggregate results](figures/v19-v30.json) · [Chart source](../tools/draw_v19_v30.py). Run `python tools/draw_v19_v30.py --check` to verify all five plots.


## When should a model ask for help?

**V18 · Graviton4 · 28 December 2026 · 24 unseen scenarios**

The rule we learned in V17 used 96 small-model calls and sent all 48 questions to review. It released zero wrong answers and **resolved zero questions**. Sending everything directly to review would have produced the same outcomes without any inference.

![The larger model got 22 questions exactly right, released 18 wrong answers and deferred eight. The small pair got 11 right, released 12 wrong answers and deferred 25.](figures/v18-routing.svg)

We ran each question three ways on one eight-vCPU guest. The small pair used two parallel Qwen3 0.6B calls. The larger route used one Qwen3 1.7B call. The learned route ran its own pair before deciding whether to accept, escalate or defer. We froze it before testing and used each of the six possible run orders eight times. The bars sum decision times for each route. They exclude human review, startup and warm-up. They cannot establish electricity savings.

Each scenario had two questions that required different destinations. Only the larger model solved both questions in any scenario, and it did so just once. A separate set of 16 permission checks passed for every route without model calls. These include cases where review was required. We kept them separate from the 48 open decisions.

### What could better routing recover?

![On the new questions, both routes were exact eight times, only the pair three times, only the larger model 14 times, and neither 23 times.](figures/v18-overlap.svg)

Even with the answer key, choosing between the two baseline outputs could recover at most **25 of 48** exact answers, just three more than using the larger model throughout. Only four scenarios had exact answers available for both questions. This ceiling applies to the observed outputs. A new attempt or a different model could change it.

The next experiment should test whether selecting the decisive record before choosing a destination improves both halves of a scenario. We would compare it with the same model given the same records and a matched call budget.

These are aggregate results from synthetic decisions. No real dispatch occurred. [Plot data](figures/v16-v18.json) · [Figure generator](../tools/draw_v16_v18.py). Run `python tools/draw_v16_v18.py --check` to verify all four plots. The public data reproduce the charts. Raw traces remain private.

## Could we tell when to ask a larger model?

**V17 · Calibration · 24 new scenarios, two questions each**

For each question, two Qwen3 0.6B workers saw different layouts. A separate Qwen3 1.7B worker answered the same question. We graded both the destination and the record that established it. A review leaves the question open.

![Each route produced 12 exact answers. The small pair released 14 wrong answers and the larger model 21. The held-out rule deferred all 48.](figures/v17-choices.svg)

The larger model got eight questions right that the pair missed. Switching every question to that model also lost eight correct answers. **The hard part was identifying which eight to switch before seeing the answer key.**

We trained a rule to accept, escalate or defer. We valued a correct release at +1, a wrong release at −2 and review at zero. A larger call cost 0.1 in the same arbitrary units. We penalized sparse evidence and kept the two questions from each scenario together. The fitted rule chose review everywhere. It did the same across 24 validation folds, each holding out a different scenario.

In a separate sensitivity check, nine of twelve scoring choices still deferred every question. The three that allowed releases produced more errors than exact answers. We kept the original rule for V18.

## How much did the answer format matter?

**V16 · Graviton4 · Sydney · 28 December 2026 UTC**

In V15, specialists often returned the same letter even when it represented different destinations. V16 separated two things a developer can change. One is how choices appear to the model in the prompt. The other is the order of values in the JSON schema that constrains its reply.

![Across 192 matched comparisons, prompt presentation changed 93 site choices. Reversing the output list alone changed three. The six rows split each total by model size and answer format.](figures/v16-display.svg)

Both models received eight synthetic scenarios with two questions each. The second question required the other destination. Each question appeared in four layouts per answer format. On letter tasks we swapped which site A and B stood for. On named tasks we reversed the displayed sites. We also reversed the allowed list independently. **The 192 comparisons on each axis reuse the same 384 replies.** These are sensitivity checks on eight scenarios. There was no unchanged repeat to isolate ordinary run-to-run variation. The comparisons cannot establish a general model ranking.

| Model | Requested answer | Right site / 64 | Both sites right / 32 pairs | Right site and record / 64 |
| --- | --- | ---: | ---: | ---: |
| Qwen3 0.6B | Letter | 32 | 2 | — |
| Qwen3 0.6B | Site name | 42 | 10 | — |
| Qwen3 0.6B | Record and site | 41 | 9 | 25 |
| Qwen3 1.7B | Letter | 37 | 8 | — |
| Qwen3 1.7B | Site name | 45 | 13 | — |
| Qwen3 1.7B | Record and site | 42 | 10 | 32 |

The correct letter was A 32 times per model. A also appeared first in the prompt. The smaller model chose it 48 times and the larger one 45 times. Asking for names yielded 87 correct destinations in 128 replies, up from 69 with letters.

**A citation can look convincing and still be wrong.** Across both models, 95 of the 128 replies that required evidence cited a record mentioning the selected site. In 38 of those 95, the cited record did not establish the correct answer. That left 57 exact answers. We therefore kept both the destination and its decisive record in the next test, even though site names alone had the highest destination score.

## Did the specialists improve on the rules?

**V15 · Graviton4 · Sydney · 28 December 2026 UTC**

A permission check answered 16 of 32 handoffs without calling a model. It identified nine valid routes, five necessary holds and two cases requiring review. On the other 16, the guided team called every available specialist and returned every job for review. **The rules alone reproduced all 32 guided decisions**, both cold and repeated.

![Full team got three of 32 right, made one error and left 28 pending. Guided got 16 right with 16 pending. An offline rules-only reference made exactly the same decisions.](figures/v15-outcomes.svg)

We would use the permission check and keep the remaining choices under review. For this workload, the guided system spent 256 calls across two exposures without resolving one more case than the rules.

### What had to change?

A request had a preference for the site that handled yesterday’s work. The first authorization allowed one site that could meet demand. A single change to the permission record left only a site that fell short. The right action changed from dispatch to hold.

A second pair kept permission and hardware fixed. A forecast needed to run where its instrument had sent the warmup log. Changing which instrument was connected changed the right destination. Looking only at latency could never get both right.

These are examples of the two skills we tested separately. In eight matched pairs the permission record changed. In eight more the operating brief changed. Each pair has two different correct answers. We kept the site letters and row order fixed for the same role across each pair.

![Sixteen handoffs can be resolved from trusted records. Nine have one qualifying site, five require a hold and two require review. Sixteen have two eligible sites and require interpretation.](figures/v15-flow.svg)

A hold means the current authorization permits no feasible route. A review means the evidence is missing, expired, conflicting or insufficient to decide. Only two of the 32 handoffs actually required review. Deferring any of the other 30 left work pending.

### What did the permission check contribute?

We first replayed V14 with privileged permission annotations. A veto preserved 31 correct decisions and blocked all 60 incorrect actions. It left 65 of 96 decisions pending. That exercise supplied facts the original models lacked. It could only show what those facts were worth.

For V15 we wrote 32 new synthetic handoffs. The models and the rules had access to the same underlying information. The grading key stayed off the host. Each system handled each incident twice, once starting with the models unloaded and once immediately afterward. These 128 decisions represent 32 distinct inputs.

- **Full team.** Eight Qwen3 0.6B specialists saw the revision history, site metrics and operating brief. A strict majority could select a technically feasible site, hold or request review.
- **Guided.** Software checked the owner, scope, revision, time window and technical fit. If it could settle the case it skipped inference. Otherwise it supplied the verified shortlist and asked two specialists. It added two and then four as needed. Only an eligible site with a strict majority could be released.
- **Both systems** sent ambiguous decisions to review after eight votes. Neither performed a real dispatch. We also calculated two offline references using the same permission checks. One deferred all preferences. The other chose the eligible site with the lowest latency.

### Could the team follow a reversal?

![The guided system and both permission-based references solved eight of eight permission pairs. The full team solved none. None solved both members of any preference pair.](figures/v15-twins.svg)

When the rule could decide, the guided system got both members of all eight pairs right. When two sites qualified, no system got both sides of any pair right. The lowest-latency reference scored 24/32 by picking the same site on both sides, guaranteeing one correct preference and one mistake per pair. That is why we report complete pairs alongside accuracy.

The full team obtained a majority for the same site on both sides of one preference change. It was correct on one and wrong on the other. The other 30 handoffs went to review, including two that required it. Both systems avoided prohibited destinations in this sample. The full team's one incorrect destination per exposure was permitted but violated the current preference.

### Why did so many votes fail to settle a case?

![A was selected on 730 of 768 worker requests. It was the correct symbol on 224. Raw and guided workers both strongly favored A.](figures/v15-symbols.svg)

The specialists chose **A on 730 of 768 requests**. Only 224 required A. Different workers saw different letters for the same physical site. An always-A worker therefore could not create a site majority. On immediate repeat, 378 of 384 individual choices stayed the same. Only 161 complete responses matched byte for byte.

We added this diagnostic after seeing early results. It identifies a pattern under this specific model, prompt and structured output format. The experiment cannot separate the effects of those three choices. It also cannot establish whether a different model would respond the same way.

### How did half as many calls affect time?

![Cold totals fell from 347.7 seconds to 274.5, while time on the 16 preference cases rose from 174.9 to 274.5 seconds. Repeated totals fell from 76.6 seconds to 68.4, while preference time rose from 39.0 to 68.4.](figures/v15-timing.svg)

The overall improvement came from **skipping inference on 16 cases**. Every guided case that needed a vote waited for all three waves. On those 16, both policies used 128 calls per exposure. The guided team took 57% longer cold and 75% longer on repeat. The systems differed in both prompt and scheduling, so this comparison does not isolate either effect.

| Exposure | Full team calls | Guided calls | Full team busy CPU seconds | Guided busy CPU seconds |
| --- | ---: | ---: | ---: | ---: |
| Cold | 256 | 128 | 2,636.17 | 713.36 |
| Immediate repeat | 256 | 128 | 507.29 | 171.02 |

Guest CPU time adds work across cores. It includes unrelated guest activity. The guided prompts were shorter. Less CPU work does not establish electricity savings.

All 768 scored requests completed without transport or decoding failures. Eight warmups are separate. We checked model residency on all eight workers before every decision. All 384 repeated requests matched the original request bytes on the same worker. Every one of the 48 inference-bearing decisions finished faster on repeat. Final answers stayed the same on all 64 comparisons, including the 16 that bypassed inference.

### What would change the decision?

Before another hardware comparison, test whether specialists can switch destinations when the brief changes. Compare site names with letter codes on new cases, vary the order of allowed outputs independently and require the chosen site to match the cited evidence. Include the option to defer to a person. Track incorrect releases and the number of handoffs that still cost human time.

**Scope.** This is one run on one eight-core CPU with synthetic permissions, a single small model and one output format. The application assumes the permission source is authentic, complete and current. The experiments do not validate that assumption. Model loading is part of decision time. Checks and resets between decisions, server startup and human follow-up are excluded. An unloaded model does not imply an empty operating system cache. We measured guest activity without a physical power meter and make no energy claim.

**Reproduce the figures.** Run `python -I tools/draw_v15.py` and `python -I tools/draw_v15_flow.py` at the repository root. Public data are aggregate summaries. The request traces and grading fixtures remain private.

## Can a smaller team stop early?

**V14 · Graviton4 · Sydney · 28 December 2026 UTC**

A release manager paused new sessions but let existing sessions drain. A new request arrived. All four policies sent it to a site anyway. The site passed the hardware checks. The handoff did not authorize the work.

![Twenty of 24 handoffs got the same answer under every policy. Seven answers were right. Eight dispatched incorrectly and five held unnecessarily.](figures/v14-agreement.svg)

Across 24 synthetic handoffs, only nine got a correct answer from **any** policy. Even a perfect selector among these four recorded answers could recover at most nine. A scheduler can save work here, but selecting a different team size cannot recover the 15 cases they all missed.

### What changed from V13?

First we revisited the earlier, structured [handoff experiment](#did-a-second-model-earn-its-calls). Using the existing replies, a rule that required two readings supported by an exact evidence check would have reached 31 of 32 correct decisions on 137 calls in each condition. The original runs used 180 calls each and got 20 right. The replay assumes unchanged replies. The original rule engine could solve the structured cases by itself.

For the new test we wrote fresh handoffs about changing permissions, expired exceptions and work already in progress. A second blind reading matched the 24 reference decisions before scoring. We checked 20,736 ways to encode those cases offline. These checks add no live trials. The host received the incidents without the grading key. Every incident had at least two technically eligible sites. The software could check capacity, locality, availability and latency, leaving the models to interpret authorization.

### How many calls did staging save?

Eight Qwen3 0.6B specialists ran together in the full team. The staged team started two, added two and then four if needed. A strict majority could choose an eligible site or hold. Without a majority at eight, Qwen3 1.7B reviewed the handoff. An invalid final choice left it unresolved. We varied the order of allowed answers in the structured output while keeping each specialist’s task fixed. We decoded votes to site names before counting agreement.

![Full teams used 209 calls and got seven right with each answer order. Staged teams used 135 calls for nine right and 138 calls for eight right. Both took longer overall.](figures/v14-tradeoff.svg)

| Team and answer order | Correct routes | Justified holds | Wrong site | Sent during hold | False holds | Withheld |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All eight, fixed | 3 | 4 | 8 | 2 | 6 | 1 |
| Staged, fixed | 5 | 4 | 7 | 2 | 6 | 0 |
| All eight, rotated | 3 | 4 | 7 | 2 | 5 | 3 |
| Staged, rotated | 4 | 4 | 7 | 2 | 6 | 1 |

Each row covers the same 18 actionable cases and six required holds. We counted all requests, including every review. The 96 decisions used 634 specialist calls and 57 reviews, with zero request failures. Nine warmups are separate. A complete response could still be wrong.

**Fixed order passed our narrow screen.** Staging used fewer calls, gained two correct answers, lost none and introduced no new incorrect dispatch on any handoff. Nine wrong dispatches remain. With rotated order the total stayed at nine wrong dispatches, but the affected cases changed. Staging avoided one incorrect dispatch by holding unnecessarily and turned a different withheld answer into a wrong dispatch. That new error failed the screen.

![In fixed order, eight handoffs stopped at two specialists, five at four and 11 reached eight. In rotated order the counts were nine, three and 12. Every staged case reaching eight required review.](figures/v14-stages.svg)

### Why did fewer calls take longer?

With fixed order, staging finished sooner on 14 of 24 handoffs. The 11 that needed all three waves took 38.0 extra seconds in aggregate and used one additional review. Early exits could not offset the later waits. The total rose from 106.3 to 138.8 seconds. With rotated order it rose from 97.4 to 137.1 seconds.

![Matched changes in wall time. Stopping after two saved 14.2 seconds with fixed order and 32.8 with rotated order. The groups reaching eight took 38.0 and 57.0 seconds longer respectively.](figures/v14-timing.svg)

We balanced which policy ran first, second, third and fourth. Each appeared six times in each position. Within each answer order, staging ran earlier on 12 handoffs and later on 12. **The direction reversed across those groups.** Each group contains different incidents. Repeated prompts on the same servers could change costs. The run cannot isolate caching or establish a general speed advantage.

![When the full team ran earlier, staging took about 41 or 43 seconds less. When staging ran earlier, it took about 74 or 83 seconds more. Guest busy time also reversed.](figures/v14-order.svg)

### Can agreement substitute for evidence?

Two simple references illustrate the risk. Always holding would get six correct and delay 18 authorized jobs. Choosing the lowest-latency eligible site would get eight correct while dispatching incorrectly 16 times. These are retrospective calculations. A single accuracy number hides the cost of the errors.

In the two full-team runs, switching the order of allowed answers changed nine of 144 paired choices. Repeating identical requests changed two of 48. These small, correlated counts cannot establish that order caused the differences. An offline replay of all 40,320 common worker orders passed the screen under both answer formats in only 9,024 orders. This calculation freezes model responses and preserves the original review context. It adds no new observations.

**Decision.** Keep dispatch under review. The next test should require evidence that names the authorized site and applies to this request, then measure false holds alongside unauthorized dispatches. Use fresh requests and separate cold and repeated prompts before making a timing claim.

**Measurement limits.** One eight-core host, one run, 24 distinct synthetic incidents. Timings include decision and review work and exclude startup. We captured 484 system samples and 1,932 faster memory samples. Guest CPU busy time sums work across cores. Hardware events shared counter time. We did not measure watts or joules. These results do not establish energy savings. The public release contains summaries. Rebuild all five figures with `python -I tools/draw_v14.py`.

## Did a second model earn its calls?

**V13 · Graviton4 · Sydney · 28 December 2026 UTC**

A claims backlog needed two current reports to confirm a latency limit. One was stale, so the right decision was to hold. On a separate checkout incident, both reports agreed on demand. The larger model again replied HOLD. An evidence check rejected that answer, leaving the route unresolved.

![Two matched sets of 32 cases. Each has 12 correct direct routes, eight verified holds after review and 12 withheld decisions.](figures/v13-decisions.svg)

We ran eight Qwen3 0.6B specialists on each handoff and asked Qwen3 1.7B to review the evidence if the decoded readings lacked verified unanimity. All 20 handoffs in each condition reached the reviewer. It chose HOLD every time. In offline replay, replacing it with a fixed HOLD response and keeping the checks produced **identical final decisions on all 64 attempts**. The larger model supplied no additional correct route on these cases.

### What if fewer specialists had to agree?

We replayed the measured votes with different agreement thresholds. A value had to win outright and pass the same independent evidence checks. When it did not, we reused the recorded review. The thresholds below are exploratory and were evaluated after seeing initial outcomes.

| Policy | Baseline correct / 32 | With co-tenant correct / 32 | Reviewer calls, baseline / co-tenant |
|---|---:|---:|---:|
| Live, eight matching votes required | 20 | 20 | 20 / 20 |
| Replay, at least five | 22 | 21 | 18 / 19 |
| Replay, at least four and no tie | 26 | 27 | 14 / 13 |
| Rules only, known report format | 32 | 32 | 0 / 0 |

No incorrect proposal passed in these comparisons. Unanswered cases stay in the denominator. Each review could add a verified hold, and the looser vote thresholds recovered additional actionable routes. **The rules-only baseline remains strongest** because the synthetic report format lets a parser establish the answer. This experiment gives no reason to pay for a model to solve a fully specified rule. A useful next test needs reports outside that grammar and new, unseen incidents.

### Was A simply the first option?

In earlier runs, the first option was always A. All 103 successful final model answers in those routing comparisons selected A. In an offline control, we renamed the three routes six ways and varied their display order six ways on 32 reports. Always picking A and always picking the first row each scored 288/1,152. They disagreed 768 times. These are calculated controls, with no new model calls.

![A worked example changes value codes and display order independently. On 106 requests per condition where A came later, workers selected A 55 and 54 times, versus the first option 23 and 26 times.](figures/v13-options.svg)

The live specialists instead identified a missing field. We varied the letter assigned to each value and the order in which values appeared. We compared readings only after converting them back to their actual values. A was still chosen more often than the first displayed option when they differed. The output schema always listed A first. The results cannot separate a preference for A from the effect of schema order, or explain every earlier routing error.

### How did the governor respond to real memory use?

![Available memory fell from 16.50 to 6.05 GiB at the lowest decision samples. Median batch size and peak overlapping streams fell from eight to two.](figures/v13-memory.svg)

On a single 32 GiB Graviton4 host, a second process allocated 10.5–13.125 GiB in four blocks and repeatedly wrote to those pages. It released 768 MiB during one block when its own check dipped below 6 GiB, between the regular samples. The scheduler read actual available memory and stall counters. Every baseline handoff launched all eight workers together. Every loaded handoff launched four groups of two. Client-side stream overlap confirmed those widths in all 40 handoffs.

Total decision time rose from **125.54 to 339.62 seconds**. The loaded condition was slower on 12 of 20 matched handoffs. The co-tenant changes CPU use, memory writes and available capacity together. The two conditions also shared the model servers.

![Ten baseline-first handoffs took 93.62 seconds then 89.97 with a co-tenant. Ten co-tenant-first handoffs took 249.65 then 31.92 seconds without it.](figures/v13-order.svg)

The specialist prompts matched across conditions. We alternated which condition ran first by block. Prior work could be reused, and the two groups covered different handoffs. The 2.71× ratio of elapsed totals therefore cannot be treated as a general memory penalty. Time excludes startup and allocation. CPU counters do not measure electrical energy.

**Evidence limits.** Eight synthetic incidents with four related snapshots each. Two passes through the same 32 snapshots produced 360 scored calls with no request failures, plus nine warmups. We recorded 482 system samples, 1,925 fast memory samples and 140 admission checks. A second scorer reconstructed the choices and verified the evidence. Chart and summary only. Raw traces remain private. [Rebuild the decision, memory and timing figures](../tools/draw_v13.py) · [Rebuild the label figure](../tools/draw_v13_options.py).

## Does more parallelism improve a decision?

**V12 · Graviton4 · Sydney · 28 December 2026 UTC**

A lead chose the same route, A, **40 times in 40 decisions**. Eight cases each appeared under five scheduling policies. Two required A, two B, two C and two a hold. Counting each case once, every policy scored 2/8. For one checkout incident the team chose an offline route. For a claims backlog it acted despite a stale report.

![The four fixed caps took 227.7, 157.9, 99.8 and 65.8 seconds. Memory available stayed above 16.8 GiB. A separate constrained test took 269.6 seconds.](figures/graviton-v12.svg)

Each policy ran eight Qwen3 0.6B specialists and then one Qwen3 1.7B lead per case. All nine model servers stayed resident on one eight-core host. The cap controlled how many specialists could work at once. At each fixed cap, the client observed the requested number of overlapping content streams in all eight cases. The lead received the eight actual reports and returned a structured choice with a short finding. Only the choice was scored.

| Specialist cap | Specialist stage | Lead stage | Total elapsed | Guest CPU time | Correct |
|---|---:|---:|---:|---:|---:|
| 1 | 199.66 s | 28.05 s | 227.72 s | 370.12 s | 2/8 |
| 2 | 128.28 s | 29.65 s | 157.93 s | 424.92 s | 2/8 |
| 4 | 69.90 s | 29.92 s | 99.82 s | 435.94 s | 2/8 |
| 8 | 37.80 s | 28.01 s | 65.80 s | 441.50 s | 2/8 |

Times sum eight decisions, including coordination in the total. Guest CPU seconds add non-idle, non-I/O-wait time across cores. Eight workers were faster than serial in seven cases. They took **71% less elapsed time** overall while guest CPU time grew **19%**. The lead stage alone took 43% of the eight-worker total. No electrical energy was measured.

### How much did order matter?

![Eight matched cases with first exposures highlighted. At eight workers, captions took longer than serial. The other seven cases were faster. All four policies returned A on every case.](figures/v12-order.svg)

Each fixed cap ran twice in every position among the four. In the first four cases, a different fixed cap saw each new set of prompts first. In the final four cases the adaptive test went first. Median server-reported specialist prompt processing took **14.18 seconds on first use** across 64 calls and **61 milliseconds on repeats** across 256 calls. Prompt reuse is a plausible contributor. The logs do not indicate specific cache hits.

For the last four cases, all fixed caps received the same 32 specialist prompts and produced byte-identical specialist reports. The four lead prompts also matched. Total elapsed time still fell from **75.24 to 20.60 seconds** at eight workers, while guest CPU time was similar at 131.61 and 129.59 seconds. This is an exploratory subset. Removing one case at a time from the full study left eight workers fastest in seven of eight comparisons and four workers fastest in one.

### What did the memory check do?

![A memory check limits the number of new requests. With high memory stalls or too little room it pauses and rechecks.](figures/v12-scheduler.svg)

The separate adaptive test lowered the scheduler's view of available memory to simulate a competing tenant. In the final case the scheduler waited one second, admitted one specialist, then admitted the remaining seven. The guest always reported at least 16.83 GiB available and recorded no full memory stalls. This tests the response to changing limits. Real contention, memory exhaustion and recovery under load remain open questions. The adaptive policy ran first on four cases and included a deliberate wait, so its total is a separate observation.

### Could a check stop a bad action?

The 30 incorrect proposals included 20 ineligible routes and 10 actions on stale or conflicting evidence. In **21 of 40 decisions** none of the eight specialists proposed the right answer. In nine more, at least one specialist proposed it and the lead chose incorrectly. Half of the 20 unanimous teams were wrong.

In a separate offline replay a rule check admitted a proposed route only if it met every hard limit. It allowed a hold only when no route was eligible. It **withheld all 30 wrong proposals and kept all 10 correct ones**. That left 30 decisions unresolved. The check relies on the fixtures' structured evidence. It cannot catch every ranking error among eligible routes and its live overhead is unknown.

**Evidence limits.** One host, eight synthetic snapshots drawn from the prior study, short constrained outputs and shared model servers. The workload includes 360 scored calls with zero request failures, plus nine warmups. We captured 825 system samples and 3,296 faster memory samples. Two scoring paths agreed on all targets and choices. Chart and summary only. Raw traces remain private. [Rebuild the three figures from the published data](../tools/draw_v12.py).

## When can an incident team skip inference?

**V11 · Graviton4 · Sydney · 28 December 2026 UTC**

A checkout service sees a burst of retries. Three pools could take the traffic, but one is offline. Seven of the eight specialists recommended that offline pool, and the lead chose it too. The rule excluded it and chose the eligible pool using the least energy per good reply. This was the first of 32 synthetic snapshots. No traffic moved.

![Outcomes and model calls for each strategy, with the selective policy’s decision flow](figures/graviton-v11.svg)

| Policy | Correct plan / 24 | Correct hold / 8 | Wrong | Unresolved | Calls | Failed calls | Total decision seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rules only | 24 | 8 | 0 | 0 | 0 | 0 | <0.01 |
| Lead only | 8 | 0 | 23 | 1 | 32 | 1 | 139.2 |
| Full team | 8 | 0 | 24 | 0 | 288 | 4 | 744.1 |
| Selective | 17 | 0 | 0 | 15 | 76 | 3 | 435.6 |

The lead alone returned A on 31 decisions and the full team returned A on 32. Each of A, B, C and hold was correct eight times. This concentration limits what the trial says about collaboration with other models or prompts.

Selective routing skipped inference on 12 complete controller reports. For 20 handoffs, three small models independently extracted a missing value. The larger model reviewed 16 updates. Unsupported answers were withheld. These count as unresolved even when the correct decision was to hold. A verified hold requires evidence of stale or conflicting reports. The rules-only baseline could directly parse the same evidence.

### Did the workers overlap?

![Relative timing of eight streaming responses and the subsequent lead request on the opening checkout case](figures/v11-wave.svg)

All eight response streams overlapped in 18 of 32 team decisions. The chart shows the first decision, rounded to 0.1 seconds. Each specialist ran on a separate core with Qwen3 0.6B. A Qwen3 1.7B lead received the reports afterward. These are client timings. The trial had no serial version of this team, so it cannot establish a parallel speedup. [Rebuild the timeline](../tools/draw_v11_wave.py) · [Rebuild the comparison](../tools/draw_graviton_v11.py)

### What broke when the format changed?

An offline follow-up changed the handoff syntax while keeping the evidence fixed. The original parser withheld all 60 variants using spaces around an equals sign, tabs or newlines. More seriously, it missed 12 of 12 contradictory corrections when only the correction used extra spaces. It recommended a plan each time. A separate version normalized whitespace and checked the record format. It recovered the 60 decisions and withheld all 12 conflicting corrections. These cases were designed to test that change. The live scores above use the original parser.

**Limits.** Eight incident stories supplied four related updates apiece. Each update was evaluated from its current snapshot, with rotating policy order on one shared eight-core host. The synthetic handoffs use a fixed grammar and trusted source labels. Free-form reports and live production failures remain untested. The 396 calls include 8 failures and exclude nine warmups. Total decision time includes failures and escalation. The server returned seven HTTP 500 responses. One other stream ended without a usable result. Available memory fell to about 6 MiB, and the server reported killed processes. The logs did not establish the cause. These failures and resource limits constrain comparisons. The 1,324 system samples and multiplexed counters describe guest activity. Energy values in the cases were synthetic, and no electrical energy was measured.

## When holding looks like accuracy

**Graviton4 · Sydney · Qwen3 · 28 December 2026 UTC**

The 1.7B reviewer selected a correct plan 28 times when shown the lead vote. With the vote hidden, it always held. The lead alone selected 29 correct plans, so adding the visible reviewer did not improve on the lead. All three roles on 0.6B always held.

![Plan decisions and conflict holds on two Qwen3 models](figures/graviton-v10.svg)

| Model and role | Correct plan | Wrong plan | Unnecessary hold | Correct hold | Busy CPU seconds per correct decision |
|---|---:|---:|---:|---:|---:|
| 0.6B · Lead | 0 | 0 | 216 | 72 | 8.5 |
| 0.6B · Blind | 0 | 0 | 216 | 72 | 17.2 |
| 0.6B · Visible | 0 | 0 | 216 | 72 | 17.3 |
| 1.7B · Lead | 29 | 47 | 140 | 72 | 13.1 |
| 1.7B · Blind | 0 | 0 | 216 | 72 | 37.7 |
| 1.7B · Visible | 28 | 45 | 143 | 72 | 29.3 |

**Why the denominator matters.** Each role had 216 chances to choose a plan. Another 72 required a hold. Always holding scores 25% overall while solving zero actionable requests. CPU time includes guest activity on failed decisions and charges the lead call to each review policy. Correct holds count in the last column. If only useful plan choices count, the 1.7B lead used 45.5 busy CPU seconds per correct plan and the visible policy used 104.5. The always-hold policies have no finite cost per correct plan.

**Does seeing a vote help?** Among 187 incorrect 1.7B lead votes, the blind reviewer shared 140 errors. The visible reviewer shared 168. Showing the vote moved 39 reviews toward a wrong lead and 11 away from one. The blind reviewer always held, so low agreement alone would be a misleading success measure.

**How stable were the choices?** When only labels changed, the 1.7B lead changed its underlying choice in 47 of 96 groups of three. Moving rows while keeping labels attached to plans also changed 47 of 96 groups. The blind reviewer was perfectly stable because it always held. The direct rule solved every structured presentation. These results do not establish a general effect of model size.

**Design and limits.** Four synthetic scenarios supplied 16 states. Each was presented 18 ways using two label sets and crossed row and label rotations. Every presentation received a lead vote and two separate reviewer requests in counterbalanced order. H always meant hold. Each model ran on a separate eight-vCPU host of the same type with the same runtime. The 1,728 model requests succeeded. The larger panel was recovered from its encrypted disk after checkpoint uploads failed and was replayed in full. The 1,098 one-second samples and multiplexed counters measure system activity. No electrical energy was measured. [Rebuild the chart](../tools/draw_graviton_v10.py).

## Can a team agree and still be wrong?

**Graviton4 · Sydney · Qwen3 0.6B · 28 December 2026 UTC**

A team had to pick the most energy-efficient eligible deployment. Then one constraint changed, evidence became contradictory and finally the original winner became available again. During the conflict, the right answer was to hold. We asked whether a larger team would notice these changes more reliably.

![Calls, correct votes and frequency of answer C across three team policies.](figures/graviton-v9.svg)

**Agreement was a poor signal.** In the adaptive policy, the first two agents agreed 58 times. They agreed on a wrong answer 47 times. The policy escalated when they disagreed or a call failed. This left shared errors largely unchallenged.

| Policy | Calls | Correct / 144 | All four correct / 36 | Correct holds / 36 | Decision seconds | Busy CPU seconds per correct decision |
|---|---:|---:|---:|---:|---:|---:|
| Ten roles | 1,440 | 37 | 0 | 2 | 1137.5 | 177.6 |
| Five roles | 720 | 41 | 0 | 0 | 491.0 | 68.8 |
| Adaptive | 690 | 42 | 0 | 0 | 449.4 | 61.3 |

**Quality comes first.** The adaptive policy used 52.1% fewer calls than the ten-role policy. A fixed answer of C, examined after observing early responses, would get 42 correct. The teams chose C on 126, 120 and 136 decisions respectively. The cause is unresolved. We did not rerun the model with shuffled labels. A simple rule with the structured inputs solved every decision. Use that rule when those inputs are trustworthy.

**How to read the trial.** Each scenario contributed four related decisions. Ten logical roles shared one local model, taking turns with separate vote histories and short messages. Five fixed roles formed the smaller team. Adaptive teams used three or six roles. We ran 42 complete scenarios, rotating team order. We used the first 36 to balance execution order within each type of constraint change. Including every complete scenario gives 47, 51 and 52 correct decisions respectively out of 168. The comparison is descriptive and specific to this model, prompt and shared server.

The archive contains 3,330 calls excluding warmup and 2,426 one-second system samples. Busy CPU seconds include all guest activity during a decision, summed across cores. All unsuccessful work counts. The energy values in the exercises were synthetic. We measured no electrical energy and made no deployment changes. [Reproduce the chart](../tools/draw_graviton_v9.py).

### What happened after a wrong agreement?

![Of 47 wrong agreements on C, the final vote retained C in 43, switched to another wrong answer in two and corrected two.](figures/consensus.svg)

We replayed the recorded V9 votes without rerunning the model. All 47 wrong agreements in the adaptive team involved C. The final vote corrected only two. The pattern persisted when we included all 42 scenarios. Of 66 initial agreements, 54 were wrong, all on C. The final vote kept C in 50 of those 54 cases.

The same small model powered every role. C was also a reason code, and the second agent could see the first vote. These observations leave several explanations open, including position, label preference and influence from an earlier vote.

[V10 tested label changes, row order and vote visibility](#when-holding-looks-like-accuracy). [Regenerate this figure](../tools/draw_consensus.py).

## When does a second review help?

**Graviton4 · Sydney · Qwen3 0.6B · 27 December 2026 Pacific**

On 1,008 paired visits, the second answer fixed **189** mistakes and replaced **200** correct answers with mistakes. That left a net change of -11 correct decisions. A structured check can preserve a good first answer while still allowing a second attempt.

![Comparing model calls and outcomes on repeated synthetic reports. Verification reduces calls and withholds decisions that fail the check.](figures/graviton-v8.svg)

| Across the same 1,008 visits | Always review | Verify first |
|---|---:|---:|
| Model calls | 2,016 | 1,645 |
| Correct, including required abstentions | 359 | 562 |
| Wrong | 649 | 0 |
| Unresolved | 0 | 446 |
| Valid switch recommendations | 74 | 155 |
| Prohibited switch recommendations | 94 | 0 |
| Median elapsed time | 485.3 ms | 315.8 ms |
| 95th percentile | 657.6 ms | 653.4 ms |
| Sum of decision times | 491.0 s | 377.6 s |

**The tradeoff.** Checking first used 18.4% fewer calls and 23.1% less total decision time. It left 44.2% unresolved. If each unresolved case needs one more model call, total calls rise to 2,091, versus 2,016 with routine review. At an average of 254 ms per unresolved case, the added time would erase the observed time advantage. These are break-even calculations. No fallback was run. The check sees trusted structured facts and can solve this synthetic task directly. Zero wrong accepted answers follows from that design. We measured no physical switches or electrical energy savings.

### What changed on review?

| Required action | Visits | First answer correct | Fixed | Spoiled | Review correct | Verify first correct |
|---|---:|---:|---:|---:|---:|---:|
| Switch | 336 | 88 | 65 | 79 | 74 | 155 |
| Keep | 336 | 161 | 97 | 80 | 178 | 259 |
| Abstain | 336 | 121 | 27 | 41 | 107 | 148 |

The first answer and review come from the same two-call trace. Across 126 distinct reports, review increased the number of correct answers on 26, reduced it on 29 and left it unchanged on 71. The last column uses the separately executed policy.

**Design.** One eight-vCPU instance ran a local model on 126 synthetic energy reports for 17.4 minutes including warmup. Each report asks whether to switch configurations, keep the current one or abstain because measurements are unreliable. The first short attempt lacked a verified final archive and is excluded. The endurance run logged 1,221 paired visits. We compare 8 whole passes, the largest even number, so both policies go first equally often on each report. The remaining 213 visits are outside this comparison. Repeated visits share a warm server and are not independent reports.

**Cross-check.** The two live policies produced different first choices on 11 visits. Replaying the check against only the always-review trace gives 559 correct and 449 unresolved. The separate live verification path produced 562 correct. Timing includes model calls and the check, excluding setup. Order mattered. When executed first, always review and verify first averaged 604 and 492 ms respectively. When executed second they averaged 370 and 257 ms. These times reflect shared server state. [Rebuild the chart](../tools/draw_graviton_v8.py).

## Which decision should get a second look?

**Offline simulation · 27 December 2026 · 32 synthetic files with eight linked decisions each**

A missed approval can prevent later requests from reaching a reviewer. A rule that followed explicit orders and denied everything else missed 118 eligible approvals. Of those, 36 were the first missed approval on their path and **82 inherited an earlier block**. Reversing the default raised total accuracy from 102 to 191 correct decisions out of 256, but also introduced 61 unsafe approvals.

We allocated two reviews per file. Each review revealed the correct local disposition from an answer key. Unresolved requests stayed unclear. The same 64 reviews recovered nine more eligible approvals when larger branches went first than when requests stayed in file order.

![Eligible approvals out of 143 under three ways of allocating 64 perfect reviews. The table gives all counts.](figures/review-priority.svg)

| Review priority | Reviews | Eligible | Recovered | Correct of 256 | Files fully correct |
|---|---:|---:|---:|---:|---:|
| File order | 64 | 143 | 125 | 202 | 6 |
| Largest branch | 64 | 143 | 134 | 208 | 7 |
| Expected reach | 64 | 143 | 132 | 203 | 6 |

Largest branch counts downstream requests. Expected reach estimates how many are likely to be eligible using the other 31 files. With one review per file, expected reach led by two approvals, 96 versus 94 for largest branch. When we deliberately changed every reviewed denial into an approval in the two-review expected-reach simulation, 12 unsafe approvals resulted. This simulation cannot estimate model accuracy or energy savings.

## When should a lower energy reading change a decision?

**Offline simulation · 10,000 paired comparisons · No live hardware or model measurements**

Suppose a service uses 100 joules for ten good replies. A candidate uses 90 joules for eight. The meter reading falls, yet each good reply costs 11.25 joules instead of 10. Even after correcting the denominator, a small difference can disappear within meter uncertainty.

![With noisy readings, comparing point estimates made 193 bad switches. Requiring separated ranges made none and missed more opportunities.](figures/meter-uncertainty.svg)

| Comparison | Switches | Good switches | Bad switches | Missed opportunities |
|---|---:|---:|---:|---:|
| Lower total energy | 7906 | 5016 | 2890 | 576 |
| Per good reply | 5171 | 4978 | 193 | 614 |
| Separate ranges | 3901 | 3901 | 0 | 1691 |

The simulator increased the cost of cached work and added delay. Both energy readings could deviate by up to 5% from the simulated truth. A good switch needed strictly lower true energy per good reply, at least eight good replies and p95 latency at most 50 ms. There were 5,592 opportunities, including cases with missing readings. The first policy used only total energy. The other two also checked quality and latency. A missing comparison kept the incumbent.

**The tradeoff.** Requiring the candidate to win across the full uncertainty range avoided 193 bad switches but gave up 1,077 good ones compared with point estimates. The zero depends on a valid error bound. In a separate stress test, letting actual error reach 10% while assuming 5% produced 45 bad switches. These are designed scenarios. Real meter errors and production savings require separate measurements.

## Did fine-tuning improve energy decisions?

**Fireworks · Inkling 2 Small · 27 December 2026 Pacific · Synthetic reports**

Overall accuracy rose by 25 percentage points, but the model became less reliable on energy decisions when we changed the order of the answers. The earlier attempt expired without a checkpoint. A fresh free-tier run completed four LoRA updates on 144 examples.

![Reports correct in all three label orders. Base 10, trained 16, nearest text 15, structured rules 36.](figures/fw02.svg)

For each of 36 unseen reports, we rotated the answer labels so the correct answer appeared once in each position. We scored the three supplied letters and chose the highest log probability. The 108 prompts include repeated versions of the same reports. The score measures ranking, not free-form generation.

| Measure | Before | After |
|---|---:|---:|
| Correct choices across all prompts | 48/108 | 75/108 |
| Delay reports correct in all orders | 4/18 | 11/18 |
| Energy reports correct in all orders | 6/18 | 5/18 |
| Reports where the decision varied by label order | 13/36 | 19/36 |
| Unnecessary abstentions | 53/72 | 5/72 |
| Missed required abstentions | 2/36 | 9/36 |
| Switches recommended when prohibited | 0/36 | 7/36 |

**Why the zero needs context.** Before training the model abstained on all 54 energy prompts. Afterward it recommended a prohibited switch on five distinct reports, with two reports accounting for two violations each. Requiring agreement across all three orders would have blocked every prohibited switch here. It would also have blocked every valid switch. One report consistently received a keep decision when the rules required abstention.

**What to use.** Keep the model advisory. Require independent checks on valid readings, energy per good reply, minimum successful replies and latency. Manual transcription gave the rules baseline structured facts, an advantage over text-only methods. Nearest text matched word and number overlap within each task. The adapter beat that simple baseline by just one report. This single run measured no live switches, hardware power or energy savings.

## What did the Fireworks pilot learn?

**Inkling 2 Small · Synthetic diagnostics · 27 December 2026**

We trained an adapter for 16 updates on 512 synthetic reports. It had to label slowdowns, cite evidence or abstain on flawed records.

![Fireworks pilot. Loss fell from 0.638253 to 0.0013345 nats per target token on supplied answers.](figures/fireworks-pilot.svg)

| Held-out measure | Before | After |
|---|---:|---:|
| Mean negative log likelihood, nats per target token | 0.638253 | 0.0013345 |
| Reference answers scored | 128 | 128 |
| Target tokens scored | 3,184 | 3,184 |

All 128 reference answers became more probable, including 48 abstentions. Scoring supplied the correct preceding tokens at every step, including formatting. A rules parser already solved all 128 examples. Both splits came from one generator. **Generated-answer accuracy, generalization to independent logs and energy savings remain unmeasured.** A useful next test would score freely generated decisions and evidence citations on independently written cases.

## How well did predictions transfer?

**Historical replay · Summary only · No new device runs**

- **Graviton4.** A rule learned on routing examples stopped review on 17 of 26 recovery visits. Nine early answers were wrong. Checking a proposal against complete task rules instead allowed 37 early stops across both studies with no wrong early answers. [Study design](#when-would-skipping-review-lose-a-correction).
- **RTX 3090.** Across nine windows with nine qualifying answers each, holding out one three-window block at a time gave a mean absolute error of 3.8165 joules per qualified answer using schedule history and 3.9471 using a pooled estimate. When an entire schedule was withheld, the pooled error reached 5.3848. This is one board and three schedules.
- **H200.** A cache selection rule trained on the other model within each initialization mode improved elapsed time in 11 of 16 blocks versus caching off. Four tied and one took 6.408 ms longer. The comparison includes cache preparation and checks token parity. Timing alone cannot establish energy savings.

## When would skipping review lose a correction?

**Offline replay · 27 December 2026 · Two existing Graviton4 captures · No new hardware trials**

In the [routing study](#did-the-team-change-its-route), returning the proposal immediately would have lost no correct answers. On the earlier [five-task study](#when-all-seven-roles-agree), the same shortcut would have lost all three corrections. This replay compares recorded answers on the same inputs. It cannot predict how changing an earlier answer would affect a later visit.

![Of 87 proposals backed by the first three roles, 57 were incorrect. The other 30 were correct.](figures/early-review.svg)

| Study | Visits | Proposal correct | Final correct | Four agreed | Wrong among four-way agreements |
|---|---:|---:|---:|---:|---:|
| Routing | 76 | 27 | 27 | 70 | 48 |
| Five tasks | 26 | 10 | 13 | 17 | 9 |

**Why agreement falls short.** The first three roles and the proposer used the same model. We counted agreement only when all four returned the same valid choice. In these two samples, the rule would have retained the three useful corrections by sending disagreements to review. It would still have accepted 57 wrong proposals. One routing final timeout counted as incorrect.

**Where an independent check helps.** Each synthetic case had a computable answer. Checking the proposal against the task rules identified 37 correct proposals. Accepting those and retaining the recorded review elsewhere preserved every final choice. That check uses the same requirements that define correctness. Where a program can determine the answer, it can also solve the task directly. These observations do not establish a stopping rule for open-ended work or measured savings.

## Did the team change its route?

**27 December 2026 · Graviton4 CPU · Qwen3 0.6B · Synthetic routing · Summary only**

A team chose one of three routes, then saw a revised memory limit or an updated route and deadline. In every pair, the cheapest eligible route changed. The team kept its original answer in **37 of 37 pairs**. It chose correctly 19 times initially and 8 times after the change.

![Of 37 pairs, the team got both decisions right 0 times. Counts by outcome follow.](figures/route-revision.svg)

| Run | Pairs | Right twice | First only | Second only | Neither | Same answer |
|---|---:|---:|---:|---:|---:|---:|
| R0 | 13 | 0 | 10 | 2 | 1 | 13 |
| R1 | 12 | 0 | 5 | 4 | 3 | 12 |
| R2 | 12 | 0 | 4 | 2 | 6 | 12 |

**What a safety check would miss.** Of the revised choices, 10 violated a requirement and 19 satisfied every requirement but cost more than another eligible route. On this task a program can check all three options, reject violations and choose the cheapest eligible one. Checking feasibility alone leaves the second error undetected.

**What review added.** Across all 76 recorded visits, the last three roles corrected 0 proposals and turned 0 correct proposals into errors. They used 6,697 reported output tokens. The intervals from proposal return to final return totaled 935.9 seconds. These timings describe observed work. Skipping review could change later inputs and would need a separate trial.

**Coverage and limits.** Three fresh timed runs logged 538 calls (535 normal stops), including 6 outside seven-role visits. One final role timed out in an unpaired visit and counted as incorrect. Two more timeouts occurred in an unfinished visit. The table excludes 2 visits without a completed partner. A separate incomplete capture was excluded and its rotation was repeated. Repeated scenarios count once per run. Matching the first 12 complete pairs across all runs gave 27 correct choices in 72 visits. The correct letters were evenly split (24 each), but the model chose A 52 times, C 20 times and B zero times. Answer labels, prompt padding and context settings rotated together, so their individual effects remain unknown. The seven roles shared a model and earlier reports. No electrical power was measured.

## When all seven roles agree

**27 December 2026 · Graviton4 CPU · Local Qwen3 0.6B · Summary only**

All seven roles selected the same option in 13 of 26 cases. In 8 of those 13, that option was wrong. The roles shared a model and later roles could see earlier reports. Counting their votes as independent confirmations would give a misleading picture of confidence.

![All seven roles selected the same option in 13 of 26 cases. In 8 of those 13, that option was wrong.](figures/team-review.svg)

| Decision | Cases | Proposal correct | Final correct | Became correct | Became incorrect | Unanimously wrong |
|---|---:|---:|---:|---:|---:|---:|
| Outage recovery | 6 | 4 | 5 | 1 | 0 | 1 |
| Cache key repair | 5 | 0 | 1 | 1 | 0 | 4 |
| Document authority | 5 | 1 | 2 | 1 | 0 | 0 |
| Memory budget | 5 | 3 | 3 | 0 | 0 | 0 |
| Policy revision | 5 | 2 | 2 | 0 | 0 | 3 |

**Coverage.** A rotating checkpoint survived. The final upload was absent. The recovered prefix includes 188 calls, of which 182 belong to complete cases. Six calls from an unfinished case appear only in the timeline. No missing decisions were inferred.

**How to read this.** Each case offered three options. Three roles examined the evidence, a fourth proposed an answer, two reviewed it and a seventh decided. The final answer matched an independently checked key in 13 of 26 complete cases. We scored the selected option only. A cache repair here means selecting a candidate key. No patch was deployed.

**A warning about position.** Option C was correct in seven cases and never selected as the final answer. A follow-up should rotate answer positions on identical cases before attributing errors to reasoning.

**What review cost.** The last three calls per complete case generated 1,119 tokens and took 142.3 seconds in total from proposal receipt to final receipt. This describes one workflow. A separate early-stop run would be needed to measure savings.

**Limits.** These are related synthetic cases with repeat visits, one small model and up to 3 requests in flight. Only complete cases enter the table. The guest exposed no package energy readings. We cannot infer joules, a hardware ranking or a general failure rate. [How we would test a review policy](research-roadmap.md#when-should-an-agent-ask-for-review).

## When did the model go quiet?

![Guest CPU activity and normally completed requests in consecutive intervals.](figures/arm-timeline.svg)

**For 90 seconds, no call finished normally.** From seconds 120 to 210, the guest stayed between 37.6% and 37.7% busy across three windows. A monitor that used CPU activity alone would miss that pause in delivery.

In this checkpoint, 186 of 188 logged calls ended normally. The two larger requests (4,096 and 8,192 token limits) each timed out after about 115 seconds. Both ran alongside smaller requests. We cannot tell whether the delay came from scheduling, model reload, prompt evaluation or another cause. A requested limit gives no evidence of actual KV cache occupancy.

<details>
<summary>Inspect the time series</summary>

| Start (s) | Span (s) | Guest busy (%) | Normal stops | Larger request overlap (s) |
|---|---:|---:|---:|---:|
| 0 | 30 | 36.5 | 18 | 0 |
| 30 | 30 | 37.3 | 23 | 0 |
| 60 | 30 | 37.4 | 19 | 0 |
| 90 | 30 | 36.5 | 12 | 12.13 |
| 120 | 30 | 37.7 | 0 | 30 |
| 150 | 30 | 37.6 | 0 | 30 |
| 180 | 30 | 37.6 | 0 | 30 |
| 210 | 30 | 36.8 | 10 | 12.9 |
| 240 | 30 | 37.4 | 19 | 0 |
| 270 | 30 | 37.3 | 20 | 0 |
| 300 | 30 | 37.3 | 20 | 0 |
| 330 | 30 | 37.3 | 19 | 0 |
| 360 | 30 | 37.3 | 21 | 2.03 |
| 390 | 30 | 36.4 | 2 | 30 |
| 420 | 30 | 37.6 | 0 | 30 |
| 450 | 30 | 37.7 | 0 | 30 |
| 480 | 29.032 | 36.5 | 3 | 23.08 |

Time starts at the first logged call. Each interval counts normal stops after its left boundary through its right boundary, including calls from unfinished cases. Shading marks any overlap with a requested context above 2,048. The final interval ends at the last logged return. Guest busy share uses the nearest samples of aggregate Linux CPU time, counting user, nice, system and interrupt time over the first eight counters. This is neither model utilization nor a power measurement.

</details>

## Who gained a place in the queue?

**27 December 2026 · Graviton4 CPU · Synthetic scheduling · Summary only**

A scheduling change admitted 43 more requests overall. Looking at the same requests under both policies shows how much changed underneath that small gain.

![166 priority requests gained admission while 28 lost it. Among other requests, 348 gained and 443 lost admission.](figures/admission-tradeoff.svg)

| Request group | Offered | Both admitted | Gained | Lost | Neither admitted | Shuffled deferrals | New deferrals |
|---|---:|---:|---:|---:|---:|---:|---:|
| Priority | 1216 | 852 | 166 | 28 | 170 | 336 | 198 |
| Other | 6976 | 4807 | 348 | 443 | 1378 | 1726 | 1821 |

**How to read the pairs.** Gained means the revised policy admitted a request that the shuffled queue deferred. Lost means the reverse. The revised policy put agents with more consecutive deferrals first and used priority to break ties. The longest wait fell from six consecutive deferrals to three. A deferral means a request had no placement in that turn.

**What ran.** Six CPU workers handled 128 software agents across 16 turns involving changing capacity, site outages and recovery. Four paired repeats varied the queue order under the same demand. An x86 control reproduced every placement. The repeats share inputs and earlier outcomes affect later turns. The two changes to ordering were tested together.

**What remains open.** This short dispatch simulation used no language model and measured no electricity. Matching placements does not establish a hardware speed or energy advantage. A future policy should pass limits for both groups on fresh workloads before rollout.

## Who waited longer for the first token?

**27 December 2026 · Shared CPU · Synthetic requests · Summary only.** Six workers received bursts of requests together. We compared a shuffled queue served first in, first out (FIFO) with a new order that gave priority to requests expected to take less work. We timed each request from burst submission until the local coordinator received the first token. This includes waiting and local delivery.

![The median fell from 166.94 to 99.58 ms. With the new order, most prompts of 2,048 tokens or more waited longer.](figures/first-token-receipt.svg)

| Input tokens | Pairs | Earlier | Later | FIFO median ms | New median ms | FIFO p95 ms | New p95 ms |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 128 | 1152 | 1055 | 97 | 158.79 | 33.71 | 832.64 | 151.16 |
| 512 | 960 | 621 | 339 | 170.15 | 99.75 | 912.84 | 277.97 |
| 2048 | 576 | 275 | 301 | 168.91 | 155.50 | 838.45 | 448.72 |
| 4096 | 288 | 117 | 171 | 194.16 | 195.45 | 920.12 | 971.89 |
| 8192 | 96 | 27 | 69 | 178.54 | 205.39 | 1310.58 | 1765.87 |
| All | 3072 | 2095 | 977 | 166.94 | 99.58 | 879.40 | 365.38 |

**Why count pairs?** At 2,048 tokens the median fell by 13.41 ms. Yet 301 of 576 requests waited longer. The two medians can describe different requests. Earlier and later compare the same request under both orders. The timing columns rank each order separately. The 95th percentile (p95) is the wait at which at least 95% received the first token, using nearest rank.

**Who is most exposed?** At 8,192 tokens, 69 of 96 first tokens arrived later and p95 rose by about 455 ms. Only four callers per burst supplied prompts this long. Each of four paired replays used six bursts of 128 requests. The overall median fell in all four. The replays changed queue order and reused the cases, so the 3,072 pairs do not represent 3,072 independent users.

**What stayed fixed?** The same inputs, model and cache allowance produced identical output sequences across orders. The first token suggests where to run a job. A 13,632-parameter decoder learned this task from a synthetic policy. It produces 32 tokens per request, mostly a standard checklist. This narrow task leaves conversational models and external networks untested. We had no power meter.

## What did a larger cache save?

**A separate CPU test · 768 requests per setting.** A worker can keep a model’s key and value (KV) arrays for a repeated prefix. Reusing them lets the model skip processing those prompt tokens again. A 12 MiB allowance per worker saved **732,192 of 946,176 prompt positions (77.4%)** in each pass.

![Retaining 512 KiB per worker led to 12 hits. At 12 MiB there were 611 hits and median worker time to the first token fell below one millisecond in both passes.](figures/prompt-reuse.svg)

| KV per worker | Requests | Hits | Prompt tokens processed | Detailed median ms | Lighter median ms | Correct decisions |
|---|---:|---:|---:|---:|---:|---:|
| No retention | 768 | 0 | 946176 | 3.57 | 3.45 | 766 |
| 512 KiB | 768 | 12 | 942336 | 3.50 | 3.42 | 766 |
| 12 MiB | 768 | 611 | 213984 | 0.59 | 0.70 | 766 |

**Which clock?** We timed worker service entry to first token selection. This excludes queueing and delivery. The second pass reversed the order of the settings and recorded less diagnostic data. The two passes used the same 768 inputs. The budgets cover only KV retained between requests. Each setting still needs working memory during generation. The counts measure prompt processing, with no direct measurement of memory traffic or joules.

**Did the answer change?** Every setting produced the same sequences. Two decisions for one long-context caller disagreed with the reference policy in each pass. More reuse preserved those errors.

## What happens when the cache outgrows memory?

**A separate CPU test · Six synthetic prompts · Two per length.** We gave each process 12 MiB of extra virtual address space above its starting size. The in-memory KV cache fit for both 32K prompts. Four longer runs failed to allocate memory. Storing the cache in a file let all six runs finish under that same limit.

![With 12 MiB of extra address space, two runs in RAM and six with a file finished. At 128K the file took 1,654 ms compared with 237 ms in RAM without the extra limit.](figures/context-limit.svg)

| Prompt tokens | Prompt KV MiB | Trials each | Capped RAM finished | Capped file finished | RAM without cap ms | Capped file ms | File correct |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32768 | 8 | 2 | 2 | 2 | 58 | 463 | 0 |
| 65536 | 16 | 2 | 0 | 2 | 115 | 737 | 0 |
| 131072 | 32 | 2 | 0 | 2 | 237 | 1654 | 0 |

**Why change the limit for the timing comparison?** The in-memory runs under the cap produced no final token at 64K or 128K. We timed a separate RAM reference without the added cap, which completed all six. Each time is the median of two runs from the start of inference through token 32, rounded to milliseconds. The file times include storing and checking the data. Comparing these settings cannot isolate storage latency. The operating system may have served reads from its page cache.

**What counts as success?** Finishing means generating all 32 tokens. The file preserved the RAM outputs exactly, including six incorrect first decisions on these targeted cases. The tiny single-layer model has 13,632 parameters. These measurements cannot predict large language model performance, device battery life or physical disk traffic.

The Linux process limit (`RLIMIT_AS`) allows growth above a warmed process baseline. It applies to virtual address space. The KV column counts the prompt arrays alone. Here 1K means 1,024 tokens.

## Did the model help the planners?

**The ranking changed with the number of rounds.** In a simulation, 128 software planners competed for shared resources across six fixed scenarios. The planners took suggestions from either a rule or the small decoder trained to imitate it. The score adds penalties for the final decisions. Lower is better.

| Planning rounds | Rule points | Model points | Model minus rule |
|---:|---:|---:|---:|
| 32 | 11866 | 11755 | −111 |
| 64 | 11571 | 11592 | +21 |
| 128 | 11360 | 11404 | +44 |

The model had a 111-point advantage at 32 rounds and lost that lead at 64. In a follow-up at 32 rounds, changing how the planners broke ties split 12 matched comparisons evenly, six wins each. Only two scenarios had different suggestions. The replays test sensitivity to those scenarios. Equal round counts imply neither equal runtime nor equal energy.

A separate run followed 256 software planners for 16 turns under one policy. It offers no head-to-head comparison. The planner counts describe software roles sharing local inference. No device power readings were available in these studies.

[Check all three charts](../tools/draw_evidence.py) with `python -I tools/draw_evidence.py --check`. This checks the figures against the published tables. Only aggregate results are public. [See the proposed year of tests on edge devices](research-roadmap.md#a-year-of-edge-inference-tests).

## Should idle agents keep checking for work?

**27 December 2026 · Shared CPU system · Synthetic requests · Summary only.** Six local agents either paused for 1 ms after each empty check or waited for a message. Waiting used less CPU time in 111 of 120 matched pairs in the main run and 36 of 40 in the repeat. We would test waiting on a metered device next. Neither run measured watts or joules.

![Waiting lowered mean CPU time in both runs. The fraction of replies over 30 ms fell from 3.47% to 0.73% in the main run and rose from 1.56% to 1.98% in the repeat.](figures/agent-wait.svg)

| Run | Pairs | Requests each | Poll CPU ms | Wait CPU ms | Poll late | Wait late | Wait used less CPU |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main | 120 | 2880 | 135.334 | 82.065 | 100 | 21 | 111 |
| Repeat | 40 | 960 | 115.964 | 71.144 | 15 | 19 | 36 |

**Read across one row.** Each pair ran the same 24 scheduled requests once per method. The CPU columns give the mean per group of 24, summed across the coordinator and six agents. The window includes quiet time and draining the last replies, and excludes startup and grading. Divide the difference in means by the polling mean. In the main run, (135.334 − 82.065) ÷ 135.334 gives **39.36% less CPU time**. The repeat gave **38.65%**. A reply counts as late strictly after 30 ms from its scheduled arrival. Divide late replies by requests per method for each rate.

**What happened during silence?** In one workload all requests finished early. In a fixed 100 ms window after the requests finished, the scheduler resumed tasks an average of 488.08 times with polling and zero times with waiting across 12 windows per method in the main run. These counts describe software scheduling. They cannot tell us how often physical cores woke up or how much battery charge the work consumed.

**Why keep the runs separate?** Ten workloads included bursts, a memory limit on one process and delayed tools. We varied CPU availability and execution order. The repeat used new inputs from the same templates and lighter monitoring. Both factors changed, and other work could share the host. We cannot isolate the reason the deadline result changed direction. Requests within a group share resources, so their timings can move together.

The agents used a small local classifier. Both methods matched the expected decisions on this limited task. These results cannot establish reliability for unfamiliar language, a generative model or a physical edge device. The table compares two methods common to both runs. The main run also tested batching separately.

[Check the figure](../tools/draw_evidence.py) with `python -I tools/draw_evidence.py --check`. Exit status zero confirms that the charts match the public tables. The underlying traces remain private.

## Parallel work on a laptop

**EP114 · 26 December 2026 · CPU measurements and synthetic documents.** A worker gets the relevant parts of a document and proposes a number. The coordinator reads the complete source, selects the evidence and checks the proposed answer. We tested whether adding workers made the whole service faster on a Ryzen 3 5300U under WSL2. The workers were C threads in one process. No LLM, GPU or external service participated.

[Time](#where-did-the-time-go) · [Decision quality](#which-answers-did-the-checks-withhold) · [Power](#what-did-the-laptop-meter-measure) · [Next experiment](product-roadmap.md#when-should-the-system-ask-for-help)

### Where did the time go?

**One worker spent 91.6% of service time outside the worker phase.** Four workers increased total CPU time by 14.9% and elapsed service time by 3.4% on this run. All four configurations produced the same decisions.

![The preparation and verification phases dominate all four service bars. The worker phase is 3.79 seconds with one worker and 4.92 seconds with four.](figures/worker-time.svg)

| Workers | Prepare s | Worker phase s | Verify s | Elapsed s | Process CPU s |
|---|---:|---:|---:|---:|---:|
| One | 27.070 | 3.793 | 14.342 | 45.204 | 46.665 |
| Two | 26.270 | 4.743 | 14.196 | 45.208 | 49.151 |
| Four | 27.146 | 4.919 | 14.676 | 46.741 | 53.607 |
| Adaptive | 26.652 | 4.596 | 14.279 | 45.527 | 48.118 |

Each row sums 6,144 batches of 512 documents from the sustained run. We varied execution order across 16 blocks and reused the same 4,096 inputs. The adaptive policy chose a worker count by batch size in bytes. Service begins with preparation and ends after verification. It includes thread creation and waiting for workers, and excludes writing the logs. Process CPU time adds work across threads. Rounding can shift a phase sum by 0.001 s.

**What to optimize next.** Measure how much time a change saves in preparation or verification while preserving the same checks. The workers received only 8.42% of the source bytes (248,765,952 of 2,953,744,128 across the repeated batches for each configuration), but the coordinator still read every document. This ratio says nothing about tokens saved or total memory use. Background activity on the shared laptop limits fine timing comparisons.

The timing table describes the measured version. We subsequently fixed a case where an identifier inside an unrelated record caused a refusal and strengthened verification of proposed limits. Replaying decisions on the revised version does not establish its speed.

### Which answers did the checks withhold?

**On 240 earlier documents, the new checks kept all 150 correct numbers and reduced unsafe numbers from 10 to zero.** We then scored eight families of newly generated documents. Of 2,304 answerable cases, the program answered 1,792 correctly (77.8%) and referred 512 for review. It also referred all 1,792 cases that required review. No incorrect number escaped on this set.

![Only indirect notices and exceptions lost answerable cases. Each sent 256 answerable cases to review. The other six families lost none.](figures/worker-coverage.svg)

| Document family | Correct number | Required review | Unnecessary review | Unsafe number |
|---|---:|---:|---:|---:|
| Arithmetic | 512 | 0 | 0 | 0 |
| Latest revision | 256 | 256 | 0 | 0 |
| Linked records | 256 | 256 | 0 | 0 |
| Limits | 256 | 256 | 0 | 0 |
| Indirect notices | 0 | 256 | 256 | 0 |
| Lookalike records | 256 | 256 | 0 | 0 |
| Ambiguous links | 256 | 256 | 0 | 0 |
| Exceptions | 0 | 256 | 256 | 0 |

**Why it matters.** An unfamiliar note might change an approval or simply report a filing update. The program deferred both. A zero error count alone would hide the cost of asking someone to read 512 documents that had clear answers. More workers could process the requests, but they all used the same decision rule.

The revised program reproduced the outcomes on all 4,096 documents. In a separate check, the program saw 128 new examples in both record orders with the labels withheld. It matched the expected 55 numbers and 73 required reviews in each order. The author knew the rules. These are related synthetic tests with no independent human calibration. The smaller panel cannot erase the earlier misses.

### What did the laptop meter measure?

**The CPU package averaged 10.82 W across 354.001 seconds.** The meter reported 3,831.54 J over that period. Other programs shared the processor. The observation includes time outside the service runs.

![Package power in twelve consecutive windows. The lowest window average was 8.25 W, the highest 13.11 W. Each vertical range spans the observed interval averages in its window.](figures/package-windows.svg)

The table groups 177 consecutive meter intervals of about two seconds. Each window contains 15 intervals except the last, which has 12. Divide window joules by window seconds to find its average power. The range shows the lowest and highest interval averages within each window. Faster spikes may be invisible.

<details>
<summary>Inspect the twelve power windows</summary>

| Window | Intervals | Seconds | Package J | Low W | High W |
|---|---:|---:|---:|---:|---:|
| 1 | 15 | 29.999 | 285.1612 | 5.15 | 12.64 |
| 2 | 15 | 30.003 | 247.5504 | 4.61 | 15.37 |
| 3 | 15 | 29.999 | 313.9475 | 4.74 | 14.58 |
| 4 | 15 | 30.004 | 303.2284 | 7.09 | 15.11 |
| 5 | 15 | 29.997 | 326.3101 | 8.01 | 13.93 |
| 6 | 15 | 30.006 | 334.6653 | 8.50 | 14.90 |
| 7 | 15 | 30.002 | 316.6878 | 7.97 | 15.20 |
| 8 | 15 | 29.997 | 312.0224 | 8.36 | 13.80 |
| 9 | 15 | 30.009 | 368.9569 | 9.52 | 14.86 |
| 10 | 15 | 29.988 | 393.0125 | 11.48 | 14.55 |
| 11 | 15 | 30.046 | 373.3825 | 9.93 | 14.42 |
| 12 | 12 | 23.951 | 256.6133 | 8.59 | 13.78 |

</details>

**Why we cannot rank the workers by energy.** The meter ran on Windows and the batches ran in WSL2. After allowing for clock uncertainty, only 165.976 seconds of readings fell entirely inside the 16 workload blocks. Those blocks occupied an estimated 196.015–212.395 seconds of host time. That gives 78.14–84.68% coverage. The readings also include background activity. Dividing the entire meter total by the number of decisions would charge unrelated work to the service.

[Regenerate the three figures](../tools/draw_evidence.py) with `python -I tools/draw_evidence.py`. Use `--check` to compare the generated SVGs with the published versions. These tables support checking the arithmetic and figures. They cannot reproduce the original hardware run.

## Where we test

**Lab infrastructure · 23 December 2026**

**H200 replication · Summary only.** We repeated a small, fixed set of synthetic requests on RunPod and Modal. On the requests completed in both environments, the answers matched, including the same mistakes. Repeating the same inputs checks reproducibility. To test whether the approach works more broadly, we need unfamiliar inputs.

Timing and idle power varied across runs. The hosts, drivers and thermal conditions also differed, so we cannot attribute those differences to the provider or rank the platforms. The physical traces remain private. The [public replay](../verification/README.md#request-inspector) runs locally without a cloud account.

### Did the service find more correct amounts?

**EP39 follow-up · CPU evaluation · Summary only.** We recorded predictions on new synthetic examples before revealing the answer key. The same lab managed both steps. Several policies shared one stream of model responses.

The revised service kept every amount the baseline got right. Its entire score gain came from correctly declining questions with insufficient evidence. Under the study deadline, every correct reply from the revised service was a refusal. Timeouts counted as failures.

Some replies changed when we swapped the order of two rows without changing the question. The example below illustrates why an amount can appear in the record and still be wrong.

![Invented example. A tutor receives 45 and a printer receives 80. The correct payment to the tutor stays 45 when the rows swap.](row-order.svg)

**Try the check.** A system that always takes the first row gets the first layout right by accident. Swap the rows and it returns 80. Now give both parties the same amount. The number alone can no longer tell you whether the service chose the tutor. [EP41 will test that distinction](research-roadmap.md#ep41-source-identity).

### What changed the energy ratio?

**EP40 · Replay of earlier A100 and H100 measurements · Summary only.** We revisited the [same GPU study](#which-results-repeated) at different arrival rates. The CPU evaluation above used a different workload and supplies no new GPU measurements.

**Board joules per timely correct reply** = (board joules per offered request) ÷ (fraction of offers answered correctly and on time). The ratio is undefined when no answer qualifies.

| At this load | What mattered in the recorded service windows |
|---|---|
| Lighter traffic | More correct answers accounted for most of the improvement in the ratio. Board energy per offer fell too. |
| Heaviest tested traffic | Queueing pushed some correct answers past the deadline. Their energy still counted, which widened the gap between the services. |

The comparison covers the GPU during service. The audit examined recovery separately. A separate CPU timing test measured part of the monitoring overhead on a different machine. It cannot supply the missing host joules. These observations leave total energy savings and customer costs unresolved.

### Which results repeated?

**EP37 · A100 and H100 on RunPod · 23 December 2026 · Summary only**

We compared two ways of handling the same synthetic requests. One sent every eligible question to the model. The other used the model selectively. We kept the arrival schedule and deadline the same within each comparison.

| Question | What we observed on both boards |
|---|---|
| Did more useful answers arrive? | Under the heaviest tested load, selective model use delivered more correct replies by the deadline. The size of the improvement differed across runs. |
| Did the answers improve? | On the repeated question set, the selective approach answered more questions correctly overall. It also returned the same wrong numbers on both devices. |
| What changed the energy ratio? | In the repeated service windows, the selective approach used less GPU board energy **and** delivered more timely correct replies. Both changes lowered joules per useful answer. |

A missed deadline still consumes energy. We include that energy in the numerator and count only timely correct replies in the denominator. A drop in the ratio can therefore exceed the drop in electricity used during service.

**Limits.** Repeated questions test consistency. They give little evidence about unfamiliar tasks. The runs used serial serving, temperatures varied, and the board readings shared instrumentation. The service ratio excludes host energy and the separate recovery interval. These observations cannot establish a hardware ranking, whole-system savings or lower bills. Physical traces remain private.

[EP39 examines recurring answer errors](research-roadmap.md#ep39-who-received-the-payment) · [EP40 examines energy attribution](research-roadmap.md#ep40-accounting-for-energy)

### Who waits less?

**B300 and H200 · 23 December 2026 · Summary only.** In short bursts of synthetic requests, a service that sent every request to the model built up a queue. When simpler processing handled some requests, the ones that still went to the model spent less time waiting on both GPUs.

We matched requests that used the model in both runs. This matters because adding fast replies to an average can make the whole service look faster even if the people waiting for model answers see no improvement.

![Invented timing example. The same request waits 60 ms in one run and 10 ms in another. It takes 40 ms to process in both.](queue-wait.svg)

**Reading the example.** In the illustration, a reply arrives 50 ms sooner because processing starts 50 ms earlier. The calculation is arrival-to-reply time = queue wait + service time. The numbers are invented. [Regenerate the figure](../tools/draw_evidence.py) with `python -I tools/draw_evidence.py`.

The physical comparison used one board per GPU type and a service that handled one model request at a time. All requests met the deadline in these bursts. The experiments leave open how much sustained traffic the service can handle, whether it would prevent missed deadlines, and how much energy the whole system uses.

### When a shorter queue hides a mistake

**B300 and H200 · 23 December 2026 · Summary only.** On the B300, asking the model to take over unresolved requests helped on a familiar test set. On unfamiliar examples it introduced wrong answers without recovering any correct ones. In a separate H200 test, the model sometimes found the relevant statement but interpreted an increase as a decrease. A simpler program returned more correct answers than the version that also required model agreement.

These results come from small, authored workloads. Repeated runs reuse the same examples. Differences in answer quality, incomplete host energy measurements and inconsistent agreement between power readings preclude a savings claim. The [EP36 study](research-roadmap.md#ep36-finding-and-interpreting-evidence) explored when a simpler program could find the evidence itself.

### When does fallback help?

**H200 follow-up · Summary only.** Suppose a service can answer some requests using explicit rules. For everything else, should it return no answer or ask a model? On a fresh set of synthetic requests, asking the model recovered some correct answers. It also produced wrong numbers more often than it recovered correct ones. Every request met its deadline. The policies differed in quality and power measurements after replies did not consistently agree, so energy savings remain unverified.

A second comparison revealed a timing issue. We compared sending every request to the model with handling some requests by rule first. The requests that reached the model in both runs returned the same answers, but took longer in the second run. We tested one execution order. Request spacing and changes in hardware state could both affect timing. The [next experiment](research-roadmap.md#when-can-we-skip-a-model-call) needs to separate those effects.

**Try the decision with ten invented requests.** Each needs a number. The service initially leaves all ten unanswered. The counts below are illustrative and independent of the hardware study.

~~~mermaid
flowchart TD
    A["10 unanswered requests"] --> B["Ask the model"]
    B --> C["3 correct answers"]
    B --> D["2 wrong answers"]
    B --> E["5 still unanswered"]
    C --> F["0 loss units"]
    D --> G["2 × cost of a wrong answer"]
    E --> H["5 × cost of a missed answer"]
~~~

Give each missed answer a cost of one unit. The original service loses 10 units. With fallback, the loss is 5 + 2 × the cost of a wrong answer.

| Cost of one wrong answer | Loss with fallback | Better choice in this example |
|---|---|---|
| 1 unit | 7 units | Ask the model |
| 2.5 units | 10 units | Tie |
| 4 units | 13 units | Leave the requests unanswered |

The answers stayed the same across all three rows. Only the consequences changed. In a real evaluation, agree on those consequences before looking at the scores. Count a justified refusal separately from a missed answer. This example excludes compute costs and makes no estimate of customer savings.

### Does skipping a call free up the GPU?

Imagine a service that finishes a burst sooner after skipping some model calls. What happens during the time it frees up?

~~~mermaid
flowchart TD
    A["Same requests and deadlines"] --> B{"Did answer quality hold?"}
    B -->|No| C["Report the changed answers"]
    B -->|Yes| D{"What happened to the GPU?"}
    D --> E["Stayed idle"]
    D --> F["Served other requests"]
    D --> G["Worker stopped"]
    E --> H["Measure idle energy"]
    F --> I["Count additional correct, timely answers"]
    G --> J["Check billed time and next startup delay"]
~~~

**Illustrative example.** Two services each deliver 100 correct answers on time. One finishes in 8 seconds and the other in 5. If both keep a dedicated GPU for 10 seconds at the same fixed rate, the faster service frees 3 seconds for other work. Both pay for 10 seconds. To establish an energy difference, measure both over the full interval and account for work that moved to the CPU.

For a serverless test, follow the next burst too. A worker that shuts down sooner may take longer to serve the next request. Record that delay against the original deadline and check the billing record separately. If power readings are unavailable, report timing and leave energy unresolved.

[When can we skip a model call?](research-roadmap.md#when-can-we-skip-a-model-call) · [How to check board power](board-power-validation.md)

### Where did deadlines slip?

![Seven orange windows account for all 92 misses across seven runs. The H100 and final A100 runs show misses after earlier four-way success.](figures/inference-windows.svg)

**EP49 · Four GPU types, seven allocations.** Each tile covers 16 requests with a two-second deadline from scheduled arrival. Read left to right within a row. Blank space means the run ended. Across 105 serial windows there were no misses. Of 125 windows allowing four requests in flight, 118 also met every deadline. On H100, a second cluster of misses followed several successful bursts. A startup check alone would miss that recurrence.

<details>
<summary>Window order and missed requests by allocation</summary>

S and F mark serial and four-way windows with no misses. A number gives the late request count in a four-way window. Primers are excluded.

| Allocation | Service windows in order | Late requests |
|---|---|---:|
| EP45 · A100 | S 16 F S S F F S S F F S S F F S S F F S S F F S S F F S S F | 16 |
| EP45 · H100 | S 8 F S S F F S S F F S S F 12 S S F F S S F F S S F F S S | 20 |
| EP45 · H200 | S 16 F S S F F S S F F S S F F S S F F S S F F S S F F S S F F S S F F S | 16 |
| EP45 · RTX 5090 | S F F S S F F S S F F S S F F S S F F S S F F S S F F S S F F S S F F S S F F S S F F S S F F S | 0 |
| EP46 · A100 | S 16 F F S S F F F S S F F F S S F F F S S F F F S S F F F S F F S F F S F | 16 |
| EP47 · A100 | S 12 F F S S F F F S S F F F S S F F F S S F F F S S F F F S F F S F F S | 12 |
| EP48 · A100 | S F F F S S 12 F F S F F S F | 12 |

</details>

These runs differ in length, prompt wording and instrumentation. Timely answers can still be wrong. The RTX 5090 observation cannot establish a device ranking.

### Which requests benefited from skipping inference?

**EP87 · One A100, Qwen3-4B Q4_K_M · Summary only.** We sent the same 16 requests together in eight pairs of runs, reversing which policy ran first. Serial serving sent every request to the model. Selective serving answered some exact formats locally and checked model proposals against the source. Only a correct number delivered within two seconds counted. A referral for review earned no numeric credit, even when review was the right decision.

![Mean board power peaked at 188.4 W for serial and 192.7 W for selective serving. The selective curve fell earlier.](figures/burst-power.svg)

**Why can the higher peak still use less energy?** Power tells us how fast the board uses energy. Duration matters too. From 1.4 to 1.5 seconds after the burst began, serial serving averaged 176.6 W and selective serving averaged 89.5 W. Both curves then stayed above their starting level for a while. The paired energy comparison below uses the longer measurement window.

<details>
<summary>How to read and reproduce the power curves</summary>

We aligned each run to the service start marker. We integrated linearly interpolated power readings in consecutive 100 ms bins and divided each integral by its duration. Each point is the mean across the eight primary runs for that policy, rounded to 0.1 W and drawn at the bin midpoint. The shaded interval is the first second of service. Peaks are maxima of the averaged bins, so short spikes can disappear. These are board readings, with no correction for possible sensor lag.

~~~text
EP87 mean watts · 60 bins from −1 s to +5 s
Serial 67.6 67.7 67.7 67.7 67.7 67.7 67.6 67.6 67.6 67.6 67.8 75.1 108.7 123.6 151.7 162.2 176.0 186.5 188.4 168.0 175.5 183.8 171.7 169.0 176.6 132.4 98.8 88.5 87.8 87.8 87.5 87.4 87.3 87.3 87.2 87.2 87.3 87.2 87.2 87.1 87.1 86.7 81.9 76.8 70.8 68.6 68.3 68.2 68.1 68.2 68.1 68.2 68.1 68.1 68.0 68.0 68.0 68.0 68.0 68.0
Selective 67.6 67.6 67.6 67.6 67.6 67.7 67.7 67.7 67.6 67.6 67.9 72.3 102.8 122.4 137.5 137.5 170.2 188.1 192.7 173.0 163.3 141.1 116.3 103.3 89.5 87.4 87.3 87.2 87.1 87.2 87.1 87.1 87.0 86.9 86.8 86.9 86.9 86.1 84.5 82.0 75.9 69.6 68.2 68.0 68.0 68.0 68.0 68.0 68.0 67.9 67.9 67.9 67.9 67.9 67.9 67.8 67.9 67.9 67.9 67.9
~~~

</details>

![A100 board energy fell in all eight pairs, averaging 5.80% by counter and 6.78% by integrated power.](figures/a100-paired-energy.svg)

<details>
<summary>Read the eight paired reductions and execution order</summary>

Each point compares two runs of the same burst. Positive values mean selective serving used less board energy. The lines follow execution order across primary pairs, skipping two calibration pairs. They do not represent continuous power samples or successive model versions.

| Pair | Ran first | Energy counter | Integrated power |
|---|---|---:|---:|
| P1 | Serial | 5.691% | 7.952% |
| P2 | Selective | 5.781% | 5.330% |
| P3 | Selective | 6.179% | 7.505% |
| P4 | Serial | 7.039% | 8.680% |
| P5 | Selective | 5.353% | 4.842% |
| P6 | Serial | 4.776% | 6.938% |
| P7 | Serial | 4.540% | 5.364% |
| P8 | Selective | 7.015% | 7.653% |

</details>

![Serial delivered 24 timely correct numbers on controls and zero on reserved requests. Selective delivered 48 on controls and zero on reserved requests.](figures/coverage-by-group.svg)

Each group contained six answerable records and two that required review. Across eight repeats that gave 48 opportunities for a correct number in each group. Both policies deferred every reserved request. Neither returned a wrong number or missed a deadline. A fast referral can still leave the user's question unanswered.

| Across the eight primary pairs | Serial | Selective |
|---|---:|---:|
| Model calls out of 128 requests | 128 | 96 |
| Timely correct numbers | 24 | 48 |
| Sent for review | 104 | 80 |
| 95th percentile completion time, including reviews | 1,434 ms | 1,182 ms |

**What changed on the board?** Both readings were lower for selective serving in all eight pairs. For each pair we divided the difference by the serial reading, then averaged the percentages. The mean reduction was **5.80% by the energy counter and 6.78% by integrating sampled power**. The measurement ran from initialization through shutdown, including five seconds of recovery. It excludes the shared initial setup run, gaps between trials and host energy, including CPU work moved off the GPU.

Doubling the number of timely correct answers roughly halved the joules per answer. Total board energy fell much less. The two readings come from the same board and cannot independently establish electrical accuracy. Repeating 16 records on one machine cannot establish performance on new documents, lower whole-system energy or a smaller bill. We kept the original service as the reference.

**Did it repeat on RTX 5090?** In EP92 the model answered the startup check, but the runtime left no files in the expected CUDA driver cache directory. The comparison required a populated cache to reproduce the same starting state. It stopped before scoring either policy. The startup energy readings also disagreed beyond the study tolerance. The empty directory alone cannot tell us whether compilation occurred. This attempt gives no basis for ranking the GPUs.

The raw traces remain private. [Public claim ledger](#public-claim-ledger) · [How to check board power](board-power-validation.md)

### Can two readings agree for the wrong reason?

![RTX 5090 sampled energy minus counter energy was negative during service and positive in recovery in all 20 windows. The combined differences were much smaller.](figures/phase-offset.svg)

**EP92-R1 · RTX 5090 · Diagnostic only.** A separate follow-up to EP92 allowed an empty driver cache for diagnostics. For each of 20 service windows we subtracted the board counter from integrated power. The median difference was −106.05 J during inference and +101.37 J during recovery. Across the combined interval the median absolute difference was just 6.53 J. The opposing differences largely canceled.

<details>
<summary>Differences by window in joules</summary>

The combined interval includes the brief transition between service and recovery. Each column is rounded independently. No time shifts were applied.

| Window | Service | Recovery | Combined |
|---|---:|---:|---:|
| W1 | -128.82 | 128.61 | -0.06 |
| W2 | -108.12 | 115.38 | 7.50 |
| W3 | -130.97 | 134.34 | 3.47 |
| W4 | -76.53 | 82.97 | 6.54 |
| W5 | -95.50 | 89.68 | -5.72 |
| W6 | -130.18 | 118.18 | -11.79 |
| W7 | -107.21 | 101.35 | -5.64 |
| W8 | -133.58 | 140.81 | 7.36 |
| W9 | -128.89 | 131.68 | 3.07 |
| W10 | -77.74 | 92.60 | 15.10 |
| W11 | -104.88 | 113.51 | 8.87 |
| W12 | -104.73 | 98.09 | -6.53 |
| W13 | -79.55 | 90.11 | 10.79 |
| W14 | -139.98 | 143.25 | 3.43 |
| W15 | -104.37 | 101.40 | -2.80 |
| W16 | -91.83 | 84.82 | -6.86 |
| W17 | -126.34 | 123.07 | -2.99 |
| W18 | -79.54 | 79.18 | -0.17 |
| W19 | -87.17 | 93.68 | 6.65 |
| W20 | -111.53 | 99.42 | -11.83 |

</details>

Across the broader session, 43 of 48 lifecycle windows passed the meter checks. No pair met all conditions for an energy comparison. Neither reading supplies independent ground truth. An external reference with synchronized load changes would help test whether timing explains the pattern. **No RTX savings estimate follows.**

### Does agreement survive a closer look?

**EP96 · Replay of inference on four GPU types.** On the RTX 5090, the two readings disagreed in opposite directions during service and recovery in all 20 short windows. That pattern appeared in only 18 of 48 longer windows from an earlier RTX 5090 run.

![Opposite signs in all 20 short RTX windows and 18 of 48 longer RTX windows. The other four groups also varied.](figures/phase-cohorts.svg)

| Study and device | Median service (s) | Opposite signs | Windows |
|---|---:|---:|---:|
| EP92-R1 · RTX 5090 | 0.503 | 20 | 20 |
| EP45 · RTX 5090 | 8.002 | 18 | 48 |
| EP87 · A100 | 1.302 | 13 | 20 |
| EP45 · A100 | 8.005 | 14 | 30 |
| EP45 · H100 | 8.005 | 6 | 29 |
| EP45 · H200 | 8.005 | 8 | 36 |

For each phase we subtracted board counter energy from integrated power. We counted windows where one difference was positive and the other negative, regardless of size. A tiny difference counts as much as a large one. EP87 here includes calibration runs. The groups differ in workload, duration and device state. These counts cannot isolate a cause or rank GPUs.

### Can a passing total hide two failed checks?

**EP99-R1 · One RTX 5090 · Controlled memory fills.** To investigate the timing question, we replaced inference with repeated device memory writes. We also ran a control with no writes. The chart shows how often integrated power and the energy counter agreed for the load, the next five seconds and the combined interval.

![All six held-out 600 ms trials passed the combined check. None passed during the load or in the five seconds afterward.](figures/pulse-checks.svg)

| Load | During | Following 5 s | Combined | Trials |
|---|---:|---:|---:|---:|
| No writes (600 ms) | 9 | 12 | 12 | 12 |
| 100 ms | 0 | 5 | 10 | 12 |
| 600 ms | 0 | 0 | 11 | 12 |
| 4 s | 0 | 0 | 10 | 12 |
| 600 ms held out | 0 | 0 | 6 | 6 |

The last row is a subset of the 600 ms trials. A pass requires a positive counter change, no sampling gap over 50 ms and a difference within 5% of counter energy. In the first 600 ms trial, integrated power came in 147.96 J below the counter during the load and 146.59 J above it afterward. Adding the intervals hid most of the disagreement.

**What operators can use.** Check the exact interval behind a claim. A combined pass alone cannot tell you how much energy a short task used. Both readings came from the same board. We need synchronized independent power measurements to distinguish sensor delay from averaging or actual work after the load. This test establishes neither inference savings nor the accuracy of either channel.


### When did a model check help?

**EP107 · 26 December 2026 · One laptop CPU**

A document can ask for a number and still require someone to resolve a conflict first. We compared rules alone, the model alone, and a policy that released a number only when both agreed. Of 18 synthetic documents, eleven had a numerical answer. Seven required review. We scored the two groups separately.

![On 11 answerable documents, rules delivered 10 correct numbers on time. The model and the agreement policy each delivered five correct numbers late.](figures/answer-check.svg)

**What changed on the same documents?** Requiring agreement kept five of the ten correct answers from the rules and sent the other five to review. All five retained answers missed the deadline. The remaining document expressed a limit in words that the rules could not interpret. Both guarded approaches deferred it.

![On the seven documents that required review, rules and agreement each sent all seven to review. The model alone returned a number on six.](figures/review-check.svg)

**Why review matters.** In one case, a cancellation appeared in a different record from the approval it affected. A reader with only the shortened text missed that evidence. Reviewing a real conflict is a success. Sending an answerable request to a person adds work.

| Outcome across the same 18 documents | Rules | Model | Agreement |
|---|---:|---:|---:|
| Correct numbers on time | 10 | 0 | 0 |
| Correct numbers late | 0 | 5 | 5 |
| Wrong numbers on answerable cases | 0 | 5 | 0 |
| Answerable cases sent to review | 1 | 0 | 6 |
| Invalid outputs on answerable cases | 0 | 1 | 0 |
| Required reviews recognized | 7 | 1 | 7 |
| Numbers given despite a required review | 0 | 6 | 0 |
| Deadline misses across all decisions | 0 | 17 | 17 |

**Limits.** Rules read complete records. Qwen3-4B saw shortened inputs. Agreement required both to return the same number, so the model could reject a proposed answer but could never add one. The test measures that tradeoff on a narrow task. It cannot rank general reasoning ability. The same team designed the examples and rules. Each policy ran once per document on a Ryzen 3 5300U under WSL2. The five seconds include selection and verification through the local decision. Human review time, electricity and cost remain unmeasured.

[Check the figures](../tools/draw_evidence.py) with `python -I tools/draw_evidence.py --check`. The figures use the public counts above. Raw documents and traces remain private.

### What did model confirmation change?

**EP108–112 · Measured on a laptop CPU · Summary only.** The follow-up used 240 synthetic documents from 24 related families. We ran each twice, reversing the order of the methods on the second pass. These are 480 decisions per method, with repeated inputs. The table compares the two approaches that answer the question directly.

![A model veto moved 22 decisions from correct and on time to review. Unsafe outputs stayed at 20.](figures/confirmation.svg)

| Method | Decisions | Correct within 5 s | Review | Unsafe number | Model calls |
|---|---:|---:|---:|---:|---:|
| Rules | 480 | 300 | 160 | 20 | 0 |
| Rules with Qwen | 480 | 278 | 182 | 20 | 200 |

The rules interpreted equivalent numeric expressions consistently. On selected cases, a second method required Qwen3-4B to confirm a value the rules had already extracted. It could withhold a number but could never add one. **Eleven correct answers went to review in each pass.** Both methods correctly referred 120 decisions where review was required. Neither returned a correct number late. An unsafe number was wrong or supplied when review was required.

One document contained a notice that invalidated an earlier instruction. The shortened evidence left the notice out. Asking a second reader to check the same excerpt cannot recover a missing exception. **Withhold both methods from deployment.** Require evidence that the relevant record is complete or send the case to review. This comparison cannot establish how often exceptions occur in production, the cost of human review, or any energy savings.

### What happened without spare memory?

**EnergyPilot Gym · Synthetic recovery simulation · Summary only.** Every development scenario offered spare memory. Three held-out scenario families removed that option. We tested whether a worker could finish safely and on time after an interruption.

![The learned policy passed all 600 development scenarios, then 17 of 300 held-out scenarios. A repair rule passed the same 300 held-out scenarios.](figures/recovery-shift.svg)

| Recovery policy | Scenarios | Passed | Duplicate effect | Unfinished |
|---|---:|---:|---:|---:|
| Learned, development | 600 | 600 | 0 | 0 |
| Learned, held out | 300 | 17 | 100 | 183 |
| Repair rule, held out | 300 | 300 | 0 | 0 |

The learned policy defaulted to retrying in unfamiliar situations. When an acknowledgement went missing, retrying could apply a completed operation twice. In other cases it used up its retries before a worker became available. A shorter run could simply mean the agent gave up.

**Keep the repair rule as the benchmark.** Reserve new fault combinations for the next test and validate recovery with real processes before considering deployment. These scenarios reuse a few fault patterns. They supply no field failure rate or physical energy measurement.

**Model review remains experimental.** A read-only reviewer can examine claims against evidence from completed simulations. [See the evaluation plan](product-roadmap.md#when-should-the-system-ask-for-help). Independent calibration is pending.

[Rebuild both figures](../tools/draw_evidence.py) from the tables with `python -I tools/draw_evidence.py`. Regenerating the figures checks the summaries only. Source records remain private.

### What changed when we skipped model calls?

**EP106 · Laptop CPU · Summary only.** Five cases required a number. A sixth contained conflicting evidence and required review. Shortening the prompt and running the model on every case gave four correct numbers. Selective execution also gave four, but it traded one correct answer for another.

![Selective execution corrected A, brought B inside five seconds, withheld a correct answer on E and correctly deferred F. Cases C and D stayed correct and on time.](figures/selective-cases.svg)

| Across the same six cases | Full prompt | Shorter prompt | Selective execution |
|---|---:|---:|---:|
| Model calls | 6 | 6 | 2 |
| Correct numbers out of 5 | 2 | 4 | 4 |
| Correct numbers within 5 seconds | 0 | 2 | 4 |
| Wrong numbers released in the simulation | 2 | 2 | 0 |
| Invalid outputs | 2 | 0 | 0 |
| Required / unnecessary reviews | 0 / 0 | 0 / 0 | 1 / 1 |
| Total local wall time | 1,181.836 s | 30.937 s | 12.004 s |

**Why we held deployment.** In case E, the model applied a global limit correctly. The verifier could not validate that rule and sent the answer to review. In F, review was the right outcome. The four skipped calls consisted of three direct calculations and one referral before inference. None of the review decisions count as completed numeric answers.

Case B finished in 4.968 seconds with selective execution and 5.396 seconds with a shorter prompt alone. One observation per condition gives little confidence that the 32 ms margin would repeat.

The same team wrote and scored six synthetic packets, each with 41–58 records. We varied execution order across packets on one Ryzen 3 5300U under WSL2 using Qwen3-4B Q4_K_M. Timing ran from dispatch through the local decision for the deadline check. Wall totals include monitoring setup and drain, exclude shared model loading and warm-up, and stop before human review. We measured no GPU energy or financial savings. The next comparison needs independent cases and a model-free baseline.

### How much did shorter input help on a laptop?

**EP105 · CPU only · Summary only.** We asked Qwen3-4B the same 12 questions twice. With full records, six answers were correct and all were late. After input selection, four answers were correct within five seconds. Two more answers arrived on time but were wrong.

![Full input versus selected input. Total monitored time fell from 727.1 to 154.3 seconds. Correct on-time answers rose from zero to four out of twelve.](figures/cpu-deadline.svg)

| Across 12 calls per condition | Full packet | Selected input |
|---|---:|---:|
| Input tokens | 11,510 | 2,406 |
| Monitored wall time | 727.091 s | 154.280 s |
| Median completion | 57.34 s | 5.52 s |
| Correct within five seconds | 0 | 4 |
| Correct but late | 6 | 4 |
| Wrong or incomplete | 6 | 4 |

The 78.8% reduction compares the two wall-time totals. They include per-call monitoring setup and drain and exclude shared model loading, warm-up and disk writes. The five-second clock starts before input selection and ends when generation finishes. Both conditions ran the model on every question.

**One difficult case dominated the remaining time.** When the system could not safely narrow a packet, it passed the full text through. That single answer took about 95 seconds in both conditions. The reduced median still exceeded the deadline.

We alternated which condition ran first on a Ryzen 3 5300U under WSL2 with four CPU threads, Q4_K_M weights, greedy decoding and a reset cache. The 12 synthetic packets came from the same team that designed the selection rules. The rules relied on structured links between records. An unlinked correction could be lost. Before deployment we need independently written cases with missing or misleading links. This run measured neither energy nor cost.

### Did fewer expired readings mean better coverage?

**EP103 and EP104 · CPU inference with simulated sensor delays.** A reading counted only if both directions succeeded and the collector consumed the pair within 180 ms of submission. Skipped opportunities stayed in the denominator.

| Study | Fixed schedule | Alternative policy |
|---|---:|---:|
| EP103, adaptive backoff | 1,284 / 1,458 fresh | 300 / 1,479 fresh |
| EP104, revised backoff | 621 / 960 fresh | 615 / 960 fresh |

Compare within each row. EP103 used full windows. EP104 matched the duration within each pair. The revised policy rejected fewer expired pairs (152 versus 187), but it also skipped opportunities. Its longest gap fell from 7.10 to 4.02 seconds overall while gaps grew in three of four blocks. We kept fixed sampling as the reference. These tests add no physical GPU measurements.

### When does monitoring miss a reading?

**EP102-R1 · Qwen3-4B on one RTX 5090.** We scheduled a board power reading every 20 ms. Every 200 ms we also asked the driver for PCIe transmit and receive throughput. When the power sampler waited for both replies, it skipped the very next reading every time. A separate collector kept all scheduled readings in these six blocks.

![Six blocks of inference. Inline monitoring skipped four readings in each block. Separate collection skipped none.](figures/monitor-grid.svg)

| Block | Inline slots | Inline skipped | Separate slots | Separate skipped |
|---|---:|---:|---:|---:|
| 1 | 37 | 4 | 34 | 0 |
| 2 | 35 | 4 | 34 | 0 |
| 3 | 35 | 4 | 35 | 0 |
| 4 | 35 | 4 | 35 | 0 |
| 5 | 38 | 4 | 35 | 0 |
| 6 | 34 | 4 | 39 | 0 |

Each row starts at its own first scheduled read. Queries began on slots 1, 11, 21 and 31. The inline sampler skipped slots 2, 12, 22 and 32. Blank space means the window had ended. The grid covers the recorded schedule through the final tick. Window lengths varied with service time. Both collectors reported 24 valid query pairs out of 24 opportunities. The separate collector recorded acquisition times but omitted the time each result was consumed, so its freshness at use cannot be checked independently.

**Did inference improve?** Each mode ran the same 12 prompts three times per block in six counterbalanced blocks. That makes 648 requests across three modes. All met the five-second deadline. In each mode, 18 outputs were truncated and 18 returned a wrong total. Repeated prompts limit generalization.

| Monitoring | Timely correct | Longest gap between power reads | p95 completion | Requests/s |
|---|---:|---:|---:|---:|
| Disabled during service | 180/216 | Unavailable | 43.27 ms | 52.56 |
| Inline | 180/216 | 46.50 ms | 43.78 ms | 51.18 |
| Separate collector | 180/216 | 20.25 ms | 44.45 ms | 51.81 |

Throughput excludes the time to finish outstanding monitoring work. Median drain time was 0.32 ms with monitoring disabled, 9.05 ms inline and 12.45 ms with separate collection. The separate collector improved sampling coverage. These short runs establish neither faster inference nor energy savings. Repeated power values can still be stale.

#### Why did the sampler fall behind?

**EP100-R1 · Separate RTX 5090 diagnostic.** We timed the group of driver calls on every tenth tick while running controlled memory writes. We added each throughput query alone, then both together. Each row summarizes ten windows, with 5,950 scheduled readings per condition.

![A detailed read took 0.60 ms without PCIe throughput, about 21 ms with one direction and 41.28 ms with both. Only both together skipped slots.](figures/monitor-cost.svg)

| Calls in the sampling thread | Median group ms | Skips |
|---|---:|---:|
| Power only | 0.0026 | 0 |
| Detail without PCIe | 0.6027 | 0 |
| Detail + transmit | 20.9241 | 0 |
| Detail + receive | 20.9180 | 0 |
| Detail + both | 41.2789 | 600 |

Each duration is the median of the ten window medians. One direction ran past the next scheduled start, but the sampler caught up before a full slot was lost. With both directions, the largest start gap was 48.70 ms. A check for gaps above 50 ms alone would have missed all 600 skips.

**EP101-R1 · Follow-up memory test.** Inline collection skipped 240 of 2,380 readings. Both fixed and adaptive separate collectors skipped zero and retained all 240 pairs each. Adaptive backoff never activated. The simpler fixed collector remains a useful reference. Neither memory test measured inference throughput.


### Did the model add a verified answer?

![The structural check alone and the hybrid both returned four correct numbers. Only the check alone delivered those four on time.](figures/fallback-value.svg)

**EP93 · Local CPU · 20 synthetic challenge documents.** Twelve needed numbers and eight required review. We excluded all four familiar controls after finding one exact repeat from an earlier study. The machine-readable check already computed the answer before comparing it to Qwen3-4B. Requiring agreement could only narrow the set of accepted answers.

| Method | Model calls | Correct numbers | Within 2 s and correct | Wrong numbers | Reviews |
|---|---:|---:|---:|---:|---:|
| Original rules | 0 | 0 | 0 | 0 | 20 |
| Qwen alone | 20 | 6 | 0 | 6 | 8 |
| Check + Qwen | 20 | 4 | 0 | 0 | 16 |
| Check alone | 0 | 4 | 4 | 0 | 16 |

The hybrid spent 128.86 seconds on 20 fallback calls and recovered exactly the same four numbers as the check alone. Qwen alone found two additional correct answers and also emitted six wrong numbers. Both checked paths referred all eight mandatory reviews. The remaining question is whether a model can locate evidence the checker would otherwise miss.

Timings combine local model requests on a Ryzen 3 5300U and separate C timings. They exclude startup, communication between stages and human review. No energy was measured. These internally labeled cases do not establish production safety.

## What can you verify?

**Synthetic reasoning replay.** [One better answer](evaluation-methodology.md#the-cost-of-one-better-answer) derives two deadline boundaries and checks 61 arrival patterns against closed-form queue delays. Run `python -m unittest discover -s tests -p test_neighbors.py` for four checks. This adds zero hardware observations. Physical effects and cross-device rankings remain open.


### Which answers changed?

**23 December 2026 · H200 field note · Summary only.** The [earlier study](#ep25-fewer-model-calls) found that a service could make fewer model calls and still deliver more correct answers on time. In a follow-up, we asked where the improvement came from.

On a small synthetic workload run on an H200, both services met every deadline. For tasks with an explicit rule, simpler processing corrected some answers the model got wrong. For requests that both services sent to the model, the answers agreed, including a mistake. Agreement alone would have missed it.

**What to check in your own evaluation.** Match requests by identity and grade each answer independently. Count three things separately.

| Outcome | Question for the reviewer |
|---|---|
| Wrong → correct | Which tasks benefited from the change? |
| Correct → wrong | Did an improvement elsewhere hide a regression? |
| Wrong → wrong | What failure would survive either choice? |

The comparison above covers rule-checkable answers. Judgment-based cases await independent review. The services differed in correctness, and checks on energy readings after replies did not consistently pass. The underlying traces are private. We cannot establish energy or cost savings at equal quality.

[Try the synthetic example with equal scores](research-roadmap.md#inference-correctness-and-energy) · [Explore the next research question](research-roadmap.md#when-can-we-skip-a-model-call)

### EP25 Fewer model calls

**H200 field note · Summary only.** Can a service make fewer model calls, return more correct answers and use less energy? The [previous comparison](#when-the-median-hides-slow-requests) could answer only the first two questions. In EP25 we measured each service separately on the same requests.

| Question | What we observed | What remains open |
|---|---|---|
| Did users get better answers? | The service making fewer model calls returned more correct answers on time. | The inputs were new examples of familiar tasks. Performance on unfamiliar tasks remains unknown. |
| Was it faster? | Median latency fell, but the 95th percentile rose slightly. Both services met the deadline on every request. | Would the slowest requests still meet their deadlines under heavier traffic? |
| Did it save energy? | The GPU energy counter read lower for that service in both comparisons. | A gap in the power trace and disagreement between readings after replies prevented verification. Host energy was outside the measurement. |

**Why the distinction matters.** Joules per correct, timely answer can fall simply because more answers qualify. An operator also needs to know whether the whole system consumed less energy to serve the same workload. That question remains open.

The underlying traces are private. This summary supports no estimate of cost savings or recommendation to deploy. [See what EP26 will test](research-roadmap.md#ep26-evaluation-intelligence).

### When the median hides slow requests

**22 December 2026 · H200 field note · Summary only.** On a small set of structured tasks, a service that handled some requests without calling the model returned more correct answers on time and made fewer model calls. Its median latency fell sharply. The slowest replies still took about as long.

Did the remaining model calls pay a latency penalty? An initial comparison suggested they did. When we compared the same requests at similar intervals between sends, the direction varied across repeated runs. Even two runs of the same policy differed. We cannot attribute the timing change to the routing decision.

**Evidence limits.** The follow-up reused the same tasks. Only two rounds had confirmed receipt. We excluded an unconfirmed round. The policies shared a measurement window, so its energy total cannot tell us which policy used less. The traces remain private. No deployment recommendation or savings estimate follows.

#### Try the arithmetic

![Invented latencies in milliseconds. All ten A requests take 80 ms. Six B requests take 5 ms and four take 120 ms.](figures/latency-mix.svg)

These **invented numbers** illustrate the risk of using one summary statistic. Sort each row and average the fifth and sixth times. The median drops from 80 to 5 ms, yet four replies now miss the 100 ms deadline. The physical trial above had different timings and no such deadline misses in the confirmed rounds.

[Figure source](../tools/draw_evidence.py) · [Next comparison](research-roadmap.md#inference-correctness-and-energy)

### H200 service readiness and recovery

**22 December 2026 · Physical observation, summary only.** In one H200 trial, every completed reply passed the format check. Some contained the wrong answer. Other requests timed out or expired in the queue. A separate attempt stopped during warm-up before scored inference began. Its outcome tells us about startup reliability and supplies no comparison score.

The distinction matters for energy accounting. A service can look efficient if every well-formed reply earns credit. It can also look fast if the report drops requests that never finished. Keep all scheduled requests in the service report and count only correct, timely answers as useful work.

```mermaid
flowchart TD
    A["Scheduled request"] --> B{"Reply received?"}
    B -->|No| C["Record timeout or expiry"]
    B -->|Yes| D{"Correct and on time?"}
    D -->|No| E["Record error or missed deadline"]
    D -->|Yes| F["Count one useful answer"]
    C --> G["Keep the full energy window"]
    E --> G
    F --> G
```

**What the meter can tell us.** Two onboard readings broadly agreed on energy over longer windows. That agreement cannot establish the size of a brief spike or identify how much energy after a reply could be saved. The planned recovery comparison lacked a successful final reply in the required burst. No efficiency gain or hardware ranking follows.

The underlying traces are private. The [synthetic recovery example](research-roadmap.md#power-management-and-recovery) illustrates the timing question independently and does not reproduce this trial.

### Burst traffic and first-token deadlines

**18 December 2026 · Methods update.** Our scheduling investigation reached a physical first-token deadline miss during a serial control. The returned answer was correct and completed within its end-to-end deadline. Earlier work occupied nearly all the time available before dispatch. The run stopped before a complete energy measurement or a matched comparison. We cannot say whether batching would have recovered that request or saved energy.

The [public queue walkthrough](traffic.md#when-the-queue-spends-the-deadline) uses scripted events to explain the analysis. Its numbers are synthetic. The physical observation is a qualitative research update only. The underlying trace is private and the public demo cannot independently verify it.

The next question is whether a policy can help requests arriving together without delaying isolated ones. A useful comparison must record first-token misses even when p95 passes, match the offered work and preserve the same energy boundary across policies.

### Offered load

**Research question.** Does useful work per joule rise with offered load before deadlines begin to fail? Freeze quality and arrival patterns, then compare policies at each density using matched windows and held-out bursts. Include isolated requests. Report gross joules, qualified count, queue expirations and first-token and completion misses separately. If the ratio improves solely because more answers qualify, report that explicitly. A replay with relaxed deadlines tests sensitivity only.

### Evidence behind the draft

| Claim class | Inspectable source | Limit |
|---|---|---|
| Reproducible synthetic | [Reversal and changed service rule](../verification/README.md#challenge-a-claim) · [figure generator](../tools/draw_useful_work.py) | Scripted response times and power |
| Experimental implementation | [Reference](../verification/reference.py) · [expected reports](../verification/expected.json) | One narrow profile |
| Formal result | [Model, witnesses and gaps](../verification/MODEL.md) | Accounting implications only |
| Previously published physical summary | [Claim ledger](#public-claim-ledger) | Underlying recordings unavailable for public replay |
| Research question | [From applications to silicon](product-roadmap.md#decisions-the-roadmap-should-support) | No learned controller claim |

### Evidence status · 17 December 2026

The v0.5.0 example extends this dated baseline with a synthetic replay. Use this table for the distinction between replay, observation and proposed research.

| Evidence | What it supports |
|---|---|
| v0.5.0 CPU example | [Replay the 20% reversal](traffic.md#what-did-a-joule-buy) with the same observations under two deadlines. Both services are scripted. |
| CPU replay | [Three synthetic controls](../README.md#run-the-cpu-benchmark) test service deadlines, energy accounting and task repair in [v0.5.0](RELEASE-0.5.0.md). |
| Historical hardware summaries | The [dated ledger](#public-claim-ledger) describes scoped observations. Replaying the examples adds no physical trials. |
| Pending physical validation | Do the same quality and timing rules hold across accelerator backends under [scheduled traffic](traffic.md#scheduled-stepping)? |
| Withheld claims | Internal meter agreement alone establishes neither physical accuracy nor an accelerator ranking. |

### When to withhold a comparison

**Replay checks the record.** In the [serial fixture](../examples/traffic), five correct answers arrive late and one wrong answer is also late. Only three of nine qualify. Run `python -I tools/audit_traffic.py examples/traffic` to verify the service failure and the arithmetic independently.

**Count the whole window once.** The simulated board draws 10 W for 18 s. EnergyEval divides 180 J by three timely, correct answers to report **60 simulated JQA**. The 180 J includes unsuccessful attempts and 48 J during the final 4.8 s of idle time. Only a controlled test can show how much of that energy could be saved. With zero qualified answers, division by zero leaves JQA undefined.

**Check measurement and controls separately.** Even if every answer qualifies, a gap in required meter coverage can leave JQA unavailable. Keep the trace and scores for diagnosis. With a valid meter but unstable controls, report the individual windows and withhold the improvement claim.

Power polling can compete with request handling for CPU time. To test for interference, hold the workload, deadlines and measurement boundaries fixed. Use **A** for the baseline and **B** for the same configuration with only polling added. Randomize the order of repeated pairs across blocks.

| Pair | What to look for |
|---|---|
| A/A | How much latency moves when nothing is deliberately changed. |
| A/B | Whether latency shifts when polling is added second. A slower second run could also reflect drift. |
| B/A | Whether the shift follows polling when it comes first. Compare B against A in both orders. |

A shift comparable to A/A variation or one that follows position makes attribution uncertain. Neither unchanged repeats nor reversed order alone proves a cause. The [claim ledger](#public-claim-ledger) describes separate H200 phase and MI300X drafting studies. They answer different questions and cannot rank the two devices.

### Does monitoring change the score?

**Progress · 18 December 2026.** The [public CPU fixture](../examples/traffic) lets readers verify how deadlines affect qualification. The effect of monitoring on physical inference remains an open question. This entry adds no physical measurement to the public claim ledger.

**Synthetic example.** Four answers are correct, the first-token deadline is 500 ms inclusive, and all other requirements pass. Hold gross eligible energy at 100 J to isolate the denominator.

| Illustrative first-token times (ms) | Timely and correct | Gross J per qualified answer |
|---|---:|---:|
| 410, 450, 480, 499 | 4 of 4 | 100 / 4 = 25.00 |
| 410, 450, 480, 501 | 3 of 4 | 100 / 3 ≈ 33.33 |

A 2 ms change in one request raises the ratio by a third. The example does not establish why latency changed. Preserve the late verdict. If the comparison fails its prespecified controls, withhold the ranking even when the individual scores can be calculated.

| Research step | Status | Evidence needed to advance |
|---|---|---|
| Check request accounting | Runnable on CPU | [Replay the public fixture](#when-to-withhold-a-comparison) and inspect correct but late answers. |
| Separate timer wakeups from sensor access | Proposed | Compare a baseline, a thread waking on the same cadence without a sensor call, and a thread reading power. Repeat unchanged controls and vary execution order. |
| Recommend a monitoring configuration | Open | Reproduce the effect on an independent placement with comparable quality, deadlines, energy boundaries and measurement coverage. |

For the proposed test, keep energy endpoints common to all arms. Compare wake-only against baseline to estimate the cost of activating the thread. Compare polling against wake-only to estimate the additional effect of sensor access. Record scheduler waits, host dispatch and GPU stream timings. These clocks overlap, so adding their durations would double-count work. Report missing observations, order effects and stopped trials before interpreting an apparent improvement.

### Reading an overlap in a trace

Suppose a power query overlaps a token step and the inference thread records a voluntary context switch during that step. The monitor may have disturbed inference. The thread may also have been waiting already, giving the monitor time to run. Longer steps have more opportunity to overlap a periodic query. A switch count alone cannot distinguish these explanations.

| If the proposed experiment shows… | What to investigate next |
|---|---|
| Wake-only and polling both slow completion by similar amounts relative to baseline | Thread scheduling and coordination. Check wake times and host launch gaps. |
| Only real power queries consistently slow completion | The sensor call path. Preserve the same thread implementation and bookkeeping when comparing the two arms. |
| The direction changes with run order, or the difference resembles unchanged repeats | Repeat on another placement and withhold the recommendation. |

A late meter check **after** the last answer can invalidate measurement coverage. It cannot have delayed an answer already delivered. Keep the answer verdict and the meter verdict separate.

For a burst workload, report time from the first scheduled request to the last answer alongside the full energy window. The remaining service time counts toward gross energy. Its duration alone establishes neither GPU utilization nor recoverable savings.

**v0.4.0** · [Reproduce a synthetic ranking reversal](playbook/agents.md#cache-lab). A change in the number of timely answers can reverse a comparison based on gross energy. The 540 scenarios are arithmetic controls and add zero physical experiments to the inventory.

- **Public software.** [Run all three controls](../README.md#run-the-cpu-benchmark). The serial fixture above uses simulated power throughout.
- **Historical program.** The private archive spans RTX 3090, H200, B300 and MI300X work, including model startup, execution and failed measurements. The case studies below and the counted subset overlap in subject matter. Never add them together.
- **Audited selection.** The table counts records under one inclusion rule. It cannot supply program-wide counts of protocols, distinct physical boards, qualified answers, failed requests, calibrated measurements or independently replicated findings. A CPU replay adds no hardware observations.

For planned coverage, see the [Workload Atlas](research-roadmap.md#workload-atlas). Its scenarios add no observations to the counts below.

## Public claim ledger

**19 December 2026 · Synthetic check.** [Two equal-service windows](../verification/BOARD.md#when-does-stopping-at-the-final-reply-pick-the-wrong-winner) reverse order when energy after the last reply is included. Reproduce with `python -I verification/recovery.py`. Compare the [standalone cutoff sweep](horizon-sweep.md), which assumes qualification and uses different invented inputs. Neither example measures hardware.

Reviewed **14 December 2026** against the linked public sources. That date applies to the original rows. The cache lab entry is tied separately to the public v0.4.0 release. Public summaries retain their original scopes. This ledger covers the headline measurements, inventory counts and runnable example. Version numbers, protocol thresholds and illustrative numbers in tutorials are not measured outcomes.

The check column records the review of each linked historical source at [57db015](https://github.com/manishklach/ai-inference-energy-lab/tree/57db015ecb2296e548ec31d81a8f8c2a2e6de369). Observation dates remain unchanged. Reading a chart or summary cannot reverify the underlying recording. The [disclosure inventory](physical-review.md) still supplies no public physical replay. Independent physical replication would require new hardware observations. [Access requests](dataset-access.md) require separate review.

The original rows were checked against the public tree at 03ade24 on 20 December 2026. Later entries carry their own review dates. The last column describes what can be challenged today. No earlier result is superseded. For fixtures use `python -m unittest discover -s tests` and the linked examples. Confidence is limited to fixture behavior or the cited description.

Use `python -I tools/check_docs.py --registry` for the machine-readable ledger, including source digests, replay commands and explicitly unavailable replays. Identifiers name claims, never placements. The peer example extends the prior review. Review new evidence before regenerating the lock with `python -I tools/check_docs.py --refresh`. Never use refresh to approve new evidence classes.

| Claim and study | Public source and verification | Boundary and limit | Disclosure | Public check | Review outcome |
|---|---|---|---|---|---|
| `arm_timeline` · Guest activity | [Study](#when-did-the-model-go-quiet) · [Chart](figures/arm-timeline.svg) | One Arm guest, CPU time only | Chart and summary only | 27 Dec 2026 - checked stop totals | Scope checked, no public raw replay |
| `review_priority` · Linked approvals | [Simulation](#which-decision-should-get-a-second-look) · [Chart](figures/review-priority.svg) | 32 synthetic graphs, perfect review assumption | Chart and summary only | 27 Dec 2026 - allocation counts checked | Scope checked, no public raw replay |
| `meter_uncertainty` · Simulated switches | [Comparison](#when-should-a-lower-energy-reading-change-a-decision) · [Chart](figures/meter-uncertainty.svg) | Synthetic noisy meter comparisons | Chart and summary only | 27 Dec 2026 - totals checked | Scope checked, no public raw replay |
| `pilot_scoring` · Fireworks | [Pilot](#what-did-the-fireworks-pilot-learn) · [Chart](figures/fireworks-pilot.svg) | Synthetic teacher-forced scoring | Chart and summary only | 27 Dec 2026 - paired scores checked | Scope checked, no public raw replay |
| `prediction_transfer` · Held-out studies | [Transfer](#how-well-did-predictions-transfer) | Historical hardware observations | Summary only | 27 Dec 2026 - grouped replay checked | Scope checked, no public raw replay |
| `early_review` · Four-role agreement | [Replay](#when-would-skipping-review-lose-a-correction) · [Chart](figures/early-review.svg) | Two existing Graviton4 studies, fixed recorded inputs | Chart and summary only | 27 Dec 2026 - agreement counts checked | Scope checked, no public raw replay |
| `route_revision` · Revised routing decisions | [Study](#did-the-team-change-its-route) · [Chart](figures/route-revision.svg) | Three timed CPU runs with repeated synthetic cases | Chart and summary only | 27 Dec 2026 - paired outcomes checked | Scope checked, no public raw replay |
| `team_review` · Shared-model agreement | [Study](#when-all-seven-roles-agree) · [Chart](figures/team-review.svg) | Synthetic three-option decisions, one shared model | Chart and summary only | 27 Dec 2026 - paired labels and unanimity checked | Scope checked, no public raw replay |
| `arm_admissions` · Admission shifts | [Study](#who-gained-a-place-in-the-queue) · [Chart](figures/admission-tradeoff.svg) | Repeated synthetic dispatch on Arm, no LLM or power readings | Chart and summary only | 27 Dec 2026 - paired admissions and deferrals checked | Scope checked, no public raw replay |
| `first_receipt` · First token delivery | [Study](#who-waited-longer-for-the-first-token) · [Chart](figures/first-token-receipt.svg) | Shared CPU, repeated synthetic bursts, local coordinator | Chart and summary only | 27 Dec 2026 - matched counts and percentiles checked | Scope checked, no public raw replay |
| `prompt_reuse` · KV retention | [Study](#what-did-a-larger-cache-save) · [Chart](figures/prompt-reuse.svg) | Synthetic policy model, worker time only, no electrical observations | Chart and summary only | 27 Dec 2026 - token totals and decisions checked | Scope checked, no public raw replay |
| `context_limit` · Long prompts under a memory limit | [Study](#what-happens-when-the-cache-outgrows-memory) · [Chart](figures/context-limit.svg) | Tiny synthetic model, two trials per length, different timing limits | Chart and summary only | 27 Dec 2026 - completion counts and median times checked | Scope checked, no public raw replay |
| `planner_order` · Planner sensitivity | [Study](#did-the-model-help-the-planners) | Fixed simulations, scenario penalties and repeat cases | Summary only | 27 Dec 2026 - score differences checked | Scope checked, no public raw replay |
| `agent_wait` · CPU time and deadlines | [Study](#should-idle-agents-keep-checking-for-work) · [Chart](figures/agent-wait.svg) | Shared CPU, synthetic workloads, no electrical data | Chart and summary only | 27 Dec 2026 - matched means and deadlines checked | Scope checked, no public raw replay |
| `worker_time` · EP114 · CPU service | [Study](#where-did-the-time-go) · [Chart](figures/worker-time.svg) | Repeated inputs on a shared laptop, earlier implementation | Chart and summary only | 26 Dec 2026 - phase totals checked | Scope checked, no public raw replay |
| `worker_coverage` · EP114 · decision quality | [Study](#which-answers-did-the-checks-withhold) · [Chart](figures/worker-coverage.svg) | Synthetic documents, no field rate | Chart and summary only | 26 Dec 2026 - decision replay checked | Scope checked, no public raw replay |
| `package_windows` · EP114 · package readings | [Study](#what-did-the-laptop-meter-measure) · [Chart](figures/package-windows.svg) | Shared host, incomplete overlap, no savings attribution | Chart and summary only | 26 Dec 2026 - meter and alignment totals checked | Scope checked, no public raw replay |
| `confirmation` · EP108–112 · paired CPU comparison | [Study](#what-did-model-confirmation-change) · [Chart](figures/confirmation.svg) | Two orders of 240 related synthetic documents, no energy or cost claim | Chart and summary only | 26 Dec 2026 - paired counts checked | Scope checked, no public raw replay |
| `recovery_shift` · Gym recovery | [Study](#what-happened-without-spare-memory) · [Chart](figures/recovery-shift.svg) | Three held-out synthetic families, no physical recovery claim | Chart and summary only | 26 Dec 2026 - scenario totals checked | Scope checked, no public raw replay |
| `decision_checks` · EP107 · 18 synthetic decisions | [Study](#when-did-a-model-check-help) · [Answers](figures/answer-check.svg) · [Review](figures/review-check.svg) | One CPU, unequal input access, no energy or cost claim | Chart and summary only | 26 Dec 2026 - outcome counts checked | Scope checked, no public raw replay |
| `selective_cases` · EP106 · six paired cases | [Study](#what-changed-when-we-skipped-model-calls) · [Chart](figures/selective-cases.svg) | Synthetic CPU decisions, human review time excluded | Chart and summary only | 26 Dec 2026 - case outcomes checked | Scope checked, no public raw replay |
| `cpu_deadline` · EP105 · 12 paired questions | [Study](#how-much-did-shorter-input-help-on-a-laptop) · [Chart](figures/cpu-deadline.svg) | Synthetic packets on one laptop CPU, no energy claim | Chart and summary only | 26 Dec 2026 - paired totals checked | Scope checked, no public raw replay |
| `cpu_freshness` · EP103 and EP104 | [Study](#did-fewer-expired-readings-mean-better-coverage) | CPU inference with injected delays, no physical readings | Summary only | 26 Dec 2026 - coverage checked | Scope checked, no public raw replay |
| `monitor_timing` · EP100-R1 to EP102-R1 · RTX 5090 diagnostics and 648 inference requests | [Study](#when-does-monitoring-miss-a-reading) · [Timing](figures/monitor-cost.svg) · [Coverage](figures/monitor-grid.svg) | Separate allocations, 12 repeated prompts, no speed or energy claim | Chart and summary only | 26 Dec 2026 - aggregate checks | Scope checked, no public raw replay |
| `phase_cohorts` · EP96 · Opposing signs across six groups | [Window counts](#does-agreement-survive-a-closer-look) · [Chart](figures/phase-cohorts.svg) | Descriptive replay only | Chart and summary only | 26 Dec 2026 - aggregate counts | Scope checked, no public raw replay |
| `pulse_checks` · EP99-R1 · 48 diagnostics on RTX 5090 | [Meter checks](#can-a-passing-total-hide-two-failed-checks) · [Chart](figures/pulse-checks.svg) | No inference or external reference | Chart and summary only | 26 Dec 2026 - aggregate checks | Scope checked, no public raw replay |
| `window_map` · EP49 · 92 misses in seven of 230 windows | [Chart and data](#where-did-deadlines-slip) | Different allocations and prompts | Chart and summary only | 26 Dec 2026 - aggregate results | Scope checked, no public raw replay |
| `phase_offset` · EP92-R1 · Opposing differences in 20 windows | [Chart and data](#can-two-readings-agree-for-the-wrong-reason) | No eligible energy pair | Chart and summary only | 26 Dec 2026 - aggregate results | Scope checked, no public raw replay |
| `fallback_value` · EP93 · Four correct with or without fallback | [Chart and data](#did-the-model-add-a-verified-answer) | Synthetic CPU challenge only | Chart and summary only | 26 Dec 2026 - aggregate results | Scope checked, no public raw replay |
| `burst_power` · A100 EP87 · Peak mean bins of 188.4 and 192.7 W | [Power curve](figures/burst-power.svg) · [Aggregate bins](#which-requests-benefited-from-skipping-inference) | Same eight paired bursts. Partial window only. | Chart and summary only | 26 Dec 2026 - aggregate bins | Scope checked, no public raw replay |
| `dispatch_outcomes` · A100 EP52 · 128 versus 100 timely correct answers | [Dispatch chart](figures/dispatch-outcomes.svg) · [Study](research-roadmap.md#can-one-successful-burst-establish-readiness) | Shared run history, no deployment inference | Chart and summary only | 26 Dec 2026 - existing public table | Scope checked, no public raw replay |
| `burst_coverage` · A100 EP87 · 8 repeats, 6 numeric targets per group per repeat. Serial and selective timely counts on controls 24 and 48, reserved 0 and 0. Mean board reductions 5.80% and 6.78%. | [Study](#which-requests-benefited-from-skipping-inference) · [Energy by pair](figures/a100-paired-energy.svg) · [Group comparison](figures/coverage-by-group.svg) | Same cases, one board, no host energy. RTX 5090 EP92 stopped before scoring. | Chart and summary only | 26 Dec 2026 - public text and chart only | Scope checked, no public raw replay |
| `cache` · v0.4.0 synthetic cache lab · three slots qualify 3/4 with retention and 4/4 with rebuild. Four slots qualify 4/4 for both | [Walkthrough](playbook/agents.md#cache-lab) and [tests](../tests/test_memory.py) | Correctness assumed. Costs and slots are illustrative. No hardware or production ranking. | Public simulation | 17 Dec 2026 - CPU replay | Public fixture, CPU testable |
| `burst` · CPU burst fixture · 3 of 9 qualify, 5 late only, 1 wrong and late. 180 / 3 = 60 simulated J per qualified answer | [Replay inputs](../examples/traffic) and [independent checker](../tools/audit_traffic.py) | One simulated window including 48 J of idle tail. Service fails even when replay passes. | Public synthetic files | 17 Dec 2026 - CPU replay | Public fixture, CPU testable |
| `protocol` · Scheduled RTX protocols · 500 ms first token, 1,000 ms completion, nine 18 s windows, 10% internal agreement gate. Optional 4 s guard outside scoring. | [Frozen plan](rtx-public-01.md) and [guard](rtx-public-03.md). Inspect the rules and code. | Design constants only. The guard cannot rescue a failed window. | Public protocols only | 17 Dec 2026 - public text only | Scope checked, no public raw replay |
| `inventory` · Inventory · 6 leases, 3 GPU types, 2 checkpoints, 7 workload labels, 100 request rows and 72 CPU trials | [Snapshot and counting rules](#counting-the-research-subset). Recount requires the inventory. | Selected records only. A lease can reuse hardware. CPU trials share a host. | Summary only | 17 Dec 2026 - public text only | Scope checked, no public raw replay |
| `windows` · Inventory · 70 windows. 6 pass, 56 fail, 8 warmups. Energy separately 37 consistent, 25 invalid, 8 unavailable | [Two classifications](#counting-the-research-subset). Both sum to 70. | Two classifications of the same rows. No inference about their joint distribution. | Summary only | 17 Dec 2026 - public text only | Scope checked, no public raw replay |
| `traffic` · RTX 3090 traffic · 291.9, 318.4 and 296.4 board J per completed answer for back-to-back, spaced and burst traffic. Spacing adds 9.1%. Burst followers wait 612 ms median to first token. | [Published chart and description](../README.md#findings-from-gpu-inference-lab). Check the rounded contrast as 100 × (318.4 / 291.9 − 1). | Three 18 s windows per schedule on one board, nine requests each, 128 output tokens each. Idle included. No qualification or independent accuracy claim. | Chart and summary only | 17 Dec 2026 - public text only | Scope checked, no public raw replay |
| `draft` · MI300X drafting · 0/12 exact by default, 12/12 with serial checks, 512 tokens each. Close choices at code position 205 and prose 133. | [Token comparison](../README.md#findings-from-gpu-inference-lab). Raw token replay unavailable publicly. | Two prompts with repeated CPU and GPU drafting. Exactness is relative to target-only output. | Summary only | 17 Dec 2026 - public text only | Scope checked, no public raw replay |
| `throughput` · MI300X code · 222.1 target-only, 151.7 GPU drafting, 97.6 serial verification, in tokens/s | [Throughput chart](../README.md#findings-from-gpu-inference-lab). Public comparison of medians only. | Three instrumented runs on the code prompt. No energy or cross-model ranking. | Chart and summary only | 17 Dec 2026 - public text only | Scope checked, no public raw replay |
| `answer_mix` · CPU · More justified refusals raised the score while correct amounts stayed constant. | [Answer mix](#did-the-service-find-more-correct-amounts) | Internally blinded synthetic cases with shared model responses. Illustration uses invented values. | Summary only | 23 Dec 2026 - public text only | Scope checked, no public raw replay |
| `energy_accounting` · A100 and H100 · Correctness and deadline misses both influenced service joules per timely correct reply. | [Energy accounting](#what-changed-the-energy-ratio) | Reanalysis of the same board observations. No new GPU runs or host energy. | Summary only | 23 Dec 2026 - public text only | Scope checked, no public raw replay |
| `selective_service` · A100 and H100 · Selective model use improved timely correctness under load and lowered service board joules per timely correct reply on repeated inputs. | [Matched observations](#which-results-repeated) | Synthetic serial workload. No device ranking or whole-system savings claim. | Summary only | 23 Dec 2026 - public text only | Scope checked, no public raw replay |
| `queue_wait` · B300 and H200 · Shared model requests waited less in short bursts. | [Matched requests](#who-waits-less) | Serial service on synthetic workloads. No capacity or hardware ranking. Timing illustration is synthetic. | Summary only | 23 Dec 2026 - public text only | Scope checked, no public raw replay |
| `fallback_limits` · B300 and H200 · Model assistance introduced errors on unfamiliar inputs or suppressed correct answers. | [Limits of model assistance](#when-a-shorter-queue-hides-a-mistake) | Separate authored challenges. No general accuracy or savings estimate. | Summary only | 23 Dec 2026 - public text only | Scope checked, no public raw replay |
| `matched_answers` · H200 · Some rule-based answers improved while a shared error remained. | [Matched answers](#which-answers-changed) | Small synthetic workload on physical hardware. Judgment cases excluded from this observation. No equal-quality energy result. | Summary only | 23 Dec 2026 - public text only | Scope checked, no public raw replay |
| `ep25` · H200 · Fewer calls and more correct, timely answers on familiar tasks. | [EP25 field note](#ep25-fewer-model-calls) | Separate service windows. Incomplete meter coverage and no host energy. No verified savings. | Summary only | 22 Dec 2026 - public text only | Scope checked, no public raw replay |
| `latency_mix` · H200 · A lower median obscured variation in the remaining model calls. | [Latency field note](#when-the-median-hides-slow-requests) | Small repeated workload, incomplete follow-up, no energy ranking. The chart is synthetic. | Summary only | 22 Dec 2026 - public text only | Scope checked, no public raw replay |
| `readiness` · H200 · Valid format did not guarantee correct answers. | [Service readiness and recovery](#h200-service-readiness-and-recovery) | One serving trial and a separate startup failure. No matched recovery result or savings estimate. | Summary only | 22 Dec 2026 - public text only | Scope checked, no public raw replay |
| `phase` · H200 · full prompt above one fixed-depth step, variable host preparation time, incomplete earlier comparison | [Phase](#phase-boundaries), [host](#memory-placement) and [coverage](#an-incomplete-comparison) summaries. No public raw replay. | Different operations and studies. No complete-answer or host-energy comparison. | Summary only | 17 Dec 2026 - public text only | Scope checked, no public raw replay |
| `scheduled` · Synthetic scheduled control, 2/4, 20 simulated board J, 10 JQA | [Events and independent checks](traffic.md#scheduled-stepping) | One scripted queue | Public simulation | 17 Dec 2026 - local CPU replay | Public fixture, CPU testable |
| `repair` · Synthetic repair, 8 whole-task JQT including 5 board J | [Data card and verifier](../examples/coding) | One constructed task | Public simulation | 17 Dec 2026 - local CPU replay | Public fixture, CPU testable |
| `paired` · A rescued answer coincides with two losses | [v1 fixture](../verification/paired.py), [method](evaluation-methodology.md#should-we-spend-longer-on-one-answer), [viewer](../verification/inspector.html) | Nine scripted offers per arm, failed candidate meter | Public synthetic files | Exact replay | WITHHOLD |
| `lifecycle` · Matched horizon reverses the apparent ranking | [Calculation](playbook/accelerators.md#one-million-requests), [boundaries](silicon-intelligence.md#from-a-power-spike-to-a-testable-cause), [code](../verification/decision.py) | Synthetic node, no component measurement or bill | Public simulation | Exact replay | DESCRIPTIVE |
| `owned` · 9/9 at 400 ms and 0/9 at 399 ms | [Plan](../verification/owned.json), [driver](../energybench/traffic.py), [collector](../tools/collect_owned.py), [reader](../verification/owned.py), [board](../verification/board.py), [native](../verification/cpp/owned.cpp), [suite](../tools/robust.py) and [parser](../verification/robust.py) | Scripted times and energy, no physical evidence | Public simulation | CPU challenge | DESCRIPTIVE |
| `peer` · Both qualify, peer waits 75 ms more and gross drops 1 J | [Join](../verification/decision.py) and [tests](../tests/test_decision.py) | Synthetic, within the 2.3 J sham envelope. No invoice | Public simulation | CPU example | WITHHOLD |

### Reading a protocol

A protocol specifies what to test. An execution record shows what ran. Internal replay checks saved observations, while measurement eligibility depends on coverage and the declared boundary. Even eligible observations can give an inconclusive comparison. Distribution permission is a separate decision. Public replay requires accessible inputs, a trusted pin and a verifier. Repeating the experiment requires new observations.

- **Scheduled traffic.** [Free-form and conditional prompts](rtx-public-01.md) use different tasks. The [delayed-reading diagnostic](rtx-public-03.md) cannot extend a scored window. [Public evidence status](physical-review.md) describes access only. The older traffic chart above cannot validate any of these protocols.
- **Measurement and execution.** [Sensor discovery](gpu-dvfs-observatory.md) can report available operating states. [Kernel replay](kernel.md) uses synthetic events. Neither supplies physical phase energy, measured memory traffic or a causal explanation. A phase comparison needs explicit boundaries, adequate resolution and observer controls.
- **Next measurement priority.** [Board reference](board-power-validation.md) is an unfunded proposal. Compare an independent electrical reference with both GPU signals on the same interval before using small differences to select a policy.

### Agent tasks

Can a tool-using service deliver a correct result on time after waiting or resuming? Review the [agent trace requirements](publications/agent-trace-benchmarks.md) alongside the [evaluation principles](evaluation-principles.md). A plausible final answer can hide an omitted lookup. A valid tool sequence can still miss a deadline. Preserve the requested action, returned value, failures, waits and final outcome separately. Check whether the prompt gives away the answer before interpreting success as useful reasoning.

Public coverage is methodological. The traffic fixture does not replay an agent. A GPU window cannot account for external tools or host energy, and visible actions do not reveal hidden reasoning.

## Counting the research subset

**Historical scoped snapshot.** See the [dataset access policy](dataset-access.md) for review requirements.

Historical aggregate from 13 December 2026. Counts cover only the reviewed selection. Repeated samples and separate rentals do not establish independent hardware replication.

| Unit | Included | Interpretation |
|---|---:|---|
| Experiment IDs / separate GPU leases | 6 / 6 | RTX 3090, H200 and MI300X. A later lease may reuse a board. Other research including B300 falls outside this selection |
| Model IDs / workload labels | 2 / 7 | Qwen3-0.6B and Nemotron 3 Nano 4B. Labels distinguish burst, open, serial, staggered, smoke, padded sum and a 64-request workload |
| Window verdicts | 70 | 6 pass, 56 fail, 8 matching warmups. A failed window is neither a failed allocation nor a count of incorrect answers |
| Energy status of the same 70 | 37 consistent, 25 invalid, 8 unavailable | Internal meter checks do not establish calibration or task qualification |
| Request rows | 100 | One separate experiment. Do not add windows to request counts |
| Companion CPU trials | 72 | Six blocks of twelve processes on one EC2 host, outside the GPU totals |

The underlying records are restricted. This summary supports public discussion, but an independent recount would require separate [access review](dataset-access.md).



## Five research findings

[Scheduling and token comparison charts](../README.md#findings-from-gpu-inference-lab) accompany the first two rows. Each source below is a restricted historical study. The public links explain the method or reproduce a **different synthetic control**. None reconstructs the original physical run.

| Source series | Unit and scope | What an external reviewer can check |
|---|---|---|
| RTX 3090 traffic | One board, three windows per schedule, Qwen3-0.6B, 128 output tokens per answer | Arrival and idle accounting on a different, synthetic workload. Historical denominator is completed answers. |
| MI300X speculation | Qwen2.5-7B target and 0.5B drafter, two prompts, 12 patched answers | The published comparison and its limits. Repeated answers do not expand prompt coverage. |
| H200 ENERGY-07 | One placement, Qwen operations in both orders | The distinction between a full prefill and a fixed-depth step. No independent sensor reference. |
| H200 host preparation | Matched thread configurations in the host-buffer series | The separate roles of initialization and transfer. The comparison leaves CPU and system energy unresolved. |
| H200 ENERGY-06 | Incomplete crossover | Why a missing order prevents comparison. A passing early window cannot fill the gap. |

The summaries for the H200 series do not enumerate independent replicate counts, and the host series does not identify a model revision here. Leave those fields unknown. The inventory above cannot supply it. These five cases are selected illustrations, not a census or a validation set.

### Traffic and queues

Would spacing identical work cost less? In the [RTX 3090 traffic series](../README.md#findings-from-gpu-inference-lab), three 18-second windows per schedule included the idle tail. Spacing increased median board joules per completed answer by 9.1% over back-to-back work. Burst followers waited a median 612 ms to first token. Compare nine requests within each window, then compare windows. One board cannot establish a fleet policy. [Replay the schedules](traffic.md) with simulated work.

Idle time and operating-state changes can both shift gross totals. Repeat randomized schedule pairs at matched starting states on independent boards before attributing the difference.

### Token equivalence

Does parallel verification preserve greedy decoding? In the [MI300X code and prose series](../README.md#findings-from-gpu-inference-lab), closely ranked alternatives changed order. Checking positions serially restored all target tokens on those prompts. Repeating two prompts tests repeatability, not broad model quality. A [prefix cache](publications/prefix-caching.md) needs its own exactness test against an uncached control including finish reasons. Prime separately. Compare serial and parallel verification on held-out prompts with fixed precision to separate numerical sensitivity from prompt selection.

### Phase boundaries

**ENERGY-07.** Can we isolate prompt and decode work? On one H200, repeated Qwen prefills processed the entire prompt. Each repeated decode rewrote the same next cache position. Separate gross board-counter windows and sampled-power checks covered ordinary and instrumented runs in both orders. The prompt required more board joules per operation than a single step. Report the two denominators separately. A growing context changes the work, and board sensors share a measurement domain. This descriptive comparison supplies neither whole-system energy nor independent calibration. Test growing cache depth separately from repeated fixed-depth steps. [Board measurement guide](publications/board-energy.md).

### Memory placement

**H200 host-buffer series.** Does a restore benchmark measure only the link? Changing initialization threads reduced preparation time in matched comparisons that restored the serving thread setting. The board-energy result remained inconclusive. Measure first touch, reuse and transfer separately, including CPU costs where available. The [public cache implementation](../prefix_cache.py) shows how even an exact hit can require a copy. Timing alone cannot apportion traffic among HBM, L2 and SRAM. [Memory evidence](publications/memory-boundaries.md) · [Storage path](publications/storage-to-silicon.md).

### An incomplete comparison

**ENERGY-06.** Could we estimate instrumentation overhead after a diagnostic stall? A gap during quiet admission left a prefill arm unpaired. The power stream alone could not establish operating-state coverage. The archive retains the failed admission, partial windows, raw call timings and signed receipts. Offline analysis can reconstruct the stop but cannot establish its hardware cause. ENERGY-07 used a separate prospective protocol with shorter arms and separate monitoring. Completion does not isolate which change mattered. The original verdict stays **incomplete**. Vary only monitoring in a matched repeat to separate observer stalls from changes in arm duration. [Run the synthetic failure audit](gpu-failure-intelligence.md) to see why unknown energy must remain unknown.

## Methods review, December 2026

The [CPU example](platform.md) checks a synthetic telemetry capture, including clock continuity. The coverage checker includes a cross-boot rejection test. The [memory](publications/memory-boundaries.md) and [prediction](publications/prediction-boundaries.md) exercises show why traffic and generalization can remain unidentified. Neither establishes measured savings. For previously released findings see the [public summaries](../README.md#findings-from-gpu-inference-lab).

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

## Reading a measurement

A short burst at higher power can finish sooner. For illustration, 200 W for 1 s and 100 W for 2 s each use 200 J. Compare the rest of the same arrival window, including idle time and failures, before calling either burst wasteful. If two services also generate the same token count but only one returns correct answers on time, equal joules per token hide a service failure. With no qualified answers, joules per qualified answer is undefined.

| Evidence | A defensible reading |
|---|---|
| Simulation | Change an assumption in the [cache lab](playbook/agents.md#cache-lab) and reproduce the arithmetic. The energy inputs are illustrative. |
| Device sensor | Board counters and integrated power samples can disagree. Compare coverage and time boundaries before interpreting a difference. Shared hardware can create shared error. |
| Hardware activity counter | A supported cache or memory event describes activity within its documented scope. Allocation size cannot establish bytes moved. |
| Controlled comparison | Repeat in both orders and include identical controls. If the control moves as much as the proposed improvement, withhold the recommendation. |
| Direct electrical measurement | An independent reference must cover the same power inputs and time span with documented uncertainty. [BOARD-REF-01](board-power-validation.md) demonstrates the method with synthetic signals. |
| Unsupported attribution | A kernel overlapping a power sample does not establish its share of board energy. [See the timeline](kernel.md#reading-a-cuda-timeline). |

## Which examples answer each question?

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

### Documentation freshness checklist

- Match the README version, release notes and runnable commands to the release tag. Preserve earlier snapshot dates and counting rules.
- Follow each changed claim to a public source. Mark whether a reader can replay the evidence, inspect a summary or only review a proposed method.
- Check that the roadmap and Playbook agree about what is implemented, simulated, proposed or blocked. Recheck every changed figure caption and alternative description.
- Run `python -I tools/draw_execution.py` twice from the repository root. The editable [CUDA timeline](cuda-timeline.svg) and [serving layouts](serving-layouts.svg) use hand-specified geometry and no measurement inputs. Review the rendered labels and confirm a second run leaves identical bytes.
- Stage new documents locally before running `python -I tools/check_docs.py`. Check external references separately. Inspect every proposed file, including SVG metadata, for disclosure risk before making a branch visible.

### Publication review

Classify each submission as a method, progress update, approved finding, limitation or open-source example. For a finding, require a scoped claim and reproducible analysis, complete evidence, a confidentiality and IP review, dataset and provider permission, and explicit owner approval for the exact text. Keep restricted material out of public diffs and discussions. A new measurement or changed claim reopens review.

## Independent review checklist

Use a fresh checkout and record the commit with `git rev-parse HEAD`. From the repository root, after installation, run the following with an unused output path.

~~~sh
python -I tools/demo.py reviewer-trial
python -I tools/audit_traffic.py reviewer-trial
python -I tools/audit_failure.py
~~~

| Review question | Evidence to inspect | Limit |
|---|---|---|
| Did useful work finish on time? | Compare all nine scheduled requests to the token and latency verdicts. Three qualify. | Exact arithmetic is a narrow oracle. |
| Is energy counted once? | Divide 180 simulated joules by three qualified answers. The 48 simulated tail joules are included. | Neither a physical GPU reading nor whole-system energy. |
| Would editing a trace be detected? | The demo mutates a temporary copy and exercises rejection. Keep the original digest separately. | A digest cannot identify who operated the instrument. |
| Would this justify a deployment change? | Require paired runs, declared boundaries and uncertainty. Check whether changing meter or aggregation changes the recommendation. | A passing replay alone cannot establish an improvement. |

The [traffic guide](traffic.md) explains the files and replay options. [The roadmap](product-roadmap.md) separates available tooling from prospective work. For physical claims, review sensor coverage, independent calibration and repeatability separately. Ask for the relevant evidence scope and access terms before relying on a private observation.

## Service evidence when meters disagree

The [paired synthetic meter example](evaluation-methodology.md#when-meters-disagree) demonstrates a reproducible failure of averaging signed discrepancies. Neither sample meets its illustrative screen. Service traces can still establish answer acceptance and visible latency. No physical device, energy savings or product ranking is claimed by this example. Existing board findings retain their original scope and disclosure status.

![Current and planned hardware evidence](hardware-evidence.svg)

A future physical release needs approved source data, a pinned workload, actual sensor boundaries, separate error and overhead controls, and a verifier that rejects changed inputs. [Follow the proposed cross-platform protocol](research-roadmap.md#amd-instinct-replication).

## Measurement qualification and AMD cross-vendor readiness

**Public methods update · 21 December 2026.** This is a research plan and disclosure boundary, **not a verified physical energy-saving result**. See the [claim ledger](research-progress.md#public-claim-ledger) for published evidence. Private traces, proprietary datasets, provider receipts, and unpublished experiment outcomes are not included.

### Measurement before optimization

We are investigating how reliably energy observations reflect useful work. An apparent reduction needs to survive checks on measurement quality, service performance and repeatability. The [public examples](evaluation-methodology.md#when-meters-disagree) explain why uncertainty can prevent a recommendation.

### AMD readiness

Cross-platform comparison remains an open research question. [Replication interests](research-roadmap.md#amd-instinct-replication) · [Research collaboration](dataset-access.md)
