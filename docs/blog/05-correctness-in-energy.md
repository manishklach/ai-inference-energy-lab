# Why Correctness Must Be Part of Energy Optimization

**AI Inference Power & Energy Lab · Technical publication draft**
**Status:** Publication candidate — pending independent review.

## Abstract

Energy optimization that ignores correctness rewards fast wrong answers. A late correct answer and a fast wrong answer consumed the same joules, but only one qualifies. This draft argues that correctness and deadlines must be part of the efficiency objective, using the public burst fixture and the MI300X exactness result. It reports no savings and no ranking.

## 1. The qualification gate

An answer qualifies only when it is correct (passes an output oracle) and on time (meets both the first-token and completion deadlines). Everything else — late correct, wrong on time, wrong and late, timed out — does not qualify, yet its energy still counts in the gross window.

![Qualification gate decision flowchart](../visuals/flowchart-qualification-gate.svg)

![Performance versus correctness outcomes](../visuals/infographic-performance-vs-correctness.svg)

Optimizing for energy per token or per second can select a fast wrong answer over a slower correct one. Optimizing for energy per completed answer can select a late correct answer that missed its deadline. Neither is useful work.

## 2. Public evidence

### CPU burst fixture

Nine synthetic requests: three correct and timely, five correct but late, one wrong and late. Gross energy 180 simulated J over 18 s including a 48 J idle tail.

`180 J ÷ 3 qualified = 60 simulated J per qualified answer.`

The six non-qualifying requests consumed energy but delivered no qualified work. A tokens-per-second or completed-answers metric would overstate useful efficiency.

### MI300X exactness

Default draft verification matched 0 of 12 patched answers against target-only output; serial verification matched 12 of 12. Throughput fell from 151.7 to 97.6 tok/s while exactness rose to perfect. Speed without correctness is not efficiency.

Limits: two prompts, no accompanying energy measurement, no cross-model ranking.

## 3. Uncertainty and abstention

A justified refusal is not a missed answer. When evidence is insufficient, abstaining avoids a wrong answer at the cost of an unresolved question. Abstention and misses must be counted separately, and their consequences agreed upon before scoring. There is no efficiency gain in answering confidently and incorrectly.

## 4. What we do not claim

- No correctness threshold or quality floor.
- No energy savings from correctness filtering.
- No hardware or model ranking.
- No statement about deployment.

## References (public, in this repository)

- [CPU burst fixture](../../README.md#run-the-cpu-benchmark).
- [MI300X decoding summary](../../README.md#findings-from-gpu-inference-lab).
- [Public claim ledger — burst, draft](../research-progress.md#public-claim-ledger).
- [Uncertainty and abstention visual](../visuals/infographic-abstention.svg).
- [Evaluation principles](../evaluation-principles.md).

---

*This draft is a publication candidate and expresses no claim beyond the public evidence cited.*
