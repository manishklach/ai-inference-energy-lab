# What would change your inference deployment decision?

A service needs a typed count. A candidate uses less board energy in a test. Before rolling it out, ask which observation would overturn that conclusion.

## Three ways to interpret the same attractive number

Run `python tools/discovery_example.py` with Python 3.11 from the repository root. The fixture is entirely synthetic. Its token check illustrates the harness and its separate response check illustrates an application contract. These are separate controls without a tokenizer binding. A production verifier must bind both to the same response.

A two-second reference window at 10 W costs 20 J. A second window with two 7 W endpoints gives 14 J by trapezoidal integration. The example assumes constant power between endpoints. Arbitrary real power streams require sampling and resolution checks.

|Candidate observation|What can we conclude?|Next discriminating test|
|---|---|---|
|Count is a string|14 J spent, zero qualified answers, ratio undefined|Test typed output including duplicate keys|
|Correct integer, final sample lost|Service can pass, energy is unknown|Require a sample beyond the last counter and bound internal gaps|
|Correct integer and both endpoints|Synthetic difference of 6 J per answer|Repeat in balanced order on independent installations|

For a real batch, divide gross window energy by the number of qualified tasks, including energy spent on unsuccessful attempts. Match offered load, time boundary and latency requirements. Test the evaluator on human-labeled counterexamples before accepting open-ended summaries. A citation alone cannot establish that a document supports the answer.

## Isolate the cause before optimizing

Suppose a service restores attention state from a host buffer. Draw the path before asking where to optimize.

~~~text
disk read -> host allocation -> first write -> transfer -> device cache -> decode
             |                 |              |
             allocator log     faults         copy and wait events
~~~

Compare fresh allocation with reuse at fixed size, then vary first-touch strategy under the same thread budget. Measure preparation once per pool and record each subsequent encounter. If extra preparation costs S seconds and reuse saves d seconds per encounter, the first possible time break-even is ceil(S/d) for positive d under a constant saving. For S = 0.6 and d = 0.04, that is 15 encounters. Savings below zero never recover setup. Changing concurrency or eviction frequency invalidates this simple model.

A lower first-token delay can reflect shorter queueing. It cannot separate prefill from cache restoration. Record runtime phase boundaries and synchronization. Compare a resident control, a host copy, then a verified storage-backed path. Logical KV bytes do not measure cache misses or link traffic. A board sensor misses much of the host work. Require a system reference before attributing net savings across storage, CPU and accelerator.

## Verification and limits

Pin workload, expected behavior, implementation, device identity and raw events. Have a second process recompute the decision from signed inputs with an independent trust anchor. Retain incomplete windows. Compare timing separately from energy. Validate any prediction on an unseen allocation, report range misses and withhold recommendations outside tested conditions.

See the [phase measurement design](phase-energy.md), [memory boundaries](memory-boundaries.md), [storage experiments](storage-to-silicon.md), [evaluator methodology](../evaluation-methodology.md) and [verification guide](verification.md). The next question is whether the apparent advantage survives realistic arrival gaps, a different host quota and a complete electrical boundary.
