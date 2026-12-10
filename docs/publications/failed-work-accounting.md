# Accounting for failed and unfinished work in an energy benchmark

How many joules did it take to deliver a usable answer by its deadline? A completed stream, a correct answer and a qualified task can have different counts. The first design decision is which arrivals belong to the cohort. Otherwise moving failures into a retry window can make an unchanged service look more efficient.

## Choose a cohort before observing the meter

For an arrival cohort, admit requests between two predeclared times, stop admitting new work, then drain outstanding requests to their deadline. Include the energy of retries, queue drains and failed attempts up to that boundary. Record how many tasks arrived, how many are still outstanding at the cutoff, and how each reached its terminal state. Link attempt identifiers to a stable task identifier. A shared accelerator running background jobs can yield a measured whole-board total; attributing a fraction to this cohort needs additional isolation or a separately validated model.

~~~mermaid
flowchart LR
  A[Admit task] --> B[First attempt]
  B -->|Retryable error| C[Retry before deadline]
  B -->|Completion| D[Check output and deadline]
  C --> D
  D --> E[Qualified]
  D --> F[Incorrect or late]
  C --> G[Deadline expires]
~~~

Let E be joules for the complete predeclared window and Q the count of distinct tasks satisfying the frozen output and latency rules. Report E/Q together with Q/N for all N admitted tasks. E/Q is undefined when Q is zero. In a fixed-time traffic benchmark, report concurrent work crossing both boundaries. An arrival-cohort result and a fixed-time service result answer different capacity-planning questions.

## Worked synthetic comparison

Assume an isolated board, the same 20 arriving tasks in each configuration, identical outputs required, and a common deadline. All outstanding work drains before the measurement ends.

| Configuration | Completed tasks | Correct and on time | Total board energy | J/completion | J/qualified task |
|---|---:|---:|---:|---:|---:|
| A | 20 | 16 | 480 J | 24 | 30 |
| B | 18 | 18 | 486 J | 27 | 27 |

B consumes six more joules over the cohort, and its two failures must stay visible. It delivers two additional qualified answers, so the energy per qualified answer falls by 10%. The table alone cannot establish which configuration meets a production reliability requirement. For example, a separate minimum completion rate of 95% would exclude B. Publish the gates and their denominators before comparing ratios.

## Verification and uncertainty

A reviewer should be able to reconstruct the task-to-attempt map, recompute qualification, verify complete endpoint coverage and reproduce the energy integral. Test with one duplicated completion, one missing terminal event and an entirely failed cohort. These controls catch inflated denominators and undefined ratios. If the meter covers only the accelerator board, label that boundary explicitly. A system-level power claim requires a measurement arrangement appropriate to the whole system. [MLCommons inference benchmarks](https://mlcommons.org/benchmarks/inference-datacenter/)

For repeated independent cohorts, the ratio of summed energy to summed qualified tasks estimates the cost of a delivered answer across the observed traffic mix. An unweighted mean of cohort ratios gives each cohort equal influence and becomes undefined for zero-success cohorts. Resample entire independent paired cohorts when reporting uncertainty for a comparison. Before transferring a conclusion to a new accelerator, ask whether its measurement boundary, load mix, error recovery and deadline semantics match those of the original study. [Related article on choosing an energy denominator](useful-answer.md)
