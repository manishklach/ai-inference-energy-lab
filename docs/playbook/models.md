# 1 · Energy-efficient model design

[Playbook](README.md) / Model research · [Evidence and definitions](evidence.md)

**Which model delivers the most qualified answers per joule at the intended context and traffic mix?** Freeze the user tasks before choosing a checkpoint. Allow each model its required prompt format, record the rendered input and tokenizer, and compare outputs against one task contract. A model that cannot fit a required context has failed that case.

## Budget the weights and the live state separately

Parameter count helps estimate storage. Multiply each tensor’s element count by its stored bytes and include scales, padding, embeddings and untied heads. Then ask which weights each step actually reads. A dense stack typically traverses every layer. A mixture of experts routes tokens through selected experts, yet may need all experts resident. A diverse batch can activate many experts and create uneven queues or cross-device exchanges. Compare routed tokens per expert, link bytes and tail latency before crediting fewer active parameters. See the [sparsity research](evidence.md#model-research).

For a uniform decoder with full retained context, no sharing or padding and equal key and value precision, a logical capacity estimate is

~~~text
KV bytes = 2 × layers × KV heads × head width × bytes per element
             × sum of retained token counts across sequences
~~~

The factor two counts keys and values. Multi-head attention typically uses one KV head per query head. Grouped-query attention (GQA) shares each KV head across a group. Multi-query attention (MQA) shares one across all queries. In heterogeneous layers, sum the per-layer terms.

**Illustrative calculation.** With 32 layers, 8 KV heads, width 128 and two bytes per element, one sequence adds 128 KiB per retained token, or 1 GiB at 8,192 tokens. Halving KV heads halves this logical term. It does not establish half the traffic or energy. Allocator pages, shared prefixes, sliding windows and quantization metadata change resident bytes. Record allocated bytes and measured memory traffic separately.

## Compare the two execution regimes

During prefill, many prompt positions can share matrix work. Full attention has a growing number of position pairs. Tiling can reduce temporary score storage and transfers. During autoregressive decode, each step adds new state and may revisit a growing history. At low batch size, weight movement can dominate. At long contexts, KV reads may matter more. Cache locality and reuse determine which reads reach external memory.

Test short and long prompts at matched output budgets, then vary active batch size separately. Record prompt throughput, time to first token, token gaps, peak allocation and available memory counters. Compare [IO-aware attention](evidence.md#execution-research) with the original implementation at equal math and output quality. Repeat with growing histories before using a fixed-step result to size a service. [Phase evidence](evidence.md#lab-observations) explains the limitation.

## Treat precision as a change to the execution path

| Candidate | What could improve | What to challenge |
|---|---|---|
| FP16 or BF16 baseline | Both store two bytes per element. BF16 trades fraction precision for exponent range relative to FP16. | Pin accumulation type and compare overflow, small margins and task quality. |
| FP8 on supported hardware | Smaller operands and native tensor operations | Inspect scaling, clipping, conversion and higher-precision fallbacks. |
| INT8 or INT4 weights | Fewer stored weight bytes | Check group scales, outlier paths, dequantization and actual kernel selection at each batch. |
| Quantized KV | More retained context in the same capacity | Change KV alone. Test long-range retrieval and decode gaps, including conversion costs. |

Use a separate calibration set when fitting scales. Keep evaluation families held out. Log real dispatch and memory high-water marks. An unsupported format can silently change the runtime path. [Precision references](evidence.md#model-research) describe techniques, not energy guarantees.

## Count rejected proposals

Against target-only decoding, record draft time, proposals, accepted draft tokens, committed tokens per verification pass, target verification cost and rollback work. Include both models in the energy boundary. A high acceptance fraction can still lose when the draft is expensive or competes for bandwidth.

**Lab summary.** In the [MI300X study](../research-progress.md#public-claim-ledger), default verification matched target-only IDs in 0 of 12 comparisons and serial checks in 12 of 12. The repeats cover two prompts. Locate the first divergent token and compare target logits on the same prefix before blaming the drafter. A [distribution-preserving algorithm](evidence.md#model-research) does not guarantee identical greedy IDs across numerical implementations. Exactness and semantic adequacy need separate tests.

## Decide on qualified work

**Illustrative arithmetic only.** Two candidates each generate 1,000 tokens across 100 offered tasks at the same boundary. A uses 100 J and qualifies 90 answers. B uses 80 J and qualifies 60. B improves from 0.10 to 0.08 J/token but worsens from 1.11 to 1.33 J per qualified answer. Even a favorable ratio cannot excuse a missed quality floor.

### Design checklist

- Have you frozen quality, context support, response budgets and acceptable regression before the comparison?
- Are you changing one variable, or reporting a whole-stack comparison?
- Can the reviewer reproduce output differences and see fallback rates, failures and energy per task family?
- Does the gain survive [paired measurement](measurement.md) at the deployment mix?

**Open question.** At what context length does KV compression improve qualified work after accounting for conversion and long-context errors? Compare matched precision variants before changing attention architecture.

Next · [Trace the hardware bottleneck](accelerators.md)
