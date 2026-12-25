# Why AI Inference Efficiency Is More Than Tokens per Second

**AI Inference Power & Energy Lab · Technical publication draft**
**Status:** Publication candidate — pending independent review.

## Abstract

Tokens per second is a throughput measure, not an efficiency measure. A service can emit tokens quickly while delivering wrong answers, missing deadlines, or stranding capacity in idle tails. This draft shows why efficiency must be judged on qualified work per joule over a complete window, using public synthetic and historical summaries only. It reports no ranking and no savings claim.

## 1. Tokens per second answers a different question

Tokens per second tells you how fast a decoder emits text. It does not tell you:

- whether the tokens are correct,
- whether they arrived before the deadline,
- how much energy was spent on work that did not qualify,
- whether one request's speed delayed another's.

A faster decoder that changes a close token choice has not improved efficiency; it has changed the output. Efficiency requires an oracle and a deadline alongside the clock.

## 2. Public evidence: throughput vs. exactness

![MI300X code-prompt throughput by verification method](../visuals/graphs/graph-mi300x-throughput.png)

![MI300X exactness: answers matching all target-only tokens](../visuals/graphs/graph-mi300x-exactness.png)

On the MI300X code prompt (medians from three instrumented runs), target-only throughput was 222.1 tok/s, GPU drafting 151.7 tok/s, and GPU drafting with serial verification 97.6 tok/s. Serial verification is slowest, yet it is the only mode in which all 12 patched answers matched all 512 target-only tokens; default verification matched 0 of 12. Close token choices at code position 205 and prose position 133 reversed ranking under parallel verification and were restored by serial checks.

Throughput fell while exactness rose. Judging by tokens per second alone would have selected the faster, less reliable mode. Correctness is part of efficiency.

Limits: two prompts only. Exactness is relative to target-only output. No energy measurement accompanies these throughput figures, and no cross-model or cross-device ranking follows.

## 3. Late answers still consume energy

![CPU burst fixture outcome breakdown](../visuals/graphs/graph-burst-qualification.png)

The serial CPU burst fixture ran nine synthetic requests. Three qualified (correct and on time), five were correct but late, and one was wrong and late. Gross energy was 180 simulated J over 18 s, including a 48 J idle tail. The five late correct answers and the one wrong late answer consumed energy but did not qualify.

`180 J ÷ 3 qualified = 60 simulated J per qualified answer.`

A tokens-per-second view would count all nine deliveries; a qualified-answer view counts three. The difference is the cost of speed without service.

This is a synthetic fixture; the service fails by design even though the replay passes. No physical observation is contributed.

## 4. Deadlines change the ratio more than the speed

A 2 ms change in one first-token time (499 → 501 ms across a 500 ms inclusive deadline), with gross energy fixed at 100 J, moves JQA from 25.00 to ≈33.33 J. Service is not a single number; it is a distribution over deadlines, and efficiency must aggregate over qualified outcomes, not peak throughput.

## 5. What we do not claim

- No hardware ranking; the RTX 3090, MI300X and CPU summaries used different workloads, runtimes and boundaries.
- No joules-per-token benchmark; tokens per second is explicitly not the efficiency metric here.
- No savings percentage or deployment recommendation.

## References (public, in this repository)

- [MI300X decoding summary](../../README.md#findings-from-gpu-inference-lab).
- [RTX 3090 traffic summary](../../README.md#findings-from-gpu-inference-lab).
- [CPU burst fixture](../../README.md#run-the-cpu-benchmark).
- [Public claim ledger](../research-progress.md#public-claim-ledger) — throughput, draft, burst and illustrative deadline measures.
- [Performance versus correctness visual](../visuals/infographic-performance-vs-correctness.svg).
- [Inference request lifecycle visual](../visuals/hero-inference-lifecycle.svg).

---

*This draft is a publication candidate and expresses no claim beyond the public evidence cited.*
