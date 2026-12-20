# Silicon Intelligence

## Diagnostic boundaries

| Investigation | Observe | What still needs a controlled test |
|---|---|---|
| SI-01 | Identity, partition and sensor availability | Unsupported fields stay missing |
| SI-02 | Native counter and timestamped watts | External reference and boundary error |
| SI-03 | Error events joined to affected requests | Recoverability under injected offline faults |
| SI-04 | Correlated launch and copy intervals when available | Trace loss, overhead and dependency before calling a copy redundant |
| SI-05 | Tail power and state transitions | Matched loaded idle and tracing disabled controls |

[Replay the boundary](../verification/README.md#trace-to-decision). A host gap cannot locate a silicon stall. Future native activity collection must carry clock uncertainty. DVFS remains prospective and requires separate safety and performance validation.

[Vision](vision.md#silicon-intelligence) · [Research roadmap](research-roadmap.md#silicon-intelligence) · [Product roadmap](product-roadmap.md#silicon-intelligence)

**Research plan · 19 December 2026.** Our goal is to explain why a workload uses more time or energy and test whether fixing the suspected cause improves correct, on-time work per joule. The milestones below describe proposed investigations. The [capability map](product-capabilities.md) tracks what readers can run today.

Two related studies help interpret hardware evidence. [Measurement Overhead](research-roadmap.md#measurement-overhead) tests whether collection changes execution. [Scheduling Intelligence](research-roadmap.md#scheduling-intelligence) connects observed activity to the requests waiting for it.

## Start with a release decision

Suppose two configurations serve the same burst of requests. One finishes sooner, yet the board draws more energy over the full observation window. Should the team change its scheduler?

First check the offered work, answers and deadlines. Compare gross energy over the same horizon, including quiet time. Then ask what the instruments could see. A delayed reading, background work and a real increase in application activity can look similar in a power chart. The most useful outcome may be a precise reason to hold the release and one experiment that could change that decision.

| Study | Question | Evidence needed to advance |
|---|---|---|
| SI-01 · GPU capabilities and counters | Which signals can this environment expose? | A device and driver inventory that distinguishes a measured zero from unavailable, unsupported or denied access |
| SI-02 · Power sensor semantics and resolution | What interval and hardware does a reading represent? | Units, scope, averaging, timing uncertainty and an explicit limit on claims about short phases |
| SI-03 · GPU faults and driver logs | Did a device event coincide with lost service? | A sanitized timeline linking driver events, affected requests and independently verified recovery |
| SI-04 · CUPTI execution and memory tracing | Was the application computing, copying or waiting? | A time-aligned activity trace with coverage checks, a known activity control and a trace-off comparison |
| SI-05 · Late power rebound | Why might board power rise again after a response? | Matched polling controls, separate trace diagnostics and a verdict that preserves unresolved causes |

## How to investigate

### SI-01 · Discover the observable hardware

Record architecture, driver and runtime versions, partition scope, counter identifiers and access status. Preserve the difference between a value, a device limitation, a permissions problem and a failed query. A missing optional signal should narrow the conclusion while leaving independently supported findings intact. Repeat discovery after a device change or reset.

### SI-02 · Establish what the meter can resolve

Keep raw units, sensor scope, the documented averaging interval, read timestamps and uncertainty. Distinguish the interval between software calls from the rate at which the sensor produces fresh information. Repeated values can reflect steady load or a cached reading. A faster polling loop alone cannot settle which.

Compare cumulative energy differences with time-integrated power over covered windows. Check boundary effects and gaps. Two readings from the same board may share a measurement path. Use an independent reference for accuracy claims and document which electrical boundary it covers. Withhold phase-level joules when a short phase cannot be isolated.

### SI-03 · Connect faults to service

Build a redacted timeline from available driver events, memory error reports, interconnect warnings and application records. Preserve clock uncertainty and distinguish a missing log from a clean observation. Test a coincident warning with no service loss and a worker interruption with no driver evidence. Neither case alone establishes a GPU fault.

Track the first missed obligation, retries, duplicated work and time until sustained correct service returns. Charge failed attempts to the comparison. See [fault tolerance and recovery](vision.md#fault-tolerance-and-recovery).

### SI-04 · Trace execution and memory movement

On supported NVIDIA systems, investigate CUDA activity through CUPTI. Link launches, kernels, memory copies and fills to application ranges. Record direction, bytes, overlap, clock alignment and dropped records. A long copy may overlap useful computation. Test a proposed removal or rescheduling against the same workload and verify outputs before calling it avoidable.

Use a known kernel to check capture and compare against a trace-off run. A process trace leaves other clients outside its scope. Treat gaps as unknown and report overhead separately.

### SI-05 · Explain a late rise in power

Hold workload, starting conditions, endpoints and observation horizon fixed. Reverse the order of repeated polling-on and polling-off comparisons. Use common endpoint counters to compare whole windows. With polling off, the time of a rise and the continuous power curve remain unknown. Keep trace experiments separate from the primary comparison.

| Possible explanation | What would change our assessment? |
|---|---|
| Monitoring affects the device | A consistent difference across reversed pairs warrants independent replication. Opposite signs weaken that explanation. |
| Application work continued | Covered process activity overlapping the rise identifies a candidate. A clean trace weakens only the traced-process explanation. |
| Sensor averaging shifted the apparent timing | Compare a known load transition to a reference with known timing. Leave timing unresolved if the uncertainty spans the event. |
| A device state changed or another client ran | Seek independently timed clock or system activity evidence. Endpoint snapshots alone cannot date the transition. |

Report a rise still in progress at the boundary as incomplete. Keep the original horizon and avoid projecting a return to idle. A small number of quiet repeats cannot establish that the effect is gone.

## From a power spike to a testable cause

Suppose power rises after a new batch enters prefill. Did it do more useful work, reload data, or wait for another device? First mark the interval. Then test the explanation.

~~~mermaid
flowchart LR
    A[Offer and queue] --> B[Prefill]
    B --> C[Decode and KV reuse]
    C --> D[Delivery and retries]
    D --> E[Return to readiness]
~~~

Start from fleet energy per qualifying outcome and locate the contributing sites, nodes and device windows. Resolve the request and retry chain against each interval. [The executable boundary check](../verification/decision.py) links parallel events without assigning joules to them. A direct reading may cover several physical domains. Declare their disjoint atomic IDs, half-open times and common clock before aggregation. Reject overlapping readings sharing any domain or an event without full time coverage. The caller must validate completeness, the meter and clock map separately. Unmetered NIC, storage, host or cooling energy stays unknown. Explicitly distinguish node DC, facility AC, electrical rails and modeled silicon costs.

Align the power timeline with the service trace using a shared clock or a measured clock mapping. Include observer calls, host work and transfers as parallel lanes. Preserve original timestamps, integration boundaries, device scope, uncertainty and missing samples. An execution timeline can be more precise than the meter. If a reading averages across several requests, label the whole interval and leave individual joules unknown.

| Zoom level | Record | Test that could change the explanation |
|---|---|---|
| Host and queue | Offered arrivals, workers, tokenization, ready depth, dispatch and CPU wakeups | Replay identical demand with one scheduling change. Inspect the other requests in the batch. |
| Prefill | Prompt lengths, launch gaps, shapes, attention and output projection | Compute only consumed output positions when the model permits. Check logits needed by the task and exact generated outputs. |
| Decode | Per-token delivery, live KV blocks, cache hits, DRAM traffic and synchronization | Vary prefix reuse or KV layout separately. Keep generated length and quality fixed. |
| Kernel and memory | Kernel identity, tile shape, registers, occupancy, spills, cache traffic, HBM or GDDR reads and writes | Run the [SRAM locality test](playbook/accelerators.md#test-the-value-of-sram-reuse). Check whether traffic moved elsewhere. |
| I/O and recovery | PCIe and peer bytes, NIC traffic, retries, return to ready state and next-request latency | Compare local and remote placement, or matched loaded-idle and work windows. Reconcile the full node boundary. |

**Attribution rule.** A coincident event identifies a candidate. A controlled change with matched work can estimate the effect of that change. A component energy claim additionally requires direct instrumentation or a validated model with stated error. Do not sum overlapping kernel intervals, inclusive node and board readings, or a recovery tail already inside the gross window.

Use a diagnostic pass for profiler counters and separate profiler-off repetitions for scoring. Repeat short phases in bounded blocks when sensors cannot resolve them. Check that repetition preserves the relevant cache and thermal conditions. Keep the result at block resolution. Link each claim to input digest, event range, units, formula, code revision, replay command, control variation and the reason for any withheld verdict.

## Longer-term research

These directions depend on validated measurement and a specific operator decision. They carry no delivery dates.

| Direction | Question and limit |
|---|---|
| SI-06 · Warp stalls and instruction profiling | Which sampled stall reasons and machine instructions explain lost execution opportunities? Check with a controlled kernel change. |
| SI-07 · Memory hierarchy | Do changes in locality reduce cache misses, memory traffic and elapsed time at equal quality? |
| SI-08 · Native C++ collection | Does a native collector reduce jitter and observer overhead against an equivalent baseline? |
| SI-09 · Phase-aware frequency control | Can a reversible clock policy save energy after transition costs while preserving tail latency and recovery? |
| SI-10 · Cross-vendor evaluation | Which conclusions transfer when hardware counters and power boundaries differ? Keep vendor definitions visible. |
| SI-11 · AccelWattch modeling | How well do estimated component costs predict held-out measurements? Report model error and scope. |
| SI-12 · Open GPU RTL | Use open designs such as Vortex to test mechanisms in simulation. Keep conclusions specific to the design under test. |

Hardware counters and assembly can locate expensive work. Assigning joules to individual instructions or internal blocks requires a separately validated model or direct instrumentation. Open RTL experiments cannot establish the internal behavior of a commercial GPU.

## What we will share

Publish methods, synthetic examples, limitations and reproducible checks suitable for public review. Keep raw traces, sensitive logs and private workload data out of public reports. Separate observations, hypotheses, controlled results and replicated benefits. Report energy and billed cost separately when the billing model charges for elapsed time.

Technical references include [NVML device queries](https://docs.nvidia.com/deploy/nvml-api/group__nvmlDeviceQueries.html), [NVIDIA Xid events](https://docs.nvidia.com/deploy/xid-errors/latest/introduction.html) and [CUPTI](https://docs.nvidia.com/cupti/).

## Routing and service

Run `python -I verification/routing.py review.html` from a checkout with a fresh filename. Select T2, switch to decode and share, then return to T1. The two rows show requested experts for two synthetic layers. Export contains only aggregate service outcomes. Run `python -I verification/decision.py math` to check the examples.

```mermaid
flowchart LR
  T[Token state] --> D[Dense layer: all tokens]
  D --> R[Router scores]
  D --> S[Shared path if present]
  R --> K[Requested top k]
  K --> C[Capacity and dispatch]
  C --> X[Executed experts]
  S --> A[Combine]
  X --> A
  A --> Y[Visible answer and deadlines]
```

Dense feed-forward layers process every token through the same weights. A shared expert can run on every token alongside selected experts. A small active set may still require large resident weights and irregular reads. An assignment is neither a measured transaction nor proof of execution. Compare [dense Qwen](https://huggingface.co/Qwen/Qwen3-4B-GGUF), [sparse Qwen](https://huggingface.co/Qwen/Qwen3-30B-A3B-GGUF), [OLMoE](https://huggingface.co/allenai/OLMoE-1B-7B-0125-Instruct), [GPT-OSS](https://huggingface.co/openai/gpt-oss-20b) and [Kimi Linear](https://huggingface.co/moonshotai/Kimi-Linear-48B-A3B-Instruct) for architectural context only.

**Count assignments per layer.** T1 layer 0 across both phases gives [4, 2, 2, 0]. Divide by eight assignments for shares p. Top share is 0.5, maximum divided by mean is 4 × 0.5 = 2 and coverage is 3/4. With H = −Σ p ln p over positive terms, H/ln(4) = 0.75 and exp(H) ≈ 2.828 effective experts. No assignments leave shares undefined and a single possible expert has no normalized entropy. Adjacent sets {1,2} and {2,3} overlap by intersection/union = 1/3. Two empty sets yield no estimate. Compare only within a sequence, phase and layer. A seeded positional shuffle is a diagnostic reference.

**Keep all nine offers.** In two seconds A delivers 90 J / 9 = 10 J per qualified answer. B delivers 80 J / 8 = 10 J. Its first task finishes at 560 ms against 500 ms, so all-pass service fails even though mean latency falls. Gross energy includes the entire tail once. Qualification Q/N drops from 1 to 8/9, goodput Q/T from 4.5 to 4 answers/s and Q/E stays at 0.1 answers/J. At the same illustrative bill C of $0.02, Q/C falls from 450 to 400 answers/USD and C/Q rises from $0.00222 to $0.00250. Ratios require nonzero denominators. Pool comparable windows by totals, e.g. (90+20)/(9+1) = 11 J per answer versus an incorrect unweighted (10+20)/2 = 15. A 70 W two-second job uses 140 J versus 100 W for one second at 100 J. Saving 1 J across each of one million comparable qualified answers would save 1,000,000/3,600,000 ≈ 0.27778 kWh. A flat rental charge need not change. No physical inference or customer savings follow from these examples.
