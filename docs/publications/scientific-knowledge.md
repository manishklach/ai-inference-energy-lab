# From GPU Measurements to Scientific Knowledge: Building an Intelligence Efficiency Research Platform

A serving team changes its scheduler. Tokens per second rise, a dashboard reports lower power, and users still complain about late answers. What would justify changing the production default?

Start by writing down what could make the proposed explanation wrong. A short queue can hide a slower model. A shorter answer can hide an early stop. A board drawing fewer watts can spend longer on each job. A correct scientific record lets a second team test these possibilities without reproducing the original dashboard.

All numbers here are synthetic. They illustrate a review procedure.

## Freeze a question with a denominator

Suppose a task is qualified if a schema validator accepts the result, an independent oracle matches its contents, and both a first-response deadline and a completion deadline hold. Count a timed-out task once. Retain all its attempts and their costs. Freeze the input bytes, tokenizer, model revision, arrival schedule, deadlines, retry policy, precision and the order randomization scheme before testing a scheduler.

| One illustrative block | Reference | Candidate |
|---|---:|---:|
| Submitted tasks | 50 | 50 |
| Generated tokens | 1,200 | 1,500 |
| Elapsed seconds | 12 | 12 |
| Qualified tasks | 40 | 36 |
| Mean board watts over the window | 150 | 140 |
| Board joules | 1,800 | 1,680 |
| Tokens per second | 100 | 125 |
| Board joules per qualified task | 45 | 46.67 |

Both windows begin with the first scheduled arrival and include draining failed attempts. Assume the same exclusive board and suitable instruments. For time-weighted average power P, elapsed seconds T and qualified count Q, compute E = PT and E/Q. Token throughput rose 25%. The candidate spent 6.7% less board energy per window while requiring about 3.7% more per qualified task. A task with an invalid answer contributes to energy and consumes time. Removing its trace would change the question.

For Q = 0, preserve E and report the ratio unavailable. For missing energy, preserve Q. Across unequal blocks distinguish total joules divided by total qualified tasks from an equal-weight mean of block ratios. They weight busy periods differently.

## Build an evidence chain that can fail

```text
Question and controls -> frozen protocol -> attempted runs
                                               |
                                  raw events and meter records
                                               |
                         replayed grades and eligibility checks
                                               |
                       scoped observation -> independent review
                                               |
                          new replication or conflicting result
```

Store the original event bytes with clock domains, model and runtime identities, request and attempt IDs, terminal events and sensor status. Preserve aborted starts. A manifest binds files to digests. A signer attests to a specific result. A reviewer obtains the trusted public key and expected digest separately and rebuilds request accounting, grades and measurement boundaries. Check that deleting a failure, changing a prompt or substituting another meter interval breaks verification.

A signed, reproducible calculation can still depend on a biased meter. Two readings from one device may share an acquisition path. Physical accuracy needs a suitable reference with matching electrical scope, timestamps and stated uncertainty. See [independent verification](verification.md) and [the three layers of truth](three-layers-of-truth.md).

## Locate the delay before assigning energy

Imagine a request scheduled at 0 ms, dispatched at 180 ms and first seen by the client at 220 ms. With a 150 ms budget it was late before dispatch. A perfect prefill kernel could not have rescued this particular schedule. The remaining 40 ms might include input transfer, runtime queueing, execution and transport.

Record direct runtime spans when available. Cross-check timestamp domains before subtracting events. For K individually delivered tokens, the stream rate after first delivery is (K − 1)/(last − first) in seconds. A single-token answer has no such interval. A chunk of text may contain multiple tokens. Avoid inventing event timestamps inside a chunk.

A useful test crosses short and long inputs with short and long outputs. Add mixed arrivals only after checking the isolated workloads. If prefill overlaps another stream's decode, charging the entire board interval to both doubles the energy. A longer prefill-heavy window can establish the cost of that workload mix while leaving individual phase joules unknown. See [phase boundaries](phase-energy.md).

## Match architectures and decisions

For each configuration save the documented layer types, active expert policy where exposed, precision, memory limits and operator support. A recurrent state and an attention cache have different storage requirements. Allocated memory alone cannot reveal bytes transferred. Inspect actual fallback events before treating two runtimes as interchangeable. Compare generated tokens against one another and separately against the task oracle. An early numerical difference may leave a valid structured answer unchanged.

A scheduler trace should include the observable queue state before dispatch, allowed actions, chosen action, policy revision and subsequent outcomes. Record the selection probability only if known. If a policy always takes one action at a given queue depth, its logs cannot reveal the outcome of the untried alternative at that depth. A fitted reward model can extrapolate, but the extrapolation needs validation. Use [controlled policy evaluation](rl-inference-energy.md) before making recommendations.

## When a frontier is defensible

Keep quality, latency, throughput, memory, energy and cost separate. First remove configurations that violate mandatory compatibility or quality requirements. Among comparable configurations one dominates another if it is no worse on every selected dimension and better on at least one. Missing energy blocks an energy-aware dominance claim. A service-only frontier can still be informative when labeled accordingly.

The table above gives one paired observation. To study repeatability, randomize AB and BA across independent allocation groups, keep the same task mix, and report paired differences and uncertainty at the assignment level. Samples from a single power trace cannot substitute for independent runs. Preserve original scope and append a linked revision if a new driver reverses the result.

A useful follow-up asks whether any reduction in cost persists when the quality threshold, user arrival distribution and device placement change independently. Until then, restrict the conclusion to the tested conditions.

[Publication index](README.md) · [Evaluation workflows](README.md#evaluation-workflows) · [Dataset design](research-ready-datasets.md)
