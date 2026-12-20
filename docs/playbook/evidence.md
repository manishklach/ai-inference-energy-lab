# Evidence index and glossary

**Evidence review · 20 December 2026 · public base 03ade24.** [Trace-to-decision](../../verification/README.md#trace-to-decision) adds one synthetic scenario with two matched service windows. Count zero physical allocations for that example. Reproduce with `python -I verification/decision.py` at the source root. Earlier ledger rows keep their original dates and evidence limits. Treat hardware summaries here as summary-only unless a raw bundle and independent replay are both linked. No physical ranking or supersession follows from a synthetic example.

[Playbook](README.md) · [Public claim ledger](../research-progress.md#public-claim-ledger) · [Capability map](../product-capabilities.md)

The [public claim ledger](../research-progress.md#public-claim-ledger) gives the study scope and disclosure limits. Start with the recommendation, then check which part of the comparison you can reproduce. The [ten principles](manifesto.md) are design guidance.

## Lab observations

### Public synthetic checks

- **[Count qualified work](measurement.md#specify-what-can-win).** The [burst fixture](../traffic.md) charges one simulated window, including its idle tail, to three qualified answers. [Run the benchmark](../../README.md#run-the-cpu-benchmark) to verify the 60 simulated J per qualified answer and reject a changed copy. This tests accounting and replay only.
- **[Challenge a ranking](measurement.md#external-reference).** In [BOARD-REF-01](../board-power-validation.md), two synthetic board signals pass the internal check but favor opposite schedules. [Export the 24 simulated windows](../../README.md#run-the-board-simulation) and inspect the paired differences. Physical calibration is prospective.

### Historical hardware summaries

These observations have published summaries. Raw hardware traces are restricted and cannot be replayed from this repository.

- **[Check output fidelity](models.md#count-rejected-proposals).** The [MI300X drafting comparison](../research-progress.md#public-claim-ledger) compared 512-token outputs with target-only generation. Serial verification restored exact matches in this two-prompt study. Repeats do not measure population quality.
- **[Separate phase costs](accelerators.md#diagnose-before-allocating-silicon).** In the [H200 study](../research-progress.md#phase-boundaries) one full prompt consumed more gross board energy than one fixed-position step. These operations have different denominators. See also the [incomplete comparison](../research-progress.md#an-incomplete-comparison). Neither establishes kernel-level energy.
- **[Keep the idle tail](systems.md#charge-the-quiet-intervals).** The [RTX 3090 traffic summary](../research-progress.md#five-research-findings) reports higher median board energy per completed answer with spaced arrivals than back-to-back traffic. Recalculate the rounded contrast from the published table. One board and three windows per schedule cannot establish a qualified-work winner.
- **[Separate host setup from service](systems.md#separate-startup-prefill-and-decode).** The [H200 host study](../research-progress.md#memory-placement) found a preparation-time difference. The board-energy comparison was inconclusive, and the board excludes host energy.

### Proposed tests

- **[Evaluate whole agent tasks](agents.md).** The [agent requirements](../research-progress.md#agent-tasks) and [trace design](../publications/agent-trace-benchmarks.md) specify what to preserve from arrival to terminal outcome. A reproducible production comparison of retention policies remains open.
- **[Expose measurement timing](accelerators.md#proposed-observability-interface).** The [board reference proposal](../board-power-validation.md) explains why scope and synchronization matter. The proposed sensor interface has no validated hardware implementation here.

## Model research

External sources motivate comparisons. Their workloads, hardware and outcomes do not transfer automatically to the lab.

- [Shazeer, 2019, Multi-query attention](https://arxiv.org/abs/1911.02150) and [Ainslie et al., EMNLP 2023, GQA](https://aclanthology.org/2023.emnlp-main.298/) explain sharing keys and values across query heads.
- [Fedus et al., Switch Transformers](https://arxiv.org/abs/2101.03961) describes sparse routing. Active compute and total model capacity answer different questions.
- [Micikevicius et al., FP8 Formats](https://arxiv.org/abs/2209.05433), [Dettmers et al., LLM.int8()](https://arxiv.org/abs/2208.07339), [Frantar et al., GPTQ](https://arxiv.org/abs/2210.17323) and [Liu et al., KIVI](https://arxiv.org/abs/2402.02750) address distinct numerical paths. Changing weights, activations and KV together obscures the source of regressions.
- [Leviathan, Kalman and Matias, ICML 2023, speculative decoding](https://proceedings.mlr.press/v202/leviathan23a.html) provides an algorithmic basis for verifying proposals. Check finite-precision implementations separately.

## Execution research

[Reading a measurement](../research-progress.md#reading-a-measurement) separates sensor observations, activity counters and controlled comparisons. The [illustrated CUDA timeline](../kernel.md#reading-a-cuda-timeline) shows why those boundaries matter.

- [Williams, Waterman and Patterson, Roofline](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/EECS-2008-134.html) relates operation rate to memory traffic. [Dao et al., FlashAttention](https://arxiv.org/abs/2205.14135) examines attention IO. Neither is a board-power model.
- [Yu et al., OSDI 2022, Orca](https://www.usenix.org/conference/osdi22/presentation/yu), [Kwon et al., PagedAttention](https://arxiv.org/abs/2309.06180) and [Zhong et al., OSDI 2024, DistServe](https://www.usenix.org/conference/osdi24/presentation/zhong-yinmin) motivate tests of iteration scheduling, page allocation and phase placement respectively.
- [NVIDIA, Getting Started with CUDA Graphs](https://developer.nvidia.com/blog/cuda-graphs/) is vendor guidance on submission overhead. Measure actual execution and energy on the deployment stack.

## Shared glossary

| Term | Meaning throughout the guides |
|---|---|
| Qualified answer or task | One offered objective meeting all required outcome, action and service conditions. Multiple attempts count toward the same objective. |
| Qualification rate | Qualified objectives divided by all offered objectives. Reconcile incomplete records before reporting. |
| Joules per qualified answer / task | Gross eligible energy in the measurement boundary divided by qualified answers / tasks in that boundary. Undefined at zero successes. Withhold if the energy evidence is ineligible. |
| Qualified work per joule | Qualified count divided by eligible positive joules. A zero count gives zero work per joule. |
| TTFT and token gap | Time to first token from a declared origin, and elapsed time between consecutive observed tokens. Give the observation point and distinguish service from client timing. |
| KV | Attention keys and values retained for reuse. Logical size, allocated capacity, physical residency and bytes transferred are separate quantities. |
| Measurement boundary | Named domain, clock, interval, inclusions and exclusions, including treatment of startup, waiting and tail. |
| Evidence provenance | Link from a result to original artifacts, hardware, configuration, transformations and verifier identity. |
| Independent replay | Separate reconstruction from preserved evidence. Independent physical replication requires another execution. |
| Measurement uncertainty | Limits on the measured quantity or contrast due to instrumentation, timing and method. Report separately from observed variation across trials. |
| Scientific abstention | No supported decision on the specified claim. Keep other valid findings and the reason for abstaining. |
