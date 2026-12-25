# The Hidden Complexity of KV Cache Reuse

**AI Inference Power & Energy Lab · Technical publication draft**
**Status:** Publication candidate — pending independent review.

## Abstract

Reusing a KV cache avoids recomputation but ties up memory slots that other requests may need. Cache retention is not universally cheaper; its payback depends on hit rate, priming cost, residency and slot pressure. This draft works through the trade-off using public conceptual illustrations and the public cache-lab arithmetic. It reports no measured energy and no deployment recommendation.

## 1. What reuse buys and what it costs

During prefill, the KV cache is built once from the full prompt. During decode, each step appends one position and reuses the cache. Retaining the cache across requests lets a repeat prompt skip prefill, saving compute. But a retained cache occupies a slot for its full residency time, potentially blocking a peer whose deadline is sooner.

The decision variables are:

- **Prime cost:** one-time prefill energy to build the cache.
- **Hit rate:** how often a retained prefix is actually reused.
- **Residency cost:** energy and slot time held between uses.
- **Slot pressure:** whether retaining this cache delays another request.

Retention wins only when amortized reuse exceeds the sum of prime and residency cost. That inequality is workload-dependent.

## 2. Public cache-lab arithmetic (synthetic)

The public cache lab compares three-slot retention against rebuild:

- Retain: 22 J for three qualified tasks.
- Rebuild: 26 J for four.

Increasing capacity to four slots lets all four tasks qualify under both policies; retaining costs 5.50 simulated J per qualified task and rebuilding costs 6.50. These are illustrative inputs from a public simulation, not measured hardware values, and they assume correctness.

The arithmetic shows reuse can lower per-task energy, but only under fixed assumptions about capacity, hit rate and deadlines. Changing the workload can reverse the ranking.

## 3. Decision

![KV cache: build, extend, retain or evict](../visuals/infographic-kv-cache.svg)

![Cache retention decision flowchart](../visuals/flowchart-cache-decision.svg)

A service should retain when the prefix repeats and a slot is available; evict when slot pressure threatens a peer's deadline. Prime each comparison arm separately, and include misses and residency. An exact cache hit can still require a copy; timing alone cannot apportion traffic among HBM, L2 and SRAM.

## 4. What we do not claim

- No measured cache energy on hardware.
- No universal retain/evict rule.
- No hardware ranking or savings estimate.
- No statement about production KV-cache designs.

## References (public, in this repository)

- [Cache lab walkthrough](../playbook/agents.md#cache-lab).
- [Memory boundaries](../publications/memory-boundaries.md).
- [Prefix caching](../publications/prefix-caching.md).
- [Public claim ledger — cache](../research-progress.md#public-claim-ledger).
- [Memory intelligence](../../README.md#memory-intelligence).

---

*This draft is a publication candidate and expresses no claim beyond the public evidence cited.*
