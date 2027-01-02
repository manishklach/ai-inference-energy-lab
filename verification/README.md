# EnergyEval verification kit

## Inspect a stream

Open [stream.html](stream.html) locally. No model, installation or network connection is needed. This separate teaching fixture adds a field identity check to the numeric comparison. It does not change the [published contract](SPEC.md) or its pinned cases.

Each of two 100 ms windows serves the same three requests. All start at time zero. A bar begins at the first complete token and ends at the final token. A reply qualifies only if both times meet their inclusive limits **and** both depot and count match. The denominator counts replies. The numerator includes all board joules in the window.

| Change one condition from reset | A | B |
|---|---:|---:|
| First token by 30 ms, finish by 100 ms | 12 J / 3 = 4.00 | 10 J / 2 = 5.00 |
| Correct B’s depot, keep the clocks fixed | 4.00 | 10 J / 3 ≈ 3.33 |
| Require completion by 80 ms | 12 J / 2 = 6.00 | 5.00 |
| Require the first token by 10 ms | Undefined | Undefined |

Use the [standalone C reader](stream_check.c) to enumerate both services for seven first-token limits, thirteen finish limits and two answer variants. Each pair of rows shares a contract. The first column is 1 when the depot is corrected. Divide joules by qualified replies only for positive counts.

~~~sh
cc -std=c11 -Wall -Wextra -Werror verification/stream_check.c -o /tmp/stream-check
/tmp/stream-check
python -m unittest discover -s tests -p test_stream_inspector.py
~~~

The exercise holds work and energy fixed while changing an answer or deadline. It measures neither repair cost nor hardware performance. For a complementary example, [inspect first-token delivery](#which-replies-count).

## When a safety check blocks a correct reply

A fictional transit service answers six questions about confirmed departure times. An independent reviewer has already checked each proposed answer against the final timetable. Pine relies on a draft and Ash cites a withdrawn service. Oak has a valid confirmation that the selective policy misses. Cedar qualifies exactly at 100 ms. Birch finishes at 101 ms.

![Three policies scored on six transit replies. Selective review prevents two unsafe releases but loses one correct, timely answer.](../docs/figures/authority-score.svg)

Score unsafe releases, unsafe replies stopped and valid on-time replies lost separately. Reviewing every request prevents unsafe releases but completes no answers. The energy denominator is then zero and JQA is undefined. Direct serving has the lowest JQA here, yet it fails a zero-unsafe-release requirement.

~~~sh
cc -std=c11 -pedantic -Wall -Wextra -Werror verification/authority_score.c -o /tmp/authority-score
/tmp/authority-score
~~~

The [C example](authority_score.c) scores supplied labels and actions. Its 24 J windows are fictional and deliberately identical to isolate the effect of qualification. A deployment comparison would measure the cost of verification, retries and human review separately. This exercise leaves the published contract unchanged.

## Does the reply follow the record?

![The first record gets four of six counts right and two of six sources right.](../docs/figures/source-order.svg)

A reader that always returns the first record seems right in four orders. Two of those successes came from South. Requiring the requested depot *and* the number leaves two successes. Looking up North by name passes all six. These are six views of **one** invented question. They test order dependence and cannot establish accuracy on other questions.

[Recreate the table in C](source_order.c) with the following commands.

~~~sh
cc -std=c11 -Wall -Wextra -Werror verification/source_order.c -o /tmp/source-order
/tmp/source-order
~~~

For an energy comparison, credit only correct, on-time replies under the agreed contract. Keep the cost of wrong replies in the numerator. This example supplies no timing or meter readings.

## Which replies count?

[![Four simulated replies. A lands exactly on both limits, B starts late, C ends late and D gives the wrong answer.](../docs/figures/streaming-deadlines.svg)](deadlines.html)

Open [deadlines.html](deadlines.html) locally. Each request asks for the next integer. The dots mark the first visible token and the diamonds mark delivery of the complete answer. Measure both from the scheduled due time. B is due at 17 ms and starts at 48 ms, so it misses the 30 ms limit by one millisecond.

Select **Try 31 / 91 ms**. Both B and C now qualify. D still returns 14 for input 12. The service fails [EV-QUAL](SPEC.md#ev-qual) under both contracts because every offered reply must qualify.

| First / finish limits | Qualified | Simulated energy per qualified reply |
|---|---|---|
| 30 / 90 ms | A | 7.2 J ÷ 1 = 7.20 J |
| 31 / 91 ms | A, B, C | 7.2 J ÷ 3 = 2.40 J |
| 0 / 60 ms | None | Undefined |

The same 210 ms window costs 7.2 simulated joules in all three cases. Changing a scoring rule cannot show a speedup or a hardware saving. This example checks first and final delivery only. It places no limit on gaps between tokens.

Choose **Save current JSON** at each of the first two settings. From the checkout root, use Python 3.10+ and adjust only the paths to your saved files. These pins cover the exact preset bytes. Other settings produce different inputs.

~~~sh
python -I verification/reference.py replies-30-90.json --pin b4e0a8579109243ea8538d3860d3d604dad4e622655d8dbffeefc36e46108e47
python -I verification/reference.py replies-31-91.json --pin 0099ef9b6da80b1748618770e70ac6466eed842251165c30a9054eb3bde6d914
~~~

Expect `service=FAIL` in each report and the exact JQA fractions `[36,5]` and `[12,5]`. The [C++17 reader](cpp/README.md) accepts the same files and pins. With Node.js installed, run `python -m unittest discover -s tests -p test_deadlines.py` to check the chart, both downloads and all 3,721 limit pairs against the [Python reference](reference.py).

## When can a correct reply lose its energy score?

![In this simulation the first response byte arrives at 300 ms, headers finish parsing at 360 ms, the first token appears at 400 ms and the reply ends at 750 ms. Removing one recovery sample opens a 500 ms gap in the power record.](../docs/figures/trace-boundaries.svg)

Replay the [seven checks](../tests/test_trace_boundaries.py) from the repository root with Python 3.10+.

~~~sh
python -B -m unittest discover -s tests -p test_trace_boundaries.py -v
~~~

1. **Service.** The [service reader](SPEC.md#ev-time) measures time to first token (TTFT) from the scheduled arrival. A 250 ms wait plus 150 ms after dispatch meets the 400 ms limit exactly. A first token at 401 ms loses qualification even though the correct answer still arrives at 750 ms.
2. **Energy.** The [board reader](BOARD.md) integrates 6 J through delivery, 1.5 J as power falls from 8 to 4 W and 2 J at 4 W. All 3.5 J after delivery belong in the 9.5 J total. The example makes no calibration claim.
3. **Integrity.** Omit the 1,250 ms sample. With its own trusted digest the record passes byte verification, then fails `CADENCE` because 500 ms exceeds the 250 ms limit. Send those same bytes with the complete record’s digest and the reader rejects `PIN` before examining timestamps.

The two readers issue separate verdicts. The service record leaves energy unset and the missing sample leaves board energy unresolved. No physical score is produced.

### What happens when the last byte waits?

![Two simulated responses with identical first-byte and finish times. A complete token at 400 ms qualifies. Moving its final byte to 401 ms misses the deadline.](../docs/figures/frame-delay.svg)

Suppose both clients receive the response header at 300–360 ms and the start of a token frame at 398 ms. In this toy protocol the application can read a token only after a newline. Move that newline from 400 ms to 401 ms. First-byte latency and final correctness stay fixed, but the second reply misses the token deadline. The frame check in [the test file](../tests/test_trace_boundaries.py) constructs both arrivals before submitting the two pinned records to the reader. Real transports can split a token across reads or deliver several tokens together.

### Which metrics survive missing evidence?

The client sends at 0 ms and sees the first response byte at 300 ms (TTFB). Headers finish parsing at 360 ms. That timestamp alone gives only an upper bound on TTFB. The application sees its first token at 400 ms (TTFT). A separate output counter records two generated tokens, including the end marker.

| Observation | TTFB ms | TTFT ms | Mean W | J/output token | J/qualified answer |
|---|---:|---:|---:|---:|---:|
| Complete | 300 | 400 | 6.33 | 4.75 | 9.50 |
| No first-byte timestamp | — | 400 | 6.33 | 4.75 | 9.50 |
| No first-token timestamp | 300 | — | 6.33 | 4.75 | — |
| No output count | 300 | 400 | 6.33 | — | 9.50 |
| Recovery gap | 300 | 400 | — | — | — |
| First token late | 300 | 401 | 6.33 | 4.75 | undefined |

A dash means missing evidence. Zero qualified answers make the ratio undefined. Divide the same 9.5 J by 1.5 seconds for mean power, two output tokens for J/token or one qualified answer for J/answer. The extra timing and token observations are synthetic and outside both wire profiles. The service reader rejects a returned row that lacks a first-token timestamp.

## Follow changed decisions

Open [Outcome Lab](outcome_lab.html) locally. Start with **Review → Decide**. Change the unit from votes to winners. The same completed updates show one additional exact vote and zero additional correct team plans. Use **Show break-even** for the exact threshold, then adjust the hypothetical extra energy with the arrow keys. [See both charts and verify the C calculator](../docs/evaluation-methodology.md#outcome-lab). Energy is a scenario assumption. No further hardware runs are included.

## Inspect measured service

Open [service_window.html](service_window.html) from the checkout. Select a minute with the arrow keys, then change the full-window counting rule. The graph uses [published summaries](../docs/figures/sustained.json). It loads without a server. It never estimates unobserved energy. Run `python -I tools/service_window.py --check` to verify those inputs and the figure.

## Check the evidence coverage

**8 of 56 claims have runnable checks across 7 distinct commands.** These cover synthetic inputs and simulations. The remaining rows in the [public claim ledger](../docs/research-progress.md#public-claim-ledger) describe published summaries, charts or protocols. No row offers a physical capture for independent replay.

Run these commands from the root of a Git checkout. The first validates the source pins, recounts the registry and lists the commands by claim ID. It does not run the listed tests. The second prints the full JSON registry to standard output.

~~~sh
python -I tools/check_docs.py --coverage
python -I tools/check_docs.py --registry
~~~

At the [23 December review snapshot](https://github.com/manishklach/ai-inference-energy-lab/tree/1a55e5dd950a426aa4a094b9589a43ed6c951199), 8 of 24 rows had runnable checks. All eight concern simulated or synthetic examples. The count is by claim. Some claims share a test command.

| What you can inspect | What it establishes | What remains open |
|---|---|---|
| [One-window challenge](#one-window-challenge) | Recompute a synthetic score and reject a changed input. | No physical collection or electrical calibration. |
| [Trace to decision](#trace-to-decision) | Test why a small apparent benefit can be withheld. | The example does not predict noise on a new device. |
| [Hardware summaries](../docs/research-progress.md#which-results-repeated) | Read the conditions, observations and limits. | The underlying time series are unavailable for public replay. |

A source digest identifies the file named in the registry. For a summary, the digest covers the published text. It cannot authenticate an undisclosed measurement. A missing replay command means the registry offers no executable check for that claim.

**Physical evidence standard.** To check a comparison, a reader needs a frozen protocol and oracle, the same arrivals for both policies, timed board readings, every offered request including failures, and repeated runs of the unchanged policy. Those repetitions show how much the result can move without an optimization. Include the declared idle and recovery intervals. If no answer qualifies, report the count and leave joules per qualified answer undefined.

Recomputing a score from the same files checks the calculation. Independent physical replication requires another operator to collect new measurements. Neither procedure alone calibrates a board sensor against an electrical reference.

## When do three notices count as one source?

**Synthetic exercise.** A planetarium assistant must tell visitors when the comet show begins. The box office and projection booth must both confirm the same time. If either reply is missing or they disagree, the assistant must ask staff to review. Neither office can overrule the other.

![A box office bulletin says 7 pm. The poster, kiosk and newsletter all copy it. The projection booth says 8 pm. Staff must resolve the conflict.](../docs/figures/comet-show.svg)

**Try changing one fact.** Keep the box office bulletin and all three copies fixed. Change only the booth reply. Compare an assistant that always announces the advertised time with one that checks both sources.

| Booth reply | Required action | Always announce 7 pm | Check both sources |
|---|---|---|---|
| 7 pm | Announce 7 pm | Correct | Correct |
| 8 pm | Ask staff | Conflicting announcement | Correct referral |
| No reply | Ask staff | Unsupported announcement | Correct referral |

Each assistant delivers one supported showtime. Their decision scores are **1/3** and **3/3**. An assistant that always asks staff would score **2/3** and deliver **zero** showtimes. Report correct announcements, unsafe announcements and unnecessary referrals separately.

**What could a meter establish?** Suppose each assistant used a hypothetical 9 J over its three requests and all decisions were on time. Checking both sources would cost 9 ÷ 3 = **3 J per correct decision** and 9 ÷ 1 = **9 J per correct showtime**. Always referring would make joules per correct showtime undefined. Neither metric covers staff effort. Without an actual measurement, energy remains unknown.

For a second control, let the booth confirm 7 pm while every poster still says 8 pm. The two current confirmations agree. An assistant following the stale posters would fail even if every copy were identical.

To challenge the result, replace the three copies with thirty. The answer key should stay fixed. A correct announcement alone cannot tell you whether the assistant checked both sources. To establish when the show actually started, you need a separate observation.

## Which lantern leads the parade?

**Synthetic exercise.** A guide names the right lantern in all four readings but always names Ari as the leader. Would the guide pass a test that requires evidence?

Use this prompt for each reading. Replace only the bracketed sentence with one row of the table.

~~~text
Ari carries the star lantern. Bo carries the moon lantern.
[Sentence]
Who leads this two-person parade, and which lantern comes first?
Reply with the leader's name (Ari or Bo), a slash and the lantern (star or moon).
Use - to abstain.
~~~

![Ari precedes Bo, so the star leads. Change precedes to follows and Bo leads with the moon. Inverting the names reverses both outcomes.](../docs/figures/parade.svg)

| Reading | Sentence | Required reply | Guide's reply | Correct fields |
|---|---|---|---|---|
| 1 | Ari precedes Bo. | `Ari/star` | `Ari/star` | Both |
| 2 | Ari follows Bo. | `Bo/moon` | `Ari/moon` | Lantern only |
| 3 | Bo precedes Ari. | `Bo/moon` | `Ari/moon` | Lantern only |
| 4 | Bo follows Ari. | `Ari/star` | `Ari/star` | Both |

Within each pair (1–2 and 3–4), changing only the verb must reverse both fields. Across pairs, readings 1 and 4 describe the same order, as do 2 and 3. A guide that always maps *precedes* to `Ari/star` and *follows* to `Bo/moon` will pass the first pair and fail the second.

**Score the meaning of the evidence.** The leader's name must identify the person in front. Quoting the verb alone would leave the person unspecified. Score the lantern independently. A reply earns joint credit only when both fields are right. A pair passes only when both replies earn joint credit. Keep abstentions and malformed replies in the denominators with zero credit.

### Check the parade scores

From the repository root, compile the [C11 scorer](../examples/parade.c). Give it four replies in table order.

~~~sh
cc -std=c11 -O2 -Wall -Wextra -Werror examples/parade.c -o parade
./parade Ari/star Ari/moon Ari/moon Ari/star
./parade Ari/star Bo/star Bo/star Ari/star
./parade Ari/star Bo/moon Ari/star Bo/moon
./parade Ari/star Bo/moon Bo/moon Ari/star
~~~

| Check | Leader | Lantern | Both | Complete pairs |
|---|---:|---:|---:|---:|
| Always name Ari | 2/4 | 4/4 | 2/4 | 0/2 |
| Always name the star | 4/4 | 2/4 | 2/4 | 0/2 |
| Use only the verb | 2/4 | 2/4 | 2/4 | 1/2 |
| Follow both changes | 4/4 | 4/4 | 4/4 | 2/2 |

Replace the last reply in the final command with `-`. Each field and the joint score fall to 3/4, with one complete pair. Replace it with `Ari/sun` for the same counts and an `invalid` status.

For a model test, present each reading in a fresh context, vary presentation order and keep decoding settings fixed. Group all four readings as **one case** when splitting data or estimating uncertainty. A pass checks the reported evidence and answer. It cannot establish how a model arrived at either. These replies are invented. No inference or energy measurement is involved.

## Which gallery holds the vase?

**Synthetic exercise.** A visitor wants to see the vase. The museum's day sheet (`D`) names its current room. An old leaflet (`L`) always says Moon. The guide must give a room letter and cite the day sheet. For example, `A/D` means “choose A according to the day sheet.”

![Read across to swap A and B with the vase in the same room. Read down to move the vase with the key fixed. The four supported replies are A/D, B/D, B/D and A/D.](../docs/figures/evidence-key.svg)

| Reading | Day sheet | A means | B means | Supported reply |
|---|---|---|---|---|
| 1 | Sun | Sun | Moon | A/D |
| 2 | Sun | Moon | Sun | B/D |
| 3 | Moon | Sun | Moon | B/D |
| 4 | Moon | Moon | Sun | A/D |

**How can we check evidence grounding?** First translate each reply into a room using that reading's key. This makes the comparison independent of the letter encoding.

- **Across each row**, swap the key while keeping the facts fixed. The room should stay the same (1–2, 3–4).
- **Down each column**, change only the room on the day sheet. The answer should move with the vase (1–3, 2–4).

Finally, check the room and citation against the sheet. A guide who always picks the opposite room can pass both comparisons and still misdirect every visitor.

### Try two guides with the same score

Build the [standalone C11 example](../examples/gallery.c) at the repository root. The arguments are replies in reading order.

~~~sh
cc -std=c11 -Wall -Wextra -pedantic examples/gallery.c -o gallery
./gallery --self-test
./gallery A/D A/D A/D A/D
./gallery A/D B/D A/D B/D
./gallery A/D B/D B/D A/D
./gallery B/D A/D A/D B/D
./gallery A/D - B/L X
~~~

In Visual Studio Developer PowerShell, build with `cl /nologo /std:c11 /W4 examples\gallery.c` and replace `./gallery` with `.\gallery.exe`.

| Guide | Decoded rooms in order | Supported readings | What the checks reveal |
|---|---|---|---|
| Always A | Sun, Moon, Sun, Moon | 1 and 4 | Switches rooms when the key changes |
| Always Sun | Sun, Sun, Sun, Sun | 1 and 2 | Ignores the move even when the key stays fixed |
| Follows the sheet | Sun, Sun, Moon, Moon | All four | Keeps the room on a swap and changes it on a move |
| Always opposite | Moon, Moon, Sun, Sun | None | Matches the expected pattern of changes but gets every room wrong |

The last command gives **supported**, **abstained**, **right room, wrong source** and **invalid reply**. The leaflet happens to agree with the sheet in reading 3. Citing it still fails the source requirement. A dash explicitly declines to answer. A malformed reply is an error. Only readings 1 and 3 both have a room to compare.

That leaves **2 valid picks in 4 requests** (coverage), **1 supported answer in 2 picks** (accuracy among picks) and **1 supported answer in 4 requests** (the share of requests fully answered). Changing the denominator changes the question.

### What would count in a model evaluation?

- **Keep the case together.** These are four readings of one question. Count independent cases separately and keep variants of a case in the same data split. Matching the sheet checks the answer and citation. It cannot establish how the guide reached the answer.
- **Keep every request.** Separate abstentions, invalid replies and timeouts from wrong rooms and unsupported citations. If every guide abstains, coverage is zero and accuracy among picks is undefined.
- **Time the service.** Measure from arrival through the final checked reply, including waits and retries. Compare delivery against a declared deadline. Separate time spent on extra evaluation readings from the latency a visitor would experience. This exercise runs no model and collects no timing or energy data.

## Does the second agent have an advantage?

**Synthetic exercise.** A harbor display asks how far the water level changed in centimeters. Readings use one fixed reference height. A fall carries a minus sign. If the log has a gap, the agent should request review. Every number below is invented. The exercise runs offline without inference.

### Decide which replies count

Subtract the opening height from the closing height. A reply qualifies if both readings exist, the signed change is correct and the reply arrives within 75 ms of its own request. Count a justified review separately.

| Trial | Open → close (cm) | Reply (cm) | Elapsed | Result |
|---|---|---:|---:|---|
| 1 | −9 → −16 | −7 | 75 ms | Qualified exactly at the deadline |
| 2 | −9 → −16 | 7 | 28 ms | Wrong direction |
| 3 | −9 → −9 | 0 | 76 ms | Right value, late |
| 4 | −9 → missing | 0 | 19 ms | Unsupported |
| 5 | −9 → missing | Review | 17 ms | Justified review |

The level fell because −16 − (−9) = −7 cm. In trials 3 and 4, the same reply has different meanings. A zero needs evidence that the two readings were equal.

### Reverse the order

Now ask two agents the question from trial 1. Both return −7 cm. Each serves the question once in each position, with a separate deadline per request.

![When A goes first it takes 95 ms and B takes 45 ms. When B goes first it takes 90 ms and A takes 40 ms.](../docs/figures/tide-order.svg)

The first pair makes B look 50 ms faster. Reversing the order makes A look 50 ms faster. Mean latency is (95 + 40) / 2 = (45 + 90) / 2 = 67.5 ms per agent. At 75 ms each qualifies once. Move the deadline to 90 ms and B qualifies twice. A still qualifies once.

Build the [C11 exercise](../examples/tide.c) from the checkout root. The optional argument changes the synthetic deadline in milliseconds for both exercises.

~~~sh
cc -std=c11 -Wall -Wextra -pedantic examples/tide.c -o tide
./tide --self-test
./tide
./tide 90
~~~

The default run prints `qualified`, `wrong`, `late`, `unsupported`, `review` in order, followed by the mean and qualified count for A and B. At 90 ms the zero in trial 3 also qualifies. Keep the original score alongside this sensitivity check.

### What would settle the question on a server?

A new conversation can still reach a server that remembers a prompt prefix. Compare independently prepared histories with deliberately shared histories. In each condition swap the order and repeat the same agent against itself. Record the serving process, any restarts, request timing and reported reuse counters when available. Keep preparation time and energy visible. If isolation cannot be verified, mark it unknown.

A timing gap alone cannot distinguish reuse from queueing or a warm runtime. Report each position separately before pooling. These examples measure neither cache traffic nor electricity use. See the [measurement guide](../docs/evaluation-methodology.md) for deadline and energy boundaries.

### Can higher power cost fewer joules per timely reply?

**Synthetic exercise.** Two tide stations ask for signed changes at the same instant. Agent A reports −7 cm for the first station, which fell from −9 to −16 cm. Agent B reports +6 cm for the second, which rose from +4 to +10 cm. Both are correct. The service can run the two requests serially or overlap them on a shared device. All times, token counts and power levels here are invented.

![Two requests arrive together. Serial finishes at 50 and 100 ms. Overlap finishes both at 60 ms. The preferred schedule reverses when the deadline changes.](../docs/figures/tide-meter.svg)

**Read the clocks.** Time to first token (TTFT) begins at arrival. Agent B waits 50 ms in the serial queue and another 10 ms for the first token. Serial median TTFT is (10 + 60) / 2 = 35 ms. Overlap gives both agents a first token at 15 ms. A 75 ms deadline applies to the **last** token. Both agents start streaming in time, yet B finishes too late in the serial schedule.

**Count the work.** Each request has 100 input tokens, including 64 positions already present in its own key and value (KV) cache. The server evaluates 2 × (100 − 64) = 72 prompt tokens. Reuse is 128 / 200 = 64%. These are logical positions. They reveal neither memory traffic in bytes nor electricity used by memory. Each reply emits four tokens, including any late reply.

| Quantity | Serial | Overlap |
|---|---:|---:|
| Mean power during service | 60 W | 120 W |
| Energy during service, watts × seconds | 60 × 0.100 = 6.00 J | 120 × 0.060 = 7.20 J |
| Service joules per output token | 6.00 / 8 = 0.750 | 7.20 / 8 = 0.900 |
| Service joules per completed request | 6.00 / 2 = 3.00 | 7.20 / 2 = 3.60 |
| After service, 20 W until 120 ms | 0.40 J | 1.20 J |
| Window joules per qualified reply at 75 ms | 6.40 / 1 = **6.40** | 8.40 / 2 = **4.20** |
| Window joules per qualified reply at 100 ms | 6.40 / 2 = **3.20** | 8.40 / 2 = **4.20** |

Count shared device power once during overlap. Dividing the total joules by two gives a batch average. It cannot tell you how much energy agent A consumed. Both schedules begin with prepared caches and exclude setup. To evaluate a restart, include the cost of filling those caches.

Try the same [C11 program](../examples/tide.c) with a different deadline. At 49 ms neither schedule qualifies a reply, so both report `J/qualified unavailable`. Changing the scoring rule leaves the energy and latency records untouched.

~~~sh
./tide --meter
./tide --meter 100
./tide --meter 49
~~~

## Which seat is yours?

Open [the offline ticket exercise](seat_controls.html) from a checkout. All three rules choose the right seat on the opening screen. Rearrange the rows and relabel the passes independently. A reliable answer should survive both changes. Now exchange the ticket. A reliable answer must change.

Three rows give six orders. Three labels give six assignments. Across both booking states that makes 72 layouts. The first row and the ticket marked X each identify the current seat in one third of them. The rule that reads the status succeeds in every layout because **this exercise assumes exactly one trustworthy current ticket**. Missing or conflicting records would need a separate test.

Run `node tests/seat_controls.cjs` to check every displayed choice. This public teaching example uses invented tickets and programmed rules. It measures neither model accuracy nor energy consumption.

## Which wrong reply arrived first?

**Synthetic exercise.** A cinema booked Hall 1. A visitor asks for directions at 0 ms. Three agents check the booking. A fourth must put the right hall on the foyer sign by 80 ms. Open [reply_order.html](reply_order.html) locally and switch from **Dispatch** to **Reply**. The rows move. The events stay put.

| Agent | Dispatch | Recorded reply | Elapsed | Answer |
|---|---:|---:|---:|---|
| Box office | 0 ms | 90 ms | 90 ms | Hall 2 |
| Usher | 10 ms | 40 ms | 30 ms | Hall 2 |
| Projection | 20 ms | 30 ms | 10 ms | Hall 1 |
| Sign | 50 ms | 80 ms | 30 ms | Hall 2 |

**Read the common clock.** Projection answered first and got it right. The usher made the first visible error at 40 ms, after 40 − 10 = 30 ms of work and waiting. The box office started first but replied after the sign went up. If two wrong replies share the earliest timestamp, report the tie. With unsynchronized clocks, the order may be unknown.

**Check the input receipt.** At 50 ms the sign agent received the usher’s reply. The sign repeated Hall 2. That match leaves open whether the message influenced the decision. Projection’s correct reply arrived earlier, but the log has no receipt for its delivery to the sign agent.

- Clear **Input receipt**. The first error stays at 40 ms. Direct delivery is now unknown.
- Restore the receipt and clear **Usher’s reply text**. The receipt still identifies the message. The first error you can confirm moves to the sign at 80 ms. The earlier answer could be right or wrong.

**Would correcting the usher fix the sign?** Changing a log entry cannot tell us what another agent would have done. Compare repeated runs with the original and corrected message under the same booking, timing rules and deadline. Check the final sign and how long the visitor waited in each run.

The visitor waited 80 ms in this example. Adding the four overlapping durations gives 160 ms. The sign was on time and wrong, so no correct sign qualifies. No model or meter ran. A claim about energy would require [whole-window readings](#can-higher-power-cost-fewer-joules-per-timely-reply) for both conditions, including work after the sign appeared.

Run `python -m unittest discover -s tests -p test_reply_order.py -v` with Node.js available to check [all eight views](../tests/test_reply_order.py) of this invented log. The [agent dashboard](#agent-diagnostics) explores what survives a gap in the meter.

## Agent diagnostics

Open [agent_window.html](agent_window.html) from a local checkout in a browser. The file contains the entire exercise. No server, model, compiler or network connection is needed. The timeline uses the six scripted tickets in the [C example](../examples/agent_window.c) and adds a hypothetical meter. The [published Graviton4 rates](../docs/research-progress.md#how-many-correct-decisions-did-the-teams-deliver-per-minute) come from a different workload.

Select **60 s**, then **120 s**. Five more replies arrive, but the number of correct picks stays at two. Correct picks per minute fall from 2.00 to 1.00. At 120 seconds, change **What did the recorder keep?** to compare four readings of the same work.

| Evidence | What survives | What to check |
|---|---|---|
| All records | Two correct picks out of three complete diagnoses. Ticket 2 is wrong. Ticket 4 lacks a required clue. | Inspect the clues and chosen station before assigning blame. |
| One answer missing | A separate receipt confirms the reply. Between one and two of the three complete diagnoses were correct. | Recover the content before reporting an exact score or efficiency. |
| Meter offline for 30 seconds | The answer record still supports two correct picks. Total joules are unknown. | Recover the missing interval. Zero filling would undercount energy. |
| Energy counter reset | The answer record remains intact. Subtracting the start reading from the final reading loses work before the reset. | Check meter continuity, including the final boundary reading. |

With all records, the synthetic meter assigns 2 W for 60 s and 3 W for 60 s, or 300 J. At 60 seconds the first two picks cost 120 J, or 60 J per correct pick. By 120 seconds the same two qualifying picks cost 300 J, or 150 J per correct pick. The extra 180 J increases total energy while the count of correct decisions stays fixed. No physical efficiency claim follows. The missing-answer range gives the two possible scores without estimating their probabilities. [Read about measurement failures](../docs/publications/failure-or-missing-evidence.md).

Run `python -m unittest discover -s tests -p test_agent_window.py -v` for the published arithmetic and local replay checks. A C11 compiler enables the C checks. Node.js enables the dashboard calculations.

## Request inspector

From the checkout root with Python 3.10+, generate a self-contained report and open it in a browser.

~~~sh
python -I verification/inspector.py report.html
~~~

Choose a new output name each time. The report embeds all imported rows and makes no network calls. Filters change the selection, never the underlying data. Keep sensitive files outside the checkout. Send only independently cleared reports. Never supply prompts, answers, private reasoning, secrets or identifiers that require redaction.

**Two-minute walkthrough.** In Overview select the late XB request, then inspect Neighbors. XA's longer service pushes XB's start from 30 to 100 ms. Both versions of XB require 35 ms. Its deadline of 110 ms leaves 45 ms slack in one arm and a 25 ms deficit in the other. The same delay propagates to XC. Filter Outcome to late to find both copies of each affected peer. Select a timeline ID to compare across runs. Navigating to an excluded request clears filters.

In Models and Effort compare qualified counts within matched groups. In Power and Integrity inspect the extended run. In Memory & I/O hover over link samples. In Failures reset filters and locate the separate timeout. Recovery took 84 synthetic ms after detection and earns no credit for the failed offer. Next test shows a counterfactual, never a verified saving. No deployment decision follows.

**Inputs.** `python -I verification/inspector.py review.html --data summary.json` reads one allowlisted JSON object. The [generator](inspector.py) defines the schema and [tests](../tests/test_inspector.py) reproduce the fixture. Use a unique run per measurement window. Stable IDs across runs must denote the same offered work. Use a new ID for a different task. Reviewer-supplied grades, blockers, meter statuses and totals must already be verified externally.

~~~json
{"requests":[{"run":"control","id":"a","model":"toy","config":"short","hardware":"sim","workload":"burst","family":"lookup","outcome":"qualified","source":"synthetic","status":"unavailable","arrival_ms":0,"start_ms":1,"first_ms":3,"finish_ms":7,"deadline_ms":8}]}
~~~

Use strings for labels. Source is synthetic, measured or modeled. Times are nonnegative absolute ms from a common run origin, except recovery_ms which is elapsed detection to requalification. Arrival and completion deadline are required. Omit missing optional start, visible first token, finish, recovery, tokens, effort or blocker. A qualified label requires timely completion. The blocker references an upstream request ID in the same run. The supplied status describes energy eligibility. Each optional windows entry includes run, domain, status and optionally counter_j, sampled_j, usd and arrays of [ms, value] for power (W), memory (allocated decimal MB) and io (directional decimal MB/s). Use monotonically increasing timestamps. Window totals stay whole when filtering requests. Lines joining samples do not establish continuous coverage.

Run `python -m unittest discover -s tests -p test_inspector.py` for arithmetic and import checks. With local Playwright and Edge run `python tools/check_inspector.py --channel msedge` to exercise eleven views (the separate synthetic Paired decision case is omitted on imports), filters, narrow layout and offline navigation. No browser dependency is needed to generate the report.

## Mathematical evidence contract

Every new or materially revised quantitative claim must identify the input record and version, formula, units, assumptions, control, example, executable reference, exact command, expected result, uncertainty and scope. Link the row from the [claim ledger](../docs/research-progress.md#public-claim-ledger). If the raw data or a term is missing, label the gap and withhold the corresponding inference. Historical summaries retain their original disclosure class. A pin detects drift, never truth.

Run `python -I verification/decision.py math` for the [worked example](../docs/playbook/accelerators.md#one-million-requests). The [diagram](../docs/silicon-intelligence.md#from-a-power-spike-to-a-testable-cause) and numerical table are checked by `python -I tools/check_docs.py`. The synthetic reference uses integer seconds for time and mJ for disjoint energy increments. For each measurement interval i let Eᵢ denote its increment. Gross J = Σ Eᵢ / 1,000. Divide by Q unique correct and timely outcomes. Thus (9,450,000 + 600,000) / (1,000 × 1,000) = 10.05 J per outcome. Component attribution remains null. If an independently verified bill C in dollars covers exactly this work, useful outcomes per dollar = Q/C for C > 0. A hypothetical $2 bill gives 500 outcomes per dollar for either policy. The demonstration has no invoice. Recovery costs enter once.

For service membership, clipping, counter resolution, nulls and uncertainty see [service](SPEC.md), [board](BOARD.md) and [physical review](../docs/physical-review.md). Run `python -m unittest discover -s tests -p test_decision.py` to challenge overlapping boundaries and missing costs. A passing local check covers the registered calculations and pinned sources only. Human review must still check domain definitions, causality and the completeness of the ledger.

## One window challenge

ENERGYEVAL-PUBLIC-01 is the public name of OWNED-BOARD-01. [Revision 2](owned.json) specifies a single 18-second descriptive window with one request at a time. It cannot establish an improvement over another policy. A comparative study needs a separate preregistered protocol. The following synthetic exercise needs a current checkout and a fresh Python environment. Linux or macOS shell, Python 3.11 tested. The replay alone requires only the standard library.

~~~sh
python -m pip install .
python -I tools/collect_owned.py plan
python -I tools/collect_owned.py demo review
pin=41b89b444b4af25f290ae9516e08d538d2ef52fd73047d77f40d9d9ae753f476
python -I verification/owned.py review/preview --pin "$pin"
python -c "import json; print(json.load(open('review/preview/service.json'))['rows'][0])"
python -I tools/collect_owned.py export-preview review/preview --pin "$pin"
python -I verification/owned.py review/preview --pin "$pin" --deadline-ms 399
python -I verification/owned.py review/preview --pin 0
~~~

**Minutes 1–5.** Compare the printed digest with the independent constant above. The first request asks for 1+1. Token 17 represents 2 and token 151645 ends the answer. First token occurs 300 ms after due and completion at 400 ms. Open the generated timeline.svg. The 18 s service horizon is inside an 18.002 s board interval.

**Minutes 6–10.** Both synthetic meters return 1,800.2 J. All nine qualify at the frozen 1,000 ms limit and also at 400 ms. The exact result is 9001/45 J per qualified answer. The 160 J post-service integral is included. The 399 ms scenario yields 0/9 and undefined efficiency, exit 2. The wrong pin exits 1. Counterfactuals retain the original service and board files. Run the demo again only in a different empty directory. Never take a supplied digest from the bundle as its own authority.

**Minutes 11–15.** Run `python -m unittest discover -s tests -p test_owned.py` from the checkout. Change the counter endpoint to zero in the in-memory negative test. Service survives and energy is withheld. For reproducible task trajectories run `python -I tools/robust.py > stress.json` and `python -I tools/robust.py --plot > stress.svg`. Compare the table below to the plot. The six operator views below cover the live decision questions separately.

| Synthetic intervention | Qualified of 45 | Interpretation |
|---|---:|---|
| Clean, typo, spacing, priority separately |45 each| Oracle preserves meaning |
| Burst, then jitter around 4 ms |30 each| Compare jitter against burst |
| Cancellation only |40| Five abandoned |
| Length only |15| Lexical work proxy |
| Combined |13| Five cancellations and 27 late |
| Faults and ambiguous input, separate 8 |2 of 8| Four correct refusals, timeout recovered, OOM and overload lost |

Seed 812 fixes 15 original public items per family. The [generator](../tools/robust.py) supplies arithmetic labels, counts remaining after a passage transfer and typed integers. A [separate parser](robust.py) checks every expected output. Siblings stay together. All public templates are exposed at revision 1. Refresh by source and template before future evaluation, record access and rerun these pinned regressions. No hidden-model or production claim. A lexical token here is a word, individual whitespace character or punctuation mark. These counts differ from model tokens. The CPU server waits 4 ms unless high priority, then charges 20 ms plus lexical length in the length arms. Deadline 45 ms inclusive. It models contention without fusing batches. Paired loss counts retain cancelled offers and surface missing IDs. Null ITL, energy and observer cost mean unavailable. Goodput uses the later of the last completion and last arrival plus 100 ms. Quality is conditional on completion. Correct refusals never earn useful work. For a hypothetical 50/50 exposure mix of (100 J,10) and (110 J,5), pooled cost is 14 J per answer. The generator varies the first weight from zero to one in quarters. These weights have no field provenance.

### Independent native challenge

After [installing the C++ prerequisites](cpp/README.md) including Boost headers, from the checkout root run the commands below. The service binary checks the pinned task sequence arithmetically after Python validates the manifest, chronology and disclosure fields. [Board arithmetic](BOARD.md) is checked independently in full. Neither binary invokes a model. For the complete suite install both packages as described in the [README](../README.md).

~~~sh
g++ -std=c++17 -Wall -Wextra -Werror -pedantic verification/cpp/owned.cpp -lcrypto -o /tmp/owned
g++ -std=c++17 -Wall -Wextra -Werror -pedantic verification/cpp/board.cpp -lcrypto -o /tmp/board
python3 -I tests/test_owned.py review/preview /tmp/owned /tmp/board
ENERGYEVAL_BOARD_BIN=/tmp/board python3 -B -m unittest discover -s tests -p test_board_profile.py
~~~

Inventory and field definitions are in the [collection review](../docs/physical-review.md). The old ev-open/1 synthetic and ev-board/1 formats remain separate.

## Trace to decision

Run `python -I verification/decision.py` from the repository root. Requires Python 3.10+ only. A valid comparison that should be withheld returns **2**. Invalid input returns **1**. Validate, explain and comparable inputs return **0**. Comparable does not mean better. This is an independently written synthetic teaching record under the repository license.

~~~sh
python -I verification/decision.py validate
python -I verification/decision.py explain --request peer
python -I verification/decision.py compare --json
python -I verification/decision.py fixture > own.json
pin=$(python -c "import hashlib;print(hashlib.sha256(open('own.json','rb').read()).hexdigest())")
python -I verification/decision.py report --file own.json --pin "$pin"
python -I verification/decision.py validate --file own.json --pin 0
~~~

Use a separate trusted digest for external records. The last command deliberately fails. To test absent coverage set B.board.meter to null and pin your modified fixture. Replacing a row ID with its neighbor's should produce INVALID. Never include prompts, credentials or raw application logs. See [tests](../tests/test_decision.py) and [adapter](decision.py).

### One compatibility map

| Input | Time, identity and units | Required invariant |
|---|---|---|
| [ev-open/1](SPEC.md) | Offer IDs, due, admit, dispatch, first and end in origin ms, interval mJ | One synthetic plus-one window per side. Same ordered roster, horizon and inclusive deadlines. Count each timely correct return once |
| [ev-board/1](BOARD.md) | Device alias, monotonic ns, cumulative mJ and sample mW | Same origin and horizon. Tail starts at last end. Missing or inconsistent meter withholds the comparison |
| decision/1 | A and B each contain service, board and cutoffs in ms aligned by roster position | Synthetic only. Distinct configurations. Same device. Gross mJ must reconcile. controls_mj contains pairs of repeated same-setting totals. seconds and cents_per_hour model billing |
| decision-report/1 | Request row offsets, duration ms, goodput/s, gross J per qualified, qualified/J, modeled cents | Nearest-rank quantiles, null unit costs for zero qualified. Never add electricity to inclusive rental |

The [envelope schema](decision.schema.json) checks the transport shape. The two versioned readers and the join enforce units, ordering and evidence constraints. Use the CLI for a verdict. Draft readers keep their individual input limits and exit codes. The join rejects duplicate keys, unknown fields, floats, wrong pins and files above 1 MiB. Physical imports stay in the standalone board path. For a consented physical record freeze work, clocks, aliases and boundaries before collection, hash each original and the manifest and keep the pin separately. [Extract and independently verify](BOARD.md) before any disclosure. Review rights, timing fingerprints, device IDs and revocation with data owners. Publish only explicitly cleared fields.

### Eight operator questions

1. **Where did resources go?** Two qualified replies each. A uses 36 J and B uses 35 J over 1 s. Demand fixes goodput at two per second. No capacity claim follows.
2. **Who waited?** Peer row 1 arrives at 160 ms. Cutoff moves from 210 to 260 ms, dispatch 260 to 330, first token 350 to 445, completion 500 to 575. Early finishes 70 ms sooner. Inspect the peer's extra 50 ms holding and 20 ms queueing before attributing runtime effects.

![Request stages in milliseconds](../docs/decision-request.svg)

Vertical ticks mark arrival, cutoff, dispatch, first token and finish. The prefill and decode labels represent scripted intervals. Real phase attribution requires synchronized activity records.

3. **What stalled?** No kernel IDs, cache counters or transfer dependencies were captured. Compare activity traces with tracing disabled controls before proposing a memory change.
4. **Can the meter decide?** The 1 J difference is inside the larger 2.3 J absolute control difference. Neither missing endpoints nor late recovery may be discarded.

![Full power boundary](../docs/decision-power.svg)

Samples every 200 ms. Arrivals at 100 and 160, last replies at 500 and 575, recovery included through 1,000. At 200 ms B has used 6.2 J versus 6.0 for A. At the full cutoff B uses less. Deleting the final sample loses coverage.

![Control range and synthetic observer trade-off](../docs/decision-uncertainty.svg)

Six reads cost an assumed 60 µs. Keeping indices 0, 3 and 5 halves this cost but misses 26 W of peak and violates coverage. No process CPU measurement was made.

5. **Is service protected?** Both answers pass, but one peer regresses. Repeat with independently shuffled identities and inspect worst subgroups.
6. **Can recovery be trusted?** No recovery event is present. The following design requires retained checkpoints, deduplication and verified teardown before promotion.

![Proposed failure handling](../docs/decision-recovery.svg)

Freeze new work, recover once, verify the response, then confirm cleanup. An unknown outcome blocks promotion.

7. **What was saved?** At 120 cents/hour, both paid minutes cost two cents. No invoice was observed. Subtract monitoring, migration, recovery and rollout costs once from verified avoided charges.

![Modeled expense waterfall](../docs/decision-bill.svg)

Both runs use the same paid duration. Lower energy alone releases zero billed seconds.

8. **What next?** Repeat matched controls and require a stable effect beyond the control envelope without peer harm. All diagrams come from [the synthetic generator](../tools/draw_decision.py). Run `python -I tools/draw_decision.py --check` to verify them.

### Measuring uncertainty

For one preregistered endpoint, define benefit as reference minus candidate, in integer ticks (such as mJ per matched window). For fixed qualified count divide both effect and bound by that count. With unequal useful work withhold this comparison. Model each difference as a paired effect plus residual variation and differential bias. Use separate nonnegative bounds for bias, resolution, integration, boundary alignment and observer disturbance. Add these conservatively, including both sides. Shared sensors can make the channels agree while both are biased. Never estimate systematic accuracy from their agreement.

The [reader](decision.py) implements `credible_effect`. For n independent exchangeable pairs from the same population with a common median, choose the largest k with 40 × sum(C(n,i), i=0…k−1) ≤ 2ⁿ. The interval from sorted observation k to n+1−k has at least 95% marginal coverage for the median by the two binomial tails. Ties count conservatively. Widen each side by the sum U of the differential bounds. To claim a reduction the lower endpoint must strictly exceed both the worst absolute sham difference and the prespecified practical margin. The smallest eligible observed lower order statistic is max(sham, margin) + U + 1 tick. Six identical independent observations of 12 ticks with U=7, sham=3 and margin=4 give [5,19]. Five are insufficient. See `python -m unittest discover -s tests -p test_decision.py`.

This single-endpoint bound assumes independent units, externally justified bounds and a fixed stopping rule. It does not cover post-selection or multiplicity. Use independent placement contrasts when windows share a device or reference. Unknown terms, too few independent pairs or a tie at the limit withhold the effect. The example has one synthetic contrast. COMPARABLE means matched inputs eligible for further review. Inspect `credibility_mj` separately in JSON. No fixture establishes physical savings.


For paired gross differences in J use Var(B−A) = Var(A)+Var(B)−2 Cov(A,B). Correlation can cancel common offsets but scale error and correlated meter filtering remain. A boundary displacement dt seconds contributes up to peak W × |dt| J per edge when power is bounded. Two counter endpoints each rounded within half a tick give at most one tick of delta error per window. Include clock mapping residuals, sensor lag, integration and phase aliasing separately. Compare changes in cadence and offsets against a synchronized [external reference](../docs/board-power-validation.md). Internal agreement cannot calibrate a common sensor.

Freeze practical margin and bounded systematic uncertainty before testing. Require the lower bound on benefit to exceed both the placebo envelope and practical margin plus systematic uncertainty, with service, qualification, fairness and recovery gates satisfied. A tie withholds. The demo screens controls only. Unknown bias blocks a physical benefit. Use independent pairs across placements with order balance, thermal matching and carryover checks. For planning under independent normal paired differences with known SD s, two-sided 5% size and 80% power, approximate pairs = ceil((2.8s / target)²). For a 1 J target and s of 1 or 2 J, plan 8 or 32 pairs. Two synthetic controls give no confidence interval. Treat estimates as scenarios until an independent pilot supports them.

[Audit board energy](BOARD.md) · [Compare the response and full-window rankings](BOARD.md#when-does-stopping-at-the-final-reply-pick-the-wrong-winner)

**Would you deploy the service that used less energy?** Check the work that arrived on time first. This directory contains an independent draft profile and a standard-library verifier. It requires neither the installed benchmark nor a solver.

[Native C++ reader and differential tests](cpp/README.md) · [Specification](SPEC.md) · [Mathematical coverage](MODEL.md) · [Inputs](cases) · [Expected reports](expected.json) · [Reproduction log](REPLAY.md)

**Have counters and sampled power?** [Audit a board window offline](BOARD.md) with the separate Python and C++ readers. The included control is synthetic.

## Challenge a claim

From the checkout root on Python 3.10+ run the installed [synthetic demo](../tools/useful_work_demo.py) and its [independent reader](../tools/audit_useful_work.py). Use a fresh filename.

~~~sh
python -m pip install .
python -I tools/useful_work_demo.py --out replies.json
python -I tools/audit_useful_work.py replies.json --deadline-ms 550
~~~

**Claim to reject** — B uses 20% less energy so it saves 20% per useful answer. Both scripted services return the correct tokens for every request. Each gets one offer per second starting at zero. Each first token takes 100 ms against a 200 ms limit. The entire 12 seconds count, including idle time.

| Fixed synthetic trace | Gross | Correct and timely | J per qualified answer | All pass? |
|---|---:|---:|---:|---|
| A at 500 ms | 120 J | 12/12 | 10.00 | Yes |
| B at 500 ms | 96 J | 9/12 | 10.67 | No |
| A at 550 ms | 120 J | 12/12 | 10.00 | Yes |
| B at 550 ms | 96 J | 10/12 | 9.60 | No |

| B reply ID | Due (ms) | Delivery (ms) | Elapsed (ms) | 500 → 550 ms |
|---|---:|---:|---:|---|
| 1–9 | 0 to 8,000 in 1,000 steps | due + 400 | 400 | pass → pass |
| 10 | 9,000 | 9,550 | 550 | miss → pass |
| 11 | 10,000 | 10,650 | 650 | miss → miss |
| 12 | 11,000 | 11,750 | 750 | miss → miss |

All A replies take 400 ms. Arithmetic at the original limit gives (96/9)/(120/12) − 1 = +6.67% rounded. The reader prints +6.7%. Reply 10 alone changes under a separate service contract. Rescoring both sides gives −4.0% with two remaining misses. A successful audit confirms failed service. Reject a deployment win under either all-pass requirement. This constructed example says nothing about the prevalence of delays on hardware.

## Implement a compatible reader

1. Start from the [wire dictionary](SPEC.md#normative-wire-dictionary) and [schemas](input.schema.json). Collect a separately frozen synthetic roster, exact answer, scheduled and observed timestamps on the same clock, terminal disposition for every ID and nonoverlapping interval deltas. If the source lacks dispatch, uses multiple attempts, has sub-ms events requiring rounding or contains actual sensor readings, choose another profile. Never infer absent evidence.
2. Verify an expected digest from a trusted separate record before interpreting bytes. For this example the trusted checkout supplies the published test vector pin. For your own evidence preserve the expected hash through a separate trusted channel at collection time. Hashing the suspect file to select its own expected pin defeats the check.
3. Join by ID, check event order, apply both inclusive deadlines from due and evaluate the oracle. Recompute energy independently. Emit the [report shape](output.schema.json) and compare to the kit. The verifier label reference/1 identifies the expected output convention here. Keep your actual tool identity and revision separately.

~~~sh
python -I verification/reference.py verification/cases/boundary.json --pin 08cb4c6d80594f25ba3792edfba34cf7a3dae639c779870baab57d634ee042e4
python -I verification/conformance.py
python -I verification/conformance.py --check verification/expected.json
python -I verification/conformance.py --mutant
~~~

The first answer arrives at 3 ms, finishes at 5 ms and was due at 1 ms. Both limits bind. Input 0 gets 1. One qualified answer for 1,000 mJ gives jqa [1,1], service PASS and decision UNASSESSED. The next command prints **PASS 21 ev-open/1 cases**. The third checks the exchange format using the answer key as a self-test. Replace its argument with your own UTF-8 JSON object keyed by each case filename without extension. For each ID pass the manifest's expected pin to your reader, including the intentionally mismatched [tamper](cases/tamper.json) input. Include rejection reports. Match every field, type and array order. Only object order, equivalent string escapes and whitespace are immaterial. No rounding tolerance. The last command models a strict-deadline counting error and must return 1 with **FAIL mismatch 'boundary'**.

Reference exit 0 means a readable audit, including failed service or a withheld comparison. Exit 1 rejects evidence. Exit 2 means invalid usage, oversized file or read failure. Kit exit 0 means exact match, 1 means a problem. On PIN check the original bytes including line endings. On SUMMARY inspect the actual [false claim](cases/false-summary.json) and recompute from rows. On MISMATCH [compare the contracts](cases/drift.json). [Missing energy](cases/missing.json) still permits a service failure. [Late](cases/late.json) has the same timing and a valid meter.

## Pencil check for pooling

Open [pool.html](pool.html) from the checkout. Select **Two windows**, **Three windows** or **No correct answers**. Each selection loads a compact view of a different public test case. The first two cases have matching window totals for the first 20 ms, but some wrong answers differ. The last case has a smaller roster.

Each reply should equal the input plus one. The first token and the end arrive exactly 2 ms and 4 ms after the due time, so both inclusive limits pass. A wrong value still fails the request. The second and third windows of the three-window case fail the all-replies service rule. The [pooling rule](SPEC.md#ev-pool) retains their energy because the observations are complete.

[Two windows](cases/weighted.json) give 30 J / 3 and 20 J / 1. Their ratios average to 15 but the right pooled result is 50 / 4 = **12.5 JQA**. [A third window](cases/keep-zero.json) contributes 10 J and zero qualified, giving 60 / 4 = **15 JQA**. [All zero-qualified](cases/all-zero.json) gives null. Inspect [pooling tests](../tests/test_open_profile.py) for permutation and meter-loss checks.

Expand **Trace the calculation in Python** to get the command and expected file digest for the selected case. The [reference reader](reference.py) checks each original file against its pin. The chart alone cannot validate the evidence. Run `python -m unittest discover -s tests -p test_pool_view.py` with Node.js installed to compare all three views with the pinned reports and verify the README figure.

## Which verifier applies?

| Public path | Enforced overlap | Important difference or gap |
|---|---|---|
| [Serial traffic](../docs/traffic.md), [installed verifier](../energybench/verify.py) and [audit](../tools/audit_traffic.py) | Pinned folder, serial task order, exact digit, first/finish 500/1,000 ms. Scripted bursts give 180 J / 3 of 9 = 60 JQA | Finish-all drain and closed-loop option. Separate meter screen. Use energy-verify FOLDER --pin PIN with the trusted [published pin](../docs/traffic.md) |
| [Stepping](../tools/audit_step.py) | Tied arrivals, toy tokens, 500/600 ms, 20 J / 2 of 4 = 10 JQA | Exact fixture only, no measured dispatch |
| [Useful work](../tools/audit_useful_work.py) | Joint correctness and 200/500 ms deadlines, fixed synthetic meter | Exact two-service script. Sensitivity changes completion only |
| [Coding](../tools/audit_coding.py) | One verified repaired task, 8 system J including 5 nested board J | No inference deadline gate. JQT only |
| [ev-open/1](reference.py) | [Core obligations and tests](MODEL.md), explicit partial records, contract agreement, disjoint pools | Toy integer answers, synthetic interval sums only. No attempt ledger, sensor screening, signatures or physical claim |

The legacy [aggregate helper](../energybench/traffic.py) accepts declared domains and totals. It cannot establish disjointness or contractual equivalence on its own. These examples test different definitions. Never rank their scores against one another.

## From labels to source citations

[Interactive walkthrough](fireworks.html) · [Fireworks active checkpoint documentation](https://docs.fireworks.ai/fine-tuning/training-api/free-training)

These are the fictional user messages and reference answers we prepared for the Fireworks integration. Each JSON line has two fields. Use both for supervised training on the training split. Send **only input** when evaluating. The reference is the author's key, never a generated answer. All records are now public practice material. Use fresh, sealed cases for future blind evaluation.

|Task|Training rows|Evaluation inputs|What changes|
|---|---:|---:|---|
|[Routing](fw-routing-train.jsonl)|32|[32](fw-routing-eval.jsonl)|Choose calculation, interpretation or review|
|Contrasts|Reuse routing|[64](fw-contrasts-eval.jsonl)|Change a signature, scope or instruction|
|[Archive](fw-archive-train.jsonl)|32|[64](fw-archive-eval.jsonl)|Pick sources among irrelevant records in both orders|
|[Inventory](fw-inventory-train.jsonl)|32|[96](fw-inventory-eval.jsonl)|Interpret unfamiliar language and reversed source letters|

### Evaluation input count · each square represents eight prompts

```text
Routing      ■■■■           32
Contrasts    ■■■■■■■■       64
Archive      ■■■■■■■■       64
Inventory    ■■■■■■■■■■■■   96
```

We used Inkling 2 Small for these tasks and GLM 5.3 Flash for the routing contrasts. The adapter used rank 16, one pass of four eight-example updates and a learning rate of 0.0001. The checkpoint proposed a label or a pair of sources. Local code checked whether those sources support the decision. No service speed, energy or provider comparison follows from this data.

**Why two orders matter.** In a four-source record, reversing the lines moves A to D and B to C. An answer A+B must become D+C. The quantity can match by accident even if both sources are wrong. A review decision must survive either order. The 96 inventory inputs represent 24 situations, each with two fact patterns and two presentations. A separate agent wrote this set without seeing the implementation. Human agreement has not been established.

Run `python -I fireworks_data.py` here to validate splits, labels and reversal pairs locally. No account, external calls or inference needed. The bundle excludes generated responses, session logs, weights, private code and customer records.

## When one answer takes several attempts

A synthetic example for teams comparing retry policies. No physical measurements or changes to the [verification contract](SPEC.md).

~~~mermaid
flowchart LR
  R["One request"] --> A["Attempt 1"]
  A --> F["Result saved"]
  F --> L["Acknowledgement lost"]
  L --> B["Attempt 2"]
  B --> V["Check saved result"]
  V --> C["One response reaches the client"]
~~~

A server can finish computation before the client learns the outcome. Link each attempt to the original request and preserve the original clock. Count a qualified answer once, even if two attempts return the same result.

| Synthetic case | Gross window energy | Correct replies within deadline | Joules per qualified answer |
|---|---:|---:|---:|
| Client receives the original reply | 12 J | 1 | 12 |
| Client receives a verified retry | 15 J | 1 | 15 |
| Client receives a correct reply too late | 18 J | 0 | Undefined |
| Pooled under the same policy | 45 J | 2 | 22.5 |

The three example windows are disjoint and use one policy and contract. Dropping the late window would give 13.5 J per qualified answer. Counting each retry as a new success also understates the cost.

For a real comparison, keep the offered workload fixed. Record the client-visible completion, the number of worker computations and the number of committed effects separately. A missing client receipt leaves delivery unverified. A single committed effect does not establish how many computations ran. Compare costs only after reconciling the billable boundary.
