# Choosing a denominator for inference energy

Can two services reverse order on energy efficiency when judged by the answers users actually receive? Yes. A token measures emitted work. An answer measures a completed request. A useful answer requires a declared quality rule and, for an interactive service, a delivery deadline. Each denominator answers a different engineering question.

Let $E$ be gross board joules over the workload window, $T$ the emitted output tokens, $N$ the completed requests, and $Q$ the requests meeting every qualification rule. Report $E/T$, $E/N$, and $E/Q$, along with the counts. Keep energy spent on failed answers and retries in the numerator. If $Q=0$, report zero qualified answers and an undefined ratio.

| Illustrative arithmetic only | Energy | Output tokens | Completed | Qualified | J/token | J/qualified answer |
|---|---:|---:|---:|---:|---:|---:|
| Configuration A | 120 J | 240 | 6 | 3 | 0.50 | 40 |
| Configuration B | 100 J | 160 | 6 | 5 | 0.625 | 20 |

A produces more tokens per joule in this constructed example. B serves a qualified answer for half the energy. The table alone cannot explain why. Output length, early stopping, retries, queueing and differences in answer quality could each affect the ranking.

## Design the qualification rule first

For deterministic code generation, qualification might require a successful finish, a passing functional test and client-observed first-token latency below a declared threshold. For summarization, a blinded rubric may be more appropriate. Freeze the rubric, evaluator version, latency clock and treatment of refusals or truncated responses before comparing configurations. Keep submitted requests in the inventory even when a request emits no tokens. For pooled totals, divide summed joules by summed counts. An unweighted average of per-run ratios gives a small batch as much influence as a large one.

The public harness excludes EOS from emitted-token counts and records completion, median local TTFT and a pooled p99 gap. Its J/answer field uses *completed* answers. Computing J/qualified answer requires a per-request evaluator and delivery record in addition to the CLI output. Accuracy targets and service scenarios are likewise explicit parts of established inference benchmarking practice. [Harness counting rules](../../harness.py) · [MLCommons inference scenarios](https://mlcommons.org/benchmarks/inference-datacenter/)

## Implication for accelerator comparisons

A faster decoder may spend its saved time generating longer responses. For a capacity planner, joules per qualified answer at the offered load can expose this change. For a kernel engineer, fixed token counts still help isolate execution cost. Report both with a common meter boundary, especially when two systems have different amounts of host-side work.

**Open question.** Does the ranking survive a stricter interactive latency target or a shift from short to long answers? Evaluate those as prespecified sensitivity analyses on the same request set. [Related: independent claim verification](verification.md)
