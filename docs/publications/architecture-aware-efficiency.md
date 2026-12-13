# Architecture-Aware Intelligence Efficiency: Evaluating AI Models Beyond Token Throughput

A serving team has a new model revision. Its weights fit on the accelerator. Its first answer is correct. A throughput test looks promising. Should the team replace the previous revision?

One more question can change the decision. **Which operations run where when the input gets long and another request arrives during generation?** A fallback can preserve correctness while moving work to a host CPU. A larger cache reservation can reduce how many requests run together. Both can make a promising isolated test misleading.

This article proposes a revision acceptance test. All numerical examples are synthetic. It complements the guides on [hybrid inference](hybrid-inference.md) and [comparing open models](open-model-frontiers.md).

## Start with an execution contract

A general-purpose GPU offers a programmable path for implementing new operators. An inference accelerator may specialize its arithmetic, memory hierarchy or dataflow for a narrower set of operations. The [first-generation TPU study](https://arxiv.org/abs/1704.04760) is a useful historical example of specialization and workload-dependent bottlenecks. It cannot predict how a current device will serve a different model.

Ask each backend to account for the same deployment boundary. Include host execution, conversion, transfers and compilation in the deployment record. Specify whether startup belongs to the measured service window. A device-only meter cannot settle a comparison involving different amounts of host work.

| Change in the candidate | Evidence to request | A result that should block a conclusion |
|---|---|---|
| New attention layout | Shape, precision and device kernel for prefill and decode | A supported head count tested at only one context length |
| Recurrent state update | State creation, update, reset and isolation across sequences | Correct isolated output followed by stale state after slot reuse |
| Routed experts | Selected experts, dispatch, communication and placement | Only one popular route exercised |
| Quantized weights | Packed format, accumulation precision and conversion path | An unobserved conversion to larger host tensors |

A compiler may fuse several logical operations. Count a fused path as covered when its mapping and placement are demonstrated. A kernel name alone cannot establish which shapes took it. Record unsupported, observed fallback and unknown separately.

## Calculate a memory hypothesis before measuring it

For a conventional attention cache, approximate the payload of one unshared sequence using

`KV bytes = 2 x L x T x Hkv x D x B`

Here L counts attention layers, T is retained tokens, Hkv is key/value heads, D is elements per head and B is bytes per element. The factor two stores keys and values. [Grouped-query attention](https://arxiv.org/abs/2305.13245) makes the distinction between query heads and key/value heads important.

Consider 24 attention layers, 4,096 tokens, four key/value heads, 128 elements per head and two bytes per element. That is 201,326,592 bytes, or 192 MiB. A hypothetical hybrid with eight such attention layers has 64 MiB of attention payload. Its recurrent state, convolution history and workspaces still consume memory. See [Mamba](https://arxiv.org/abs/2312.00752) for the selective state-space approach.

The 128 MiB difference is a hypothesis about stored tensors. It says nothing by itself about bytes crossing a memory interface. [PagedAttention](https://arxiv.org/abs/2309.06180) illustrates why physical blocks, sharing and allocation policy matter. Compare peak live allocations with reserved memory, block occupancy, evictions and measured transfer counters. If the hardware exposes only allocated bytes, leave traffic unknown.

## Make the workload discriminate between causes

Use a small matrix before testing production traffic. Freeze the prompts, answer rules, arrival times and deadlines. For a tokenizer change, report the same text under both tokenizers and record the two token lengths. Reusing integer IDs across incompatible vocabularies can change the question.

1. **Long input, short output.** Sweep context lengths below, at and above a supported tile boundary. Check correctness as well as first-token latency.
2. **Short input, long output.** Track gaps through the answer. Averages can hide a pause at a cache expansion.
3. **Long input, long output.** Measure whether state growth changes admission, memory pressure or output quality.
4. **Mixed traffic.** Introduce a long prompt while another sequence streams. Repeat with staggered and burst arrivals. Record both the newcomer and its peer.

[DistServe](https://arxiv.org/abs/2401.09670) illustrates the different service constraints of prefill and decoding. Client time to first token also includes scheduling, transport and potentially first-use setup. Report a separate prefill interval only where runtime events define it. For N individually timestamped generated tokens, the observed streaming rate is `(N - 1) / (last time - first time)`. A single token gives no rate. A chunk containing several tokens does not reveal their individual gaps.

## A synthetic revision decision

Suppose each revision receives 100 tasks over an identical 60-second horizon including drain. A task qualifies only if the response is correct, complete and on time. Assume a calibrated system meter covers both the host and accelerator.

| Quantity | Original | Candidate |
|---|---:|---:|
| Generated tokens | 9,600 | 12,000 |
| Tokens per second | 160 | 200 |
| Mean system watts | 240 | 220 |
| Total system joules | 14,400 | 13,200 |
| Qualified tasks | 96 | 80 |
| Joules per qualified task | 150 | 165 |

The candidate generates 25% more tokens per second. It costs 10% more energy per qualified task. At 13,200 J it needs 88 qualified tasks to tie the original on this metric, and 89 to improve. A separate minimum quality requirement still applies. Include failed work in the numerator. With zero qualifying answers the ratio is undefined.

A practical next test would hold the revision fixed and compare supported execution paths for the failing shape. If the failures persist without fallback, investigate scheduling, numerical behavior and the task oracle. The table cannot identify the cause.

## Decide what the evidence permits

Alternate the two configurations across independently repeated windows. Preserve failures and report paired changes and uncertainty by workload class. For numerical differences, replay the same prefix and inspect the first changed output and competing logits before attributing a cause. Keep format errors distinct from semantic errors.

A verifier should reconstruct the task manifest, terminal events, timing, meter domain and qualification decisions from immutable inputs. Check signatures against an independently trusted key. A valid signature establishes integrity under that key. Physical calibration requires an appropriate independent reference and matched boundaries. See the [verification guide](verification.md).

Only compare configurations that satisfy the required compatibility and quality constraints. Within a matched group, a configuration is Pareto-efficient if no other eligible configuration is at least as good on every required dimension and strictly better on one. If a required energy measurement is unavailable, retain the service results and withhold the energy ranking.

Two useful questions remain for the next revision. Does the same hardware keep its advantage when expert routing changes? Can the team reproduce that advantage after changing the compiler while holding the model fixed?

[Publications index](README.md)
