# 2 · Energy-efficient accelerator architecture

[Playbook](README.md) / Silicon and systems · [Evidence and definitions](evidence.md)

**Which resource limits qualified work per joule at the intended operating point?** Compare one phase and shape at a time. Keep a separate end-to-end test so that a local improvement must survive integration.

## Diagnose before allocating silicon

Use arithmetic intensity at a named memory boundary. A useful upper-bound model for a conventional compute and bandwidth comparison is

- **Intensity** = useful operations divided by bytes crossing the chosen interface.
- **Rate ceiling** = the smaller of the compute ceiling and sustainable bandwidth times intensity.

Use consistent operation counts and precision. The [Roofline model](evidence.md#execution-research) gives an optimistic bound. A point below both ceilings can reflect dependencies, small grids, stalls or submission gaps. Neither ceiling predicts joules. More tensor throughput may leave arrivals, link waits and memory time unchanged while drawing more power.

| Symptom | Candidate mechanism | Discriminating test |
|---|---|---|
| Long, busy prefill | Matrix tiles use tensor units well, or attention repeatedly moves intermediates | Hold math fixed, compare instruction mix, useful operations, device time and external bytes as tile size changes. |
| Decode slows as context grows | More KV traffic or poorer locality | Hold batch fixed, sweep retained length, then rotate addresses at equal logical size. Compare cache sectors, misses and measured DRAM bytes. |
| Gaps between short kernels | Launch cost, dependencies or an empty queue | Align host submission, ready work and device intervals. Compare replay of the same graph with eager submission. |
| Faster isolated kernels, unchanged service | Another stage dominates or the optimization reduces concurrency | Recheck per-request waiting and qualified throughput under the original arrivals. |

### Follow one tensor through the hierarchy

![Host or peer memory connects to device memory over a link. Reusing data in on-chip storage can avoid repeated external transfers.](../memory-path.svg)

[Memory Intelligence vision](../vision.md#memory-intelligence) · [What a TPU can reveal](../research-roadmap.md#tpu-measurement)

Conceptual data path. Actual cache routing and SRAM organization depend on the device. Registers keep short-lived values close to execution, but pressure can cause spills. Shared memory can stage reused tiles, but a large tile can limit resident workgroups. L1 and L2 reuse depends on locality and competing work. External capacity sets which model and KV sets fit. Sustained bandwidth sets a separate constraint once working sets stream.

Do not rank HBM against GDDR by comparing different boards alone. Clocks, controllers, caches, kernels and board limits change together. Use a matched traffic study or label a modeled substitution explicitly. [Memory measurement boundaries](../publications/memory-boundaries.md) distinguish allocation from movement.

Fusion can remove intermediate writes. Persistent execution can reuse workers across arrivals. A megakernel can schedule multiple operations on device. Each may increase register pressure, synchronization, idle polling or unfairness. Compare launch count, spills, traffic and co-tenant latency separately. Reject a proposed mechanism when its predicted counter change is absent or unobservable.

## Test the value of SRAM reuse

**Proposed experiment.** Can keeping an attention tile close to compute reduce off-chip traffic and gross energy per qualified answer? Start with one shape and a fixed model, precision, decoding policy, task set and arrival trace. Measure prefill and decode separately before retesting the whole service.

1. Sweep the working set below, near and above usable on-chip capacity. Record capacity available to the kernel after other allocations. Distinguish register files, explicitly managed scratchpad, hardware caches and distributed wafer memory. The same nominal byte count does not make them interchangeable.
2. Compare an unchanged baseline with one change at a time, such as tiling, fusion, layout or removal of an intermediate write. Verify actual kernel dispatch and compiler settings. Record register pressure, spills, shared-memory bank conflicts where exposed, occupancy, synchronization and inter-device traffic.
3. Measure external read plus write bytes at a named interface per qualified answer. Compare against an unchanged-policy control and report missing counters. A cache hit rate alone cannot establish byte savings. A larger tile can reduce memory transactions while slowing execution enough to increase total energy.
4. Confirm the effect with the profiler off and a fixed service horizon, including recovery and displaced peers. Require equivalent output quality and deadline compliance. Flag a capacity cliff only when repeated measurements support the transition.

For a design study, let A be avoided external bytes, S added on-chip bytes and e_ext and e_local the corresponding modeled joules per byte. A first-order saving is A × e_ext − S × e_local − additional non-overlapping energy for compute, transfers, leakage and time. Report the source and range for each coefficient. If coefficients are unknown, report a break-even condition or a traffic result. Do not convert a cache counter into a measured SRAM energy claim.

A toy sensitivity case in [the reference](../../verification/decision.py) avoids 1,000 external bytes at an assumed 10 pJ/B, adds 2,000 local bytes at 2 pJ/B and charges another 3,000 pJ. The modeled difference is +3000 pJ. Raising the additional charge to 7,000 pJ reverses sign. These deliberately invented coefficients describe no product. Run the math command below. Unknown coefficients produce an undefined prediction.

## One million requests

**Synthetic example.** Run `python -I verification/decision.py math` at the checkout root. Compare 1,000 correct on-time outcomes at a matched ready state. For each row, gross energy E in joules is mean input power P in watts times duration t in seconds. Divide E by unique qualified count Q. For one million qualified outcomes, the difference in J/qualified relative to base times 1,000,000 divided by 3,600,000 gives kWh saved. Zero Q makes the ratio undefined. Scaling assumes the same traffic mix and load.

| Policy | Mean power | Time | J/qualified | kWh saved per million qualified |
|---|---:|---:|---:|---:|
| Base | 200 W | 50 s | 10.00 | +0.000 |
| Lower watts | 180 W | 60 s | 10.80 | -0.222 |
| Reuse | 210 W | 45 s | 9.45 | +0.153 |

The last row wins only under the stated boundary. If reserved capacity stays powered for five more seconds at 120 W to reach a common 50-second horizon, it adds 600 J. The row becomes 201/20 J/qualified (10.05) before any further work. The ranking reverses against the baseline. Test the actual demand trace and fixed horizon before recommending deployment.

For identical qualified work, an energy reduction requires (candidate mean watts ÷ baseline mean watts) × (candidate elapsed time ÷ baseline elapsed time) < 1. With 10% less power, elapsed time may grow by less than 11.11% approximately (exact tie at a time ratio of 10/9). Quality and latency gates still apply.

Scale by qualified work only when the mix and operating point remain representative. For a million **offered** requests, estimate total joules per offer and qualified outcomes separately for each policy. Stratify by prompt length, output length, concurrency and hardware, include retries once, and weight by the intended mix. Pool total energy and total qualified work before dividing. For example, a hypothetical 9,450,000 J across a million offers with 900,000 successes gives 21/2 J/qualified. A million repetitions multiply systematic error too. Report uncertainty, electricity and billed capacity separately. See the [pooling check](../../verification/README.md#pencil-check-for-pooling).

## Include links and transitions

**Interconnect.** For pooled memory or disaggregated prefill and decode, track bytes per handoff, source and destination occupancy, serialization, queueing, overlap and synchronization. Compare resident, host over PCIe and peer-link paths at equal context. A fast GPU-to-GPU path can still stall behind other transfers. Count both endpoints and the fabric if claiming system savings. If only board meters exist, disclose the missing domain. [DistServe](evidence.md#execution-research) motivates a placement experiment without settling its energy outcome.

**Power management.** Track compute and memory clock domains separately. A lower dynamic voltage and frequency scaling (DVFS) point may extend active time. Power gating can reduce idle draw but adds entry, wake and state-restoration costs. Under a simple constant-power approximation, a deeper state breaks even only when the power difference times usable dwell exceeds the additional transition energy relative to staying awake. Require a separate wake-latency check. Compare identical gap distributions with temperature history, throttle reasons and actual clocks. Requested limits alone do not establish a state. Use [read-only monitoring](../gpu-dvfs-observatory.md) unless exclusive access, supported controls and restoration are explicitly authorized.

## Proposed observability interface

The [published phase and coverage observations](../research-progress.md#phase-boundaries) motivate making temporal boundaries inspectable. The following are **design proposals**. No specific implementation has been validated by the lab.

| Expose | Acceptance test for a prototype |
|---|---|
| Cumulative energy with units, scope, width, rollover, reset epoch, resolution and update semantics | Replay known load steps and distinguish unchanged values, stale readings and resets. |
| Timestamped power with integration aperture, filtering, sample age and native status | Vary read cadence and recover the original sensor update timeline. |
| Actual clock and power-state transition events, throttle cause and sensor location | Align a wake transition with the first deadline after idle. |
| Directional memory and link traffic, kernel start/end, copy intervals and drop counts | Check a known transfer and report multiplexing, missing intervals and collection overhead. |
| Device/host synchronization anchors, drift bounds, calibration metadata and applicable operating range | Align an external reference, propagate uncertainty and flag expired or out-of-range calibration. |

### Architecture review checklist

- Which workload and boundary does the bottleneck prediction cover?
- Can a competing explanation produce the same trace? Which counter distinguishes it?
- Does the unprofiled candidate improve qualified work without a new tail-latency or thermal failure?
- Can an independent reviewer separate observed values from modeled substitutions?

**Open question.** What timestamp precision and counter update interval resolve a deployment-relevant energy difference without perturbing the workload? Test against [independent instrumentation](measurement.md#external-reference) before specifying a universal target.

Next · [Design the runtime comparison](systems.md)
