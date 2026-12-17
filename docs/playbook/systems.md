# 3 · Energy-efficient inference systems

[Playbook](README.md) / Serving and runtime engineering · [Evidence and definitions](evidence.md)

**Would this configuration improve qualified answers per joule if customers sent exactly the same traffic?** Give both candidates the same offered work, arrival times and deadlines. An overloaded server must still account for arrivals it never admitted.

## Separate startup, prefill and decode

| Boundary | Record | Common false attribution |
|---|---|---|
| Process start to ready | NVMe reads, page-cache state, decompression, host allocation and first touch, PCIe transfers, GPU placement, compilation and warmup | A first request stall alone cannot locate disk, CPU or device work. |
| Admission to first output | Arrival, queue entry and exit, tokenizer work, prefill events, selection, client first byte and first token | Client TTFT includes queueing and delivery. It cannot define prefill energy. |
| First output to finish | Token events, growing KV length, batch membership, copies, streaming gaps and stop reason | One repeated fixed-depth step cannot forecast an entire answer. |

Compare cold and resident service separately. Preserve startup failures. If the service restarts often, include setup once per observed restart interval. For a warm benchmark, report how many requests would need to share setup for the decision to change. The [H200 host summary](../research-progress.md#memory-placement) illustrates why a setup-time change alone cannot settle the board-energy question.

For phases shorter than a sensor update, repeat one defined operation in an isolated window, record the count and state reset rule, then compare instrumented and ordinary execution. Keep a growing-context service control. Increasing batch size can reuse weights across requests but changes memory pressure and waiting. Report prefill per prompt and per input token, decode per step and per emitted token, then check qualified service separately. See [phase measurement](../publications/phase-energy.md).

## Choose an arrival experiment

- **Back-to-back.** In the [public fixture](../traffic.md), a serial client submits after completion. This probes a busy sequence but slows the arrival stream when the server slows. For a demand-matched comparison, freeze arrival timestamps independently of each candidate. Keep the original serial test as a separate control.
- **Evenly spaced.** Pin timestamps independently of completion. Intermittent gaps may invite lower-power states, or keep clocks elevated. Measure both the wait and the next wake.
- **Bursts.** Preserve group boundaries and follower deadlines. A queue may improve batch utilization while pushing later requests past their budget.

**Published observation.** On one RTX 3090, spacing raised median board joules per **completed** answer by 9.1% relative to back-to-back arrivals. Burst followers waited a median 612 ms to first token. [Study scope](../research-progress.md#public-claim-ledger) covers three 18-second windows per schedule. It does not select a qualified-work policy for another service.

Test fixed versus continuous batching with the same arrival trace. Continuous batching admits new work between iterations. Large prefills can interrupt decode. Compare a bounded prefill chunk policy against the unchanged scheduler before increasing concurrency. Track queue delay, tail TTFT and token gaps by request class, including cancellations. A lower mean can hide starvation. See [iteration scheduling](evidence.md#execution-research).

### Charge the quiet intervals

Freeze window start, last arrival, drain cutoff and idle tail. Specify what happens to unfinished work and where post-cutoff cleanup is measured. If a backlog spills into the next window, isolate it or invalidate the pair. Measure the same long horizon for both arms. Report energy through drain as a secondary view. An early finisher may rest longer, and the board can remain warm after the queue clears. Do not subtract an unrelated idle wattage or silently shorten one arm.

## Locate the intervention

Before separating prompt processing from generation, [draw both workers and the handoff](../research-roadmap.md#where-to-run-prefill). For a change within one worker, [compare submission, transfer and device activity](../kernel.md#reading-a-cuda-timeline).

**KV and prefix reuse.** Compare cache disabled, enabled with forced misses and enabled at the expected hit mix. Include priming, lookup, eviction, recomputation, retries and idle retention. Charge the shared prefix once. Compare token identities under an exact contract and task outcomes under a semantic one. A useful payback point requires stable cumulative savings with acceptable quality over the intended reuse horizon. For offload, trace both directions and the first gap after restore. [Prefix guidance](../publications/prefix-caching.md) and [agent waits](agents.md) cover different reuse patterns.

**Kernel execution.** Count actual launches and device idle spans on a diagnostic copy of the workload. If host submission dominates, test [CUDA Graphs](evidence.md#execution-research) with stable shapes, charge capture and record fallback frequency. If intermediate traffic dominates, test fusion before a persistent kernel or megakernel. Check spills, occupancy, escape paths and co-tenant latency. Graph capture may increase memory use. Long-lived workers may waste idle power. Rerun without the profiler and compare against the [hardware hypothesis](accelerators.md).

## Ship, reject or withhold

1. Freeze task families, service floors, offered load, window rules and the smallest useful improvement.
2. Change one setting, counterbalance order and repeat whole windows. Keep all failures and record actual configuration.
3. Check identity, accounting, quality and deadlines. Reject a service regression even if energy improves.
4. Apply the [measurement gates](measurement.md). Keep a valid service result when energy is ineligible. Withhold an energy winner if uncertainty can reverse it.
5. Repeat at the expected load mix and at a stress boundary. Record a rollback trigger for missed deadlines, growing queues or quality loss.

**Open question.** At which arrival gaps does waiting for a larger batch stop paying for itself? Vary the batching timeout at fixed arrivals before changing the model or power policy.

Next · [Work spanning a tool call](agents.md)
