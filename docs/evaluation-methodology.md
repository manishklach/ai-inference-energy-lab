# From task contract to a verifiable efficiency claim

After installation run `python -I tools/step_demo.py steps.json` and `python -I tools/audit_step.py steps.json`. Follow [scheduled stepping](traffic.md#scheduled-stepping) for schema, controls and the separate task-level boundary.

## From a smoke test to a claim

A server can answer a prompt and still miss every service deadline. Track each offer, including rejected or late requests, against the original arrival clock. A visible answer starts at the first non-whitespace answer content. An internal generation event does not satisfy this deadline.

```mermaid
flowchart LR
    A[Qualification] --> B{Device and meters valid?}
    B -->|No| H[Withhold]
    B -->|Yes| C[Fixed arrivals and deadlines]
    C --> D[Retain successes and misses]
    D --> E[Replay raw events and energy]
    E --> F{Matched controls and agreement?}
    F -->|No| H
    F -->|Yes| G[Scoped comparison]
```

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
