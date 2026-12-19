# Which accounting claims survive a challenge?

Start with [EV-QUAL](SPEC.md#ev-qual). A returned answer has to pass both upper bounds, including equality. Inspect [window in the reference](reference.py), [the boundary fixture](cases/boundary.json), [the one-ms miss](cases/late.json) and [the differential test](../tests/test_open_profile.py). Changing ≤ to < loses a qualified reply. The checker requires that witness.

## Reproduce

Run at the checkout root. M and T require only the Python standard library. For S use a separate disposable Python environment and install the pinned solver before disconnecting. No solver is imported by the package or reference.

~~~sh
python -I verification/model.py
python -m unittest discover -s tests -p test_open_model.py
python -m pip install -r verification/requirements-formal.txt
python -I verification/prove.py
~~~

[Recorded output](checks.txt) concatenates M and S in that order. Regenerate with the two script commands, redirecting the first with > and the second with >> to a fresh file. Compare text with LF normalization. Exact models can vary across solver builds. The recorded build uses Z3 4.13.4. [M source](model.py) · [T regression tests](../tests/test_open_model.py) · [S equations](prove.py).

## Bounds and checks

M explores two distinct IDs, both due at 0, horizon 2 ms, both limits 1 ms, input 0, one 1,000 mJ interval. Enumerate every choice of ID, seven actions and absolute time 0, 1 or 2 ms. Time cannot decrease globally. From scheduled, admit then dispatch then first then right or wrong. From scheduled also permit canceled or unserved. Terminal states have no successors for that ID. Any prefix may stop. No fairness or liveness assumption.

Breadth-first search merges only identical pairs of full per-ID histories. Equal-time interleavings can converge. No coarser pruning. At every state, project terminal rows and compare count, service, missing IDs and exact JQA to the reference. A violation raises with a shortest action sequence of (zero-based ID, action, ms). Replay from ((),()) with step. The 3,136 states have 4,464 legal edges, 127,248 rejected choices and maximum depth 8. Service counts are 25 PASS, 2,511 FAIL and 600 UNKNOWN. These are state counts, never frequencies of real failures.

S checks each row below using mathematical integers and Booleans. Each named check first requires SAT for a legal example on the relevant branch. Then it drops the witness restriction and requires UNSAT for assumptions AND negated property. SAT there prints a counterexample. UNKNOWN, timeout (5 s per query) or infeasible witness fails the run. A count-only mutant has a SAT duplicate witness. Its UNSAT query asks whether **equal** IDs in a two-slot roster could still cover both IDs.

| Rule and falsifier | Domain and method | Result and regression | Limit |
|---|---|---|---|
| [EV-CONSERVE](SPEC.md#ev-conserve) excess qualified or missing identity | S BOUND, COUNT-ONLY. Two IDs in {0,1}, two indicators, second arbitrary | UNSAT each · [duplicate](cases/lost-id.json) | Fixed cardinality |
| EV-CONSERVE second terminal | S TERMINAL. Stage 0→1→2→3→4 or 0→5/6. M, T | UNSAT · [cancel](cases/canceled.json) | No retry path |
| [EV-TIME](SPEC.md#ev-time) and EV-QUAL early dispatch, wrong or late pass, exact miss or loss after relaxation | S QUAL, EDGE, RELAX. Ordered nonnegative due, dispatch, first, end. 0 ≤ TTFT limit ≤ completion limit. Add nonnegative slack to completion only. Oracle and returned flags arbitrary | UNSAT each · [exact](cases/boundary.json), [late](cases/late.json), [wrong](cases/wrong.json), [first](cases/slow-first.json) | Fixed facts. Chronology is a premise, checked separately by [reversed](cases/reversed.json) |
| [EV-ENERGY](SPEC.md#ev-energy) ratio available without eligible meter or qualified work, missed service erased | S ZERO, METER, SERVICE. Nonnegative energy and Q. Denominator sentinel 0 iff unavailable. Service conjunction independent of meter | UNSAT each · [missing](cases/missing.json), [zero](cases/all-zero.json) | Eligibility is an input |
| [EV-POOL](SPEC.md#ev-pool) changed sums or non-increasing cost with positive waste | S POOL, TAIL. Three disjoint comparable nonnegative pairs, all permutations, both groupings. For Q>0, (G+tail)Q > GQ | UNSAT each · [weighted](cases/weighted.json), [waste](cases/keep-zero.json) | No floating arithmetic |
| EV-POOL duplicate charge accepted | S OVERLAP. Two nonnegative offsets, same positive horizon | UNSAT · [repeat](cases/overlap.json) | Assumes honest epoch |
| [EV-ID](SPEC.md#ev-id), [EV-COMPARE](SPEC.md#ev-compare) savings allowed despite contract drift | S WORKLOAD, SCOPE. Both individual audits pass, arbitrary integer contract and scope labels | UNSAT each · [drift](cases/drift.json) | Equality abstraction. Other scopes rejected at profile entry |
| [EV-PROVENANCE](SPEC.md#ev-provenance) changed bytes accepted | Kit and implementation test only | [tamper](cases/tamper.json) rejected | Requires trusted pin |

M and T require four counterexamples. Strict completion excludes latency 4, allowing one extra millisecond admits 5, IDs [0,0] defeat length-only matching, and naive averaging gives 15,000 instead of 12,500 mJ per qualified answer. [Public differential](../tests/test_open_profile.py) checks 81 combinations of IDs, timing and answers, both scripted services at both deadlines, and permutations of the pools. The stepping harness does not report actual device start in this fixture. The projection sets synthetic dispatch to admission only to compare the common scoring equations. It cannot infer dispatch latency.

Model implications, bounded trace exploration and software tests have different coverage. No proof connects every deployed code path to the equations. None establishes truthful collection, physical replication, calibration, causal attribution or future workload behavior.
