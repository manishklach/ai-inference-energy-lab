# Where did an inference run fail?

A deployment can fail before the model receives a prompt. An answer can also be correct and still arrive too late. Which failures belong in a model accuracy score, and which belong in a service reliability report?

This guide uses a synthetic example. The unit of analysis changes at each boundary.

## Record the last confirmed transition

```mermaid
flowchart LR
  A[Allocation] --> B[Runtime ready]
  B --> C[Compute verified]
  C --> D[Model ready]
  D --> E[Request accepted]
  E --> F[First output]
  F --> G[Terminal event]
  G --> H[Grade and check deadlines]
```

Treat the diagram as a set of evidence requirements. Implementations can load components in a different order. Record an attempt identifier, the event source, monotonic timestamp, clock domain and a reference to the original event. Keep wall-clock time for matching provider receipts. Never subtract timestamps from unrelated clocks without a validated mapping.

| Last confirmed event | What to inspect next | What the evidence supports |
|---|---|---|
| Worker started | Runtime dependency checks and exit status | Startup reliability only |
| Accelerator enumerated | A known computation and checked result on the selected device | Device visibility only |
| Request accepted | Timeout, cancellation and stream records | A service attempt, even if there is no answer |
| First output received | Final event and completion status | First-response timing, potentially incomplete content |
| Response completed | Independent output oracle and deadlines | A correctness grade and a separate service grade |

An absent event can also indicate lost logging. Use independent receipts or server counters to distinguish a request that never arrived from one whose trace disappeared. Keep an unknown category when those sources disagree.

## Worked example with synthetic counts

Imagine four deployment attempts. One stops before serving. The other three admit 100 requests in total. Five time out, 95 return a gradable answer, 90 answers are correct and 82 of the correct answers meet all deadlines.

| Question | Calculation | Result |
|---|---|---:|
| How often did deployments reach serving? | 3 / 4 | 75% |
| How often did admitted requests finish? | 95 / 100 | 95% |
| How accurate were gradable answers? | 90 / 95 | 94.7% |
| How often did an admitted request deliver qualified work? | 82 / 100 | 82% |

The conditional accuracy estimate can rise when the hardest requests time out. Always report completion alongside it. To measure availability from the caller's perspective, also count requests rejected before admission. The table cannot answer that question without an offered-request log.

Suppose the three serving windows consumed 820 measured board joules in total, including failed requests. That gives 820 / 82 = 10 board joules per qualified answer. If startup for all four attempts used another 164 board joules in disjoint, equally validated windows, the expanded boundary gives 984 / 82 = 12. If startup telemetry is missing, withhold the expanded result. When no answers qualify, the ratio is undefined.

## Reproduce a failure before interpreting it

1. Freeze the exact runtime, dependency and model revisions. Exercise the deployed launch command inside that image, including argument parsing and resolution of the model configuration.
2. Test the handoff with a CPU fixture that checks input hashes and worker arguments. Label the accelerator boundary as untested until real compute succeeds.
3. Rebuild events from immutable bytes. Verify signature and expected digest separately. Remove a terminal event in a disposable copy and confirm that replay cannot silently return a completed answer.
4. Keep first-service and warm measurements separate. A slow first response alone cannot identify compilation, loading or queueing as the cause. Distinguish them with timed boundaries and a controlled repeat under a separately defined protocol.

Treat deployment attempts as clusters when quantifying uncertainty. A hundred requests on three deployments cannot supply a hundred independent deployment observations.

Related reading includes [failure versus missing evidence](failure-or-missing-evidence.md), [failed-work energy accounting](failed-work-accounting.md) and [reproducible release gates](release-gate.md).
