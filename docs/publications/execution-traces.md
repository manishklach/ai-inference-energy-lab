# From AI Execution Traces to Verifiable Intelligence Efficiency Research

A client times out, retries, receives an answer and passes an output check. A server dashboard counts two completions. An energy analyst sees one power trace. How many tasks did the deployment solve, and which work belongs in its energy bill?

This article uses a synthetic trace to show how to reconstruct an answer. The central design decision is the identity of the unit being counted. Keep the logical task, its attempts, the runtime work and the measured electrical interval distinct.

## Start with the join keys

Assume a service has one exclusive accelerator. Task A needs an answer by 900 ms. Task B has a 500 ms budget starting at its arrival. Both have a deterministic output oracle. The following times use one synthetic clock.

| Task | Attempt | Arrival | Dispatch | First client event | Terminal evidence |
|---|---|---:|---:|---:|---|
| A | 1 | 0 ms | 20 ms | Missing | Client timeout at 300 ms, worker ends at 470 ms |
| A | 2 | 310 ms | 340 ms | 510 ms | Correct response at 750 ms |
| B | 1 | 100 ms | 450 ms | 540 ms | Correct response at 640 ms |

A qualifies once, 750 ms after its original arrival. B takes 540 ms to finish and misses its deadline by 40 ms. Both returned answers are correct. The ledger contains two tasks, three attempts and one qualified outcome. A left join from scheduled tasks keeps a missing response visible.

For every attempt, store the logical task ID, attempt index, client request ID and associated worker IDs. Include a route change or fallback as an event. A batch may contain several requests, and one request may span several batches. Preserve this many-to-many relationship rather than choosing a single parent for shared work.

```text
Task A -> attempt 1 -> timeout         worker completion
       -> attempt 2 -> output check -> task verdict
Task B -> attempt 1 -> output check -> task verdict
               |            |
               +-- shared measurement window --+
                              |
                   qualification denominator
```

Use [OpenTelemetry spans and links](https://opentelemetry.io/docs/specs/otel/trace/api/) for operational navigation. Retain native clock readings and original export bytes separately. A monotonic tick has no Unix origin. If two hosts cannot be aligned within the error budget, report within-host durations and leave the cross-host interval unknown.

## Check the meter once per window

Suppose a board meter advances from 801 J to 981 J during a one-second serving interval. A sample integral yields 174 J. The relative discrepancy is 6/180, about 3.33%. A hypothetical 5% agreement screen passes. Shared sensor dependencies, missing endpoints or an incorrect electrical boundary could still invalidate the measurement.

If coverage and the declared counter method are accepted, the illustrative board estimates are 180 J per qualified task and 90 J per submitted task. The worker completing after the timeout consumed resources. Its work remains in the window. Assigning 180 J to each overlapping attempt would turn a single measurement into 540 J.

Keep the trace of reported sensor values, units, native status and entry and exit times. A missing value, an explicit zero and an unsupported field have different meanings. The [read-only coverage example](../../tools/gpu-dvfs-observatory/README.md#offline-coverage) illustrates this distinction. Retain the time spent collecting measurements as its own experimental variable.

## Separate phase, queue and delivery

B spent 350 ms waiting for dispatch and another 90 ms before its first client event. The second number includes any internal waiting, computation and delivery. Neither number identifies the prefill kernel. Use [runtime metrics](https://docs.vllm.ai/en/latest/usage/metrics/) to locate a candidate bottleneck and a separately authorized [timeline capture](https://docs.nvidia.com/nsight-systems/UserGuide/index.html) to test the explanation.

If the runtime emits one chunk for several tokens, the client can measure the gap between chunks. Dividing that gap evenly among tokens invents a timing distribution. Retain the number of token IDs in every event. Report a token-latency percentile only for events that support it.

Even a precise phase timeline cannot separate the watts of concurrent prefill and decode kernels. Record the overlap. Test longer phase-heavy workloads with matched controls if meter resolution is too coarse. Withhold phase joules where attribution remains ambiguous.

## Turn a failure into a testable claim

For A, the first reliable error label is a client timeout. A late worker completion rules out the claim that no work ran. It does not identify the cause of the timeout. Queue contention, delivery delay and cancellation handling are competing explanations. A focused follow-up could vary only cancellation propagation and measure work that continues after disconnect.

An independent reviewer should try these negative controls.

1. Drop the first attempt. The attempt count must disagree with the dispatch ledger.
2. Replace B's arrival with its dispatch time. The apparent completion latency falls to 190 ms. The verifier must reject the changed boundary.
3. Connect the meter to another device and recompute all file hashes. Device identity must still fail.
4. Remove the worker terminal event. The client timeout remains observable, while any claim about worker completion loses support.

Signatures identify the signed bytes. Rebuilding relations from original records tests whether those bytes describe the same experiment. Keep grader false positives, false negatives and abstentions on human-reviewed examples separate from performance on a held-out workload. A perfect score on four examples cannot validate a deployment.

## Decide what can be learned

A retry is a policy action. Record what the controller could observe before acting, options it was permitted to take, the selected action and its probability if actually logged. Attach the final qualification to the task, together with attempt-level time and failures. Keep shared board energy at its original scope. This prevents a learner from receiving two completion rewards for A or treating future information as an input.

The trace shows what happened under one retry policy. It cannot tell us how often the first attempt would have satisfied the user under a different timeout. Freeze the alternative policy and compare it across independent traffic groups before recommending deployment. Keep all attempts and related traces in one evaluation split.

A defensible finding names the workload, policy, measurement boundary, missing evidence and a test that could overturn it. Link subsequent replications and contradictory results to the original record. For the broader publication process see [the scientific knowledge workflow](scientific-knowledge.md) and [independent verification](verification.md).
