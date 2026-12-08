# How to verify an inference energy claim independently

Suppose a report claims lower energy per completed answer with unchanged quality. What would a second engineer need to establish that conclusion? Recomputing arithmetic is the first test. The harder test is deciding whether the two workloads served comparable answers within comparable boundaries.

~~~mermaid
flowchart LR
    manifest[Identity and manifest] --> meter[Reconstruct board joules]
    manifest --> outputs[Check outputs and finishes]
    manifest --> clocks[Check arrival and delivery times]
    meter --> pairs[Join matched trial blocks]
    outputs --> pairs
    clocks --> pairs
    pairs --> decision[Effect interval and eligibility]
~~~

## Keep the arithmetic replay separate from the scientific decision

1. Identify the run, model revision, tokenizer, input hashes, device, meter domain, engine settings and timing boundary. Verify artifact hashes before parsing. A checksum can detect altered bytes. It cannot establish that a reported sensor measures the intended domain.
2. Recompute joules from original readings and timestamp units. Check for counter decreases, sample gaps, duplicates, truncated windows and missing finishes. Preserve an exclusion reason for each affected run.
3. Join requests by stable ID. Compare token sequences and finish reasons for deterministic workloads. For stochastic generation, declare a quality test and sample design before acquisition. A shared seed alone does not establish comparable realized outputs across runtimes.
4. Compute a difference per randomized control/treatment block and report its interval. Preserve blocks that miss service targets. Several streams sharing one GPU window cannot each be counted as an independent energy observation.

A useful adversarial fixture supplies a lower-energy run that silently truncates its answer. The numerical replay should recover the reported joules and the scientific verifier should reject eligibility. Another fixture duplicates a meter entry with a fresh sequence number but the same timestamp. A parser that merely counts samples will miss the loss of time coverage.

## What public evidence demonstrates

The existing public correctness example shows why operation count and token parity deserve separate checks: a change to the verification path affected output exactness for its tested prompts. That observation motivates the gate. It is not an energy comparison, and it cannot establish parity for other inputs. Use the public harness's finish handling as a starting point when defining a request-level verifier. [Published correctness example](../../README.md#findings-from-gpu-inference-lab) · [Public harness](../../harness.py)

For hardware teams, a replayable difference is a candidate for attribution to compute, memory or scheduling. Assignment to a specific subsystem requires its own intervention. Report a confidence interval crossing zero, or a correct arithmetic replay with ineligible outputs, as a useful outcome.

**Open question.** Would a second implementation, written from the meter specification alone, reach the same decision on malformed as well as valid traces? Include both in a conformance corpus. [Related: dataset design](accelerator-data.md)
