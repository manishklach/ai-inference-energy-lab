# EnergyEval verification kit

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

[Two windows](cases/weighted.json) give 30 J / 3 and 20 J / 1. Their ratios average to 15 but the right pooled result is 50 / 4 = **12.5 JQA**. [A third window](cases/keep-zero.json) contributes 10 J and zero qualified, giving 60 / 4 = **15 JQA**. [All zero-qualified](cases/all-zero.json) gives null. Inspect [pooling tests](../tests/test_open_profile.py) for permutation and meter-loss checks.

## Which verifier applies?

| Public path | Enforced overlap | Important difference or gap |
|---|---|---|
| [Serial traffic](../docs/traffic.md), [installed verifier](../energybench/verify.py) and [audit](../tools/audit_traffic.py) | Pinned folder, serial task order, exact digit, first/finish 500/1,000 ms. Scripted bursts give 180 J / 3 of 9 = 60 JQA | Finish-all drain and closed-loop option. Separate meter screen. Use energy-verify FOLDER --pin PIN with the trusted [published pin](../docs/traffic.md) |
| [Stepping](../tools/audit_step.py) | Tied arrivals, toy tokens, 500/600 ms, 20 J / 2 of 4 = 10 JQA | Exact fixture only, no measured dispatch |
| [Useful work](../tools/audit_useful_work.py) | Joint correctness and 200/500 ms deadlines, fixed synthetic meter | Exact two-service script. Sensitivity changes completion only |
| [Coding](../tools/audit_coding.py) | One verified repaired task, 8 system J including 5 nested board J | No inference deadline gate. JQT only |
| [ev-open/1](reference.py) | [Core obligations and tests](MODEL.md), explicit partial records, contract agreement, disjoint pools | Toy integer answers, synthetic interval sums only. No attempt ledger, sensor screening, signatures or physical claim |

The legacy [aggregate helper](../energybench/traffic.py) accepts declared domains and totals. It cannot establish disjointness or contractual equivalence on its own. These examples test different definitions. Never rank their scores against one another.
