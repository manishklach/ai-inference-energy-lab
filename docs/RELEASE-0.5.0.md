# v0.5.0 candidate · Scheduled inference and verified useful work

This release candidate adds scheduled arrivals to the stepped engine and a complete coding-task replay. The demonstrations below are synthetic. No hardware efficiency claim follows from their values.

## Unreleased changes for review

The [synthetic deadline example](traffic.md#what-did-a-joule-buy) adds a pinned replay and a hypothetical deadline. Pooled JQA now rejects malformed values and overflow before returning an undefined result. The three candidate controls below keep their original contracts. These additions are outside published tags.

## Run from the repository root

Use Python 3.10 or newer in a clean environment and a fresh output path.

```sh
python -m pip install .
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

- Preserve burst defaults and the [memory lab](../README.md#memory-intelligence). Add fixed spacing and seeded release offsets. Report due-to-token and due-to-completion times independently of runtime submission.
- Keep completion, oracle correctness, deadline compliance and meter eligibility separate. Pool gross eligible joules over all qualified answers. Undefined denominators and invalid measurements withhold the efficiency value.
- [Independent step reader](../tools/audit_step.py) checks the pinned teaching control. [Coding replay](../examples/coding/README.md) links edits, failures, verification and terminal success. Neither executes arbitrary submitted code.
- See [migration and observable timestamps](traffic.md#migration-and-physical-limits) and [public evidence scope](research-progress.md#public-claim-ledger). First internal execution can be unavailable. A synchronous step cannot be preempted by this scheduler.

## Verification and rollback

Run `python -m unittest discover -s tests` and `python -I tools/check_docs.py`. See the [review record](platform-review.md) for fixture and diagram checks. No independent physical calibration, real agent competence, training or observed GPU performance is established. For rollback install the previous v0.4.0 tag in a clean environment and keep stepped traces with their matching reader.
