# More Intelligence per Watt: Our Founding Vision

**AI Inference Power & Energy Lab · Technical publication draft**
**Status:** Publication candidate — pending independent review. Not a commercial claim.

## Abstract

Our founding question is simple: how many joules does it take to deliver one correct AI answer on time? We argue that energy efficiency in inference must be measured per *qualified* answer — correct and within deadline — rather than per token or per second. A faster decoder that changes the answer, or a queue that pushes an accurate answer past its deadline, still consumes energy. This draft states the vision, the measurement boundary, and the evidence standards we apply. It reports no hardware ranking, no savings percentage, and no autonomous capability.

## 1. The question

An inference service converts electricity into answers. The meter runs whether the answer is right, wrong, late, or never arrives. Dividing energy by raw tokens rewards speed without accountability; dividing by completed answers rewards completion without correctness. Neither tells an operator whether a change was worth it.

We propose **joules per qualified answer (JQA)**:

```
JQA = gross window energy / answers that are correct and on time
```

The numerator is gross: successful work, failed attempts, retries, queueing and any idle time inside the measurement window all count. The denominator counts only answers that pass an output oracle and meet both the first-token and completion deadlines. With zero qualified answers, JQA is undefined and is withheld, not estimated.

## 2. What the public evidence shows

All figures below reproduce numbers already published in this repository. None is a new measurement, and none ranks hardware.

### Figure 1 — CPU burst fixture (synthetic)

![Joules per qualified answer for the CPU burst fixture](../visuals/graphs/graph-burst-qualification.png)

Nine synthetic requests in an 18 s window at a simulated 10 W board draw. Three qualify (correct and on time), five are correct but late, one is wrong and late. Gross energy is 180 simulated J, including a 48 J idle tail in the final 4.8 s.

`180 J ÷ 3 qualified = 60 simulated J per qualified answer.`

This is a scripted fixture used to test the verifier. The service fails by design even when the independent replay passes. It contributes no physical observation.

### Figure 2 — Deadline sensitivity (illustrative)

![First-token deadline sensitivity of JQA](../visuals/graphs/graph-deadline-sensitivity.png)

Holding gross energy at 100 J, moving one request's first-token time from 499 ms to 501 ms (across a 500 ms inclusive deadline) drops timely-correct answers from 4 of 4 to 3 of 4 and raises JQA from 25.00 to ≈33.33 J. A 2 ms change moves the ratio by a third. This is illustrative arithmetic: it isolates the denominator but does not establish why latency changed.

## 3. Measurement boundary

Joules are not free to reassign. Board, host, rack and facility measurements answer different questions:

- **Board:** GPU rails and auxiliary feeds; excludes CPU and facility power.
- **Host:** CPU, memory and GPU together.
- **Facility:** rack, cooling and power conversion.

Overlapping intervals are counted once in the gross window. A tail already inside the window is a diagnostic slice, not additional energy. Telemetry cannot apportion board joules to individual kernels; attributing a change requires matched windows and independent replay.

## 4. What we do not claim

- No device ranking (RTX 3090, H200, B300 and MI300X studies used different workloads and runtimes).
- No energy or cost savings percentage.
- No autonomous optimization, predictive accuracy, or fleet forecast.
- No physical calibration result; board-power validation remains an unfunded proposal.

When evidence is insufficient, we present a conceptual illustration or a future research direction, not a result.

## 5. Research direction

More intelligence per watt is a goal, not a demonstrated outcome. Advancing it requires reproducible measurement, controlled comparison under unchanged demand, and independent verification before any recommendation. Production deployment remains on hold.

## References (public, in this repository)

- [Public claim ledger](../research-progress.md#public-claim-ledger) — burst, traffic, draft, inventory and owned measures.
- [Run the CPU benchmark](../../README.md#run-the-cpu-benchmark) — executable serial traffic fixture.
- [Joules per qualified answer visual](../visuals/hero-joules-per-answer.svg).
- [Measurement boundary visual](../visuals/infographic-measurement-boundaries.svg).
- [Verification](../publications/verification.md) — independent replay and eligibility.

---

*More Intelligence per Watt — Measured, Verified, and Eventually Learned. This draft is a publication candidate and expresses no claim beyond the public evidence cited.*
