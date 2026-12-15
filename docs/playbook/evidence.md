# Evidence index and glossary

[Playbook](README.md) · [Public claim ledger](../research-progress.md#public-claim-ledger) · [Capability map](../product-capabilities.md)

Use this index to decide which claim a source can support. The public ledger owns the historical summaries. No new physical dataset accompanies these guides.

## Lab observations

| Guide and decision | Public evidence | What remains unverified publicly |
|---|---|---|
| [Models](models.md) · check output fidelity under drafting | [MI300X summary and chart](../../README.md#findings-from-gpu-inference-lab) and [scope](../research-progress.md#public-claim-ledger) | Two prompts with repeated CPU and GPU drafting. No public token-level archive or population quality estimate. |
| [Accelerators](accelerators.md) · define the operation | [H200 phase summary](../research-progress.md#phase-boundaries) and [incomplete comparison](../research-progress.md#an-incomplete-comparison) | Repeated prompt versus fixed step on one placement. No kernel attribution or chip ranking. |
| [Systems](systems.md) · compare traffic and preparation | [RTX traffic and H200 host observations](../research-progress.md#five-research-findings) | Separate studies. Traffic uses completions. Host timing cannot establish system energy. |
| [Agents](agents.md) · verify the task before policy choice | [Agent evaluation requirements](../research-progress.md#agent-tasks) and [trace design](../publications/agent-trace-benchmarks.md) | Method and proposed tests only. No production policy recommendation. |
| [Measurement](measurement.md) · challenge the verdict | [Benchmark](../traffic.md) and [BOARD-REF-01](../board-power-validation.md) | Runnable synthetic checks. Neither is an independently calibrated physical measurement. |

## Model research

External sources motivate comparisons. Their workloads, hardware and outcomes do not transfer automatically to the lab.

- [Shazeer, 2019, Multi-query attention](https://arxiv.org/abs/1911.02150) and [Ainslie et al., EMNLP 2023, GQA](https://aclanthology.org/2023.emnlp-main.298/) explain sharing keys and values across query heads.
- [Fedus et al., Switch Transformers](https://arxiv.org/abs/2101.03961) describes sparse routing. Active compute and total model capacity answer different questions.
- [Micikevicius et al., FP8 Formats](https://arxiv.org/abs/2209.05433), [Dettmers et al., LLM.int8()](https://arxiv.org/abs/2208.07339), [Frantar et al., GPTQ](https://arxiv.org/abs/2210.17323) and [Liu et al., KIVI](https://arxiv.org/abs/2402.02750) address distinct numerical paths. Changing weights, activations and KV together obscures the source of regressions.
- [Leviathan, Kalman and Matias, ICML 2023, speculative decoding](https://proceedings.mlr.press/v202/leviathan23a.html) provides an algorithmic basis for verifying proposals. Check finite-precision implementations separately.

## Execution research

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
