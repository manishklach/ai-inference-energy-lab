# From task contract to a verifiable efficiency claim

After installation run `python -I tools/step_demo.py steps.json` and `python -I tools/audit_step.py steps.json`. Follow [scheduled stepping](traffic.md#scheduled-stepping) for schema, controls and the separate task-level boundary.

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
