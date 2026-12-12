# From GPU Execution Traces to Research-Ready AI Infrastructure Datasets

Two systems can deliver the same average tokens per second while serving entirely different workloads. One can also miss a deadline before emitting its first token. What evidence would let another engineer reconstruct the difference?

### Start with the observation

Consider a synthetic request arriving at 100 ms on a client monotonic clock. The first token arrives at 135 ms, the second at 145 ms and a terminal message at 170 ms. Time to first token is 35 ms. The only token-to-token gap is 10 ms. The final 25 ms belongs to completion delivery. A parser that treats the terminal packet as a token silently changes the tail statistic. When an event carries several tokens, its timestamp measures delivery of that group. Recovering separate generation times requires a different instrument.

### Preserve the chain from execution to label

Keep a versioned workload description, request and attempt identifiers, runtime identity and original event order. Store a derivation separately with units, clock domain, source digest and evidence locator. A second implementation can then revisit the terminal-event decision. The W3C provenance model distinguishes entities, activities and responsible agents; these map naturally to a capture, a replay operation and its producer. [W3C PROV-DM](https://www.w3.org/TR/prov-dm/)

A checksum lets a reviewer recognize a particular capture. It cannot demonstrate that a timestamp came from the intended client, that a GPU power sensor was calibrated or that an allocation delivered the requested hardware. Each requires its own control or independent evidence.

### Keep failed executions in the denominator

Suppose four synthetic deployment attempts include one context-creation failure. The three successful attempts can contribute latency observations. All four belong in the startup-reliability assessment. Assigning the failure a zero latency rewards a broken deployment. Discarding it entirely inflates reliability. Represent it as a terminal deployment outcome with an absent request-level measurement.

### Turn traces into evaluation cases

An AI lab can freeze the event sequence above as a parser fixture, remove its terminal packet for an incomplete-stream control, then require both cases to grade correctly. For prediction, freeze what the scheduler knew at arrival. Final queue duration and output length can be valuable labels while leaking future information if passed into an admission model. Reserve complete allocations and repeated prompt families for holdout. A test involving one board can reveal a reproducible defect while supplying little evidence about a fleet.

For a semiconductor team, the same arrivals and lengths can drive a queue simulator. Use measured service events to check predicted latency distributions under the observed workload. Investigating a discrepancy may require cache counters, memory traffic or kernel timelines absent from the trace. Distinguish a simulator fitted to one deployment from a design validated against independent hardware. Standard benchmark scenarios can help specify workload boundaries. [MLCommons inference benchmarks](https://mlcommons.org/benchmarks/inference-datacenter/)

### Bound the energy claim

Declare the energy boundary, meter window, sampling cadence and qualification rule. If a trace ends before idle recovery, the complete cost of an intermittent service may be unknown. If two counters agree at board level, host power and cooling remain outside that measurement. Useful work per joule requires both a trusted numerator and a defensible energy denominator.

An external reviewer should be able to reconstruct a label, recover a recorded failure and identify a claim the evidence cannot answer. See the [research dataset guide](../research-datasets.md) for research uses and access conditions.
