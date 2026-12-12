# Building a Reproducible Release Gate for AI Inference Infrastructure

Should a service roll out a faster scheduler if one customer receives an
incomplete answer? This article uses a synthetic translation service and an
absolute service contract. Every number below is invented for illustration.
There are no hardware measurements or customer traces.

## Write down what would stop the deployment

Suppose a translation API returns a JSON array of translated strings with
one entry for every input. A response can parse successfully and still omit
the last item. Freeze three independent checks before testing.

1. Require the requested language, schema and original item count. Use
   reviewed reference answers for unambiguous examples. Route ambiguous
   semantic disputes to review. An exact string match alone would penalize
   many acceptable translations.
2. Require the first visible text by 400 ms and every subsequent visible
   chunk within 150 ms. A network chunk can contain several model tokens.
   Report chunk timing unless token boundaries are observable.
3. Count a task only when it passes both checks and has a successful terminal
   event. Preserve timeouts, cancellations and failed attempts.

Include input bytes or an approved reconstruction, request IDs, scheduled
arrivals, tokenizer and checkpoint revisions, decoding settings, retry budget,
cache state, runtime identities and allowed differences in a versioned plan.
Have the release owner approve its digest before launching either arm.
A candidate cannot select its own tests.

## Compare policies under offered load

Use the same arrival times for one and two client workers. Start the clock at
scheduled arrival so a queue cannot make service look fast by delaying the
timer. Keep a second timestamp for dispatch. In a closed-loop test a faster
client can change arrival rate, which answers a different question.

| Synthetic five-second window | Serial | Parallel | Parallel with a dropped item |
|---|---:|---:|---:|
| Scheduled tasks | 20 | 20 | 20 |
| Correct and complete | 20 | 20 | 19 |
| Within both time limits | 20 | 20 | 20 |
| Qualified tasks per second | 4 | 4 | 3.8 |
| Decision under an all-tasks rule | Valid control | Pass | Regression |

The second column cannot establish spare capacity. Both policies simply kept
up with offered load. The last column would pass a latency-only check.
An absent record for task 20 is a different problem from an observed
incorrect response. Without that record the decision is insufficient evidence.
Neither condition should trigger promotion.

For noisy performance gates, repeat independent windows in balanced order,
pair by workload and report uncertainty on paired differences. Predeclare a
material regression margin and what to do when the interval crosses it.
Twenty requests in one window are not twenty independent experiments.

## Keep the energy claim separate

If the parallel arm has 20 qualified tasks and an eligible 600 J board
window, the descriptive ratio is 30 board J per qualified task. Count that
window once even when requests overlap. If a sensor is missing for part of
the run, retain the service verdict and withhold the ratio unless a coverage
rule established beforehand permits it. A control measured at the wall cannot
serve as a board-level energy baseline. Agreement between two readings from
one device does not establish independent calibration.

See [window selection](board-energy.md) and [denominators](useful-answer.md).

## Make the second machine do the work

~~~text
reviewed workload + release policy
              |
       capture both arms
              |
 raw events -> signed file inventory -> sealed decision
              |                              |
              +------ clean verifier <-------+
                           |
                recomputed release verdict
~~~

A verifier needs the approved plan digest, trusted evaluator revision and
public keys through a channel independent of the evidence download. Reject
duplicate IDs before joining records. Reconstruct the attempt graph, terminal
statuses, correctness checks, clock deltas and eligible energy from raw
observations. Compare the recomputed canonical report with the signed bytes.
A valid signature alone cannot detect a shared grading bug.

Test the verifier itself. Delete one terminal event, replace a public key,
change a deadline, replay a stale run and inject one deliberately wrong
translation. The first four should block verification. The last should
produce a valid, signed regression when captured honestly.

A practical rollout starts in shadow mode. Track false alarms and disputed
labels before turning a check into a blocking policy. Preserve the original
evidence when a grader changes and issue a separately versioned assessment.
For further detail see [independent verification](verification.md).

