# Learning from Negative Results in Inference Research

**AI Inference Power & Energy Lab · Technical publication draft**
**Status:** Publication candidate — pending independent review.

## Abstract

A null result is still evidence: a faster batch that misses deadlines, a cache that does not repay its prime, a meter comparison that cannot resolve two policies. This draft argues that negative and inconclusive outcomes should be published with the same rigor as positive ones, using public examples of withheld comparisons and incomplete studies. It reports no conclusion that any approach fails in general.

## 1. Why negative results matter

Inference efficiency is full of trade-offs: batching raises throughput while delaying the next request; cache reuse saves compute while consuming slots; selective model use improves correctness on some inputs and introduces errors on others. An intervention that improves the average can hide a regression. Publishing only successes distorts the decision landscape.

A result that withholds a comparison — because the boundary is incompatible, the meter has a gap, or the control moved as much as the candidate — is an honest output, not a failed experiment.

## 2. Public examples

### Withheld comparison: H200 ENERGY-06

An incomplete crossover lost required diagnostic coverage before completing both orders. Successful early windows could not rescue the comparison. The verdict remains incomplete: no conclusion about which arm used less energy.

### Withheld comparison: MI300X drafting

Parallel draft verification changed a close token choice on two prompts. Serial checks restored exact output but at a throughput cost. The result is exactness, not an energy verdict; no energy measurement accompanied the throughput figures.

### Incomplete comparison: RTX 3090

Three schedules on one board showed spacing raised median board energy per completed answer by 9.1% over back-to-back, but one board cannot establish a fleet policy, and there is no qualification or independent accuracy claim.

### Owned deadline cliff

A synthetic fixture qualified 9/9 at a 400 ms deadline and 0/9 at 399 ms. One millisecond moves the ratio from full qualification to zero. This illustrates why deadlines must be prespecified, not that deadlines cause failures in general.

All of these are scoped summaries or synthetic illustrations; none supports a general negative claim.

## 3. What to publish alongside a null result

- The prespecified boundary and deadline rules.
- What was compared and on what workloads.
- Why the comparison was withheld or inconclusive.
- What evidence would reverse the withholding.
- The limitations of the sample (one board, two prompts, synthetic values).

## 4. What we do not claim

- That any technique generally fails.
- That negative results are more trustworthy than positive ones.
- Any deployment recommendation derived from a null result.

## References (public, in this repository)

- [An incomplete comparison](../research-progress.md#an-incomplete-comparison).
- [MI300X decoding summary](../../README.md#findings-from-gpu-inference-lab).
- [RTX 3090 traffic summary](../../README.md#findings-from-gpu-inference-lab).
- [Public claim ledger — owned, draft, traffic](../research-progress.md#public-claim-ledger).
- [When to withhold a comparison](../research-progress.md#when-to-withhold-a-comparison).
- [Failure or missing evidence](../publications/failure-or-missing-evidence.md).

---

*This draft is a publication candidate and expresses no claim beyond the public evidence cited.*
