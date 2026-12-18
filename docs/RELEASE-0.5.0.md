# v0.5.0 · What did a joule buy?

**Synthetic CPU experiment.** Service B uses 20% less energy than A, yet each correct, on-time answer costs **6.7% more**. Follow the twelve requests to see why the ranking reverses.

![A qualifies all twelve answers. B misses the deadline for IDs 10, 11 and 12.](figures/useful-work.svg)

## Reproduce the reversal

Use Python 3.10 or newer in a clean virtual environment at the checkout root. Choose a fresh output path. After installation the example runs offline without model weights or GPU drivers.

~~~sh
python -m pip install .
python -I tools/useful_work_demo.py --out work.json
python -I tools/audit_useful_work.py work.json
python -I tools/audit_useful_work.py work.json --deadline-ms 550
~~~

| Service | Gross simulated energy | Correct | Qualified at 500 ms | Joules per qualified answer |
|---|---:|---:|---:|---:|
| A | 120 J | 12/12 | 12/12 | 10.00 |
| B | 96 J | 12/12 | 9/12 | 10.67 |

Each service receives one request per second for twelve seconds. Both return every first token in 100 ms, within the 200 ms limit. B finishes requests 10, 11 and 12 in 550, 650 and 750 ms. Those late replies consume energy, as do the gaps between arrivals and the final idle tail. Keep all of it in the numerator. Relative to A, (96/9)/(120/12) − 1 gives the 6.7% increase before display rounding.

**Change one assumption.** At 550 ms only request 10 changes status. B now costs 96/10 = 9.60 J per qualified answer, 4% below A. The auditor retains the frozen result. Rescoring cannot establish how queues or retries would respond to a changed service contract.

## What the verifier checks

The [independent reader](../tools/audit_useful_work.py) checks a pinned SHA-256 digest, reconstructs arrivals and token events, applies the answer and timing rules, and compares counter energy with the integrated power samples. Both represent the same simulated window. [Try a disposable tamper test](traffic.md#try-to-break-it) or [submit a counterexample](../CONTRIBUTING.md#challenge-the-score).

## Three companion controls

```sh
python -I tools/demo.py trial
python -I tools/step_demo.py ../scheduled.json
python -I tools/audit_step.py ../scheduled.json
python -I tools/audit_coding.py examples/coding/task.json
```

| CPU control | Expected result | Interpretation |
|---|---|---|
| Scheduled trace | 2/4 qualified, 10 simulated J per qualified answer | Failures and idle time consume the same gross budget |
| Coding repair | 1 verified task, 8 simulated J per task | Includes the failed attempt and 5 nested GPU J |
| [Previous traffic fixture](traffic.md) | 3/9 qualified, 60 simulated J per qualified answer | Different workload, unsuitable as a speedup baseline |

## Changes and migration

- **Pooled energy.** The [aggregation helper](../energybench/traffic.py) rejects malformed counts, nonfinite or negative energy, and overflow. Supply disjoint, comparable windows. A valid window with zero successes still contributes its energy. Missing eligibility or zero total qualifications withholds the pooled score.
- **Measurement reliability.** Contradictory meter summaries withhold eligible energy. The [evidence ledger](research-progress.md#what-can-you-verify) separates runnable simulations, historical observations and open research. The [roadmap](product-roadmap.md) connects these checks to applications, models, serving and accelerator measurement.

- Preserve burst defaults and the [memory lab](../README.md#memory-intelligence). Add fixed spacing and seeded release offsets. Report due-to-token and due-to-completion times independently of runtime submission.
- Keep completion, oracle correctness, deadline compliance and meter eligibility separate. Pool gross eligible joules over all qualified answers. Undefined denominators and invalid measurements withhold the efficiency value.
- [Independent step reader](../tools/audit_step.py) checks the pinned teaching control. [Coding replay](../examples/coding/README.md) links edits, failures, verification and terminal success. Neither executes arbitrary submitted code.
- See [migration and observable timestamps](traffic.md#migration-and-physical-limits) and [public evidence scope](research-progress.md#public-claim-ledger). First internal execution can be unavailable. A synchronous step cannot be preempted by this scheduler.

## Verification and rollback

Run `python -m unittest discover -s tests` and `python -I tools/check_docs.py`. See the [review record](platform-review.md) for fixture and diagram checks. No independent physical calibration, real agent competence, training or observed GPU performance is established. For rollback install the previous v0.4.0 tag in a clean environment and keep stepped traces with their matching reader.
