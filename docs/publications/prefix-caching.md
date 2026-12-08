# When does a prefix cache repay its energy cost?

A cache hit means previously computed state was reusable. Does a high hit rate guarantee fewer board joules per answer? The cache also consumes storage, copies state, changes admission capacity, and may need explicit priming. The answer depends on the sequence of requests and the observation horizon.

The public cache stores exact token-prefix keys and tracks hits, reused tokens, evictions and resident bytes. Its restore path copies cached state into a target slot. The energy associated with that copy is hardware- and workload-dependent. Systems with shared KV blocks can have a different cost structure. [Public cache implementation](../../prefix_cache.py) · [vLLM automatic prefix caching](https://docs.vllm.ai/en/latest/features/automatic_prefix_caching/)

## A break-even model to test

Let $F$ denote incremental setup and residency energy over a fixed horizon, $s$ average energy saved per hit after lookup and restore, $m$ additional energy per miss, and $h$ the observed fraction of requests hitting the cache. Under a constant-mix approximation, net savings after $N$ requests are

$$N[hs-(1-h)m]-F.$$

If the bracket is positive, the model predicts break-even at approximately $F/[hs-(1-h)m]$ requests. If residency grows with elapsed time, treat it as $F(t)$ and specify arrival rate. Estimate each term using matched controls; avoid counting priming twice if the first miss both serves a user and fills the cache. This expression is an analytical model, not an experimental result.

## A measurement that can falsify the model

| Arm | Initial state | Energy window |
|---|---|---|
| Cache disabled | Warm weights, empty reusable prefix state | First arrival through common end time |
| Cache enabled, cold | Same starting state | Includes fills, hits and evictions |
| Explicitly primed | Warm weights, empty cache before priming | Starts before priming and includes any wait for traffic |

Use the same prompt IDs, request order, generation settings, deadlines and output cap in paired blocks. Compare complete answers including finish reasons. Report hit requests / eligible requests, reused tokens / total input tokens, peak resident bytes and completed answers. A hit on a small prefix and a hit on a long prefix contribute equally to request hit rate but can avoid very different amounts of work. Track evictions and admission delays when cache growth competes with active contexts.

Plot gross cumulative joules versus completed requests for each arm, using independent traffic replays for uncertainty. An early crossing that reverses later has limited operational value. For accelerator designers, a useful follow-up varies copy bandwidth or KV capacity while holding the hit sequence fixed. This helps distinguish recomputation avoidance from the cost of moving state.

**Open question.** Does break-even survive a shift from frequent reuse to many one-off prefixes under a tight memory limit? Freeze both distributions before testing. [Related: charging idle residency](intermittent.md)
