# More Intelligence per Watt: Measuring Useful AI Efficiency

**Research question.** How much accepted work can a serving system deliver within an energy budget? A useful unit must have an acceptance test. For a structured extraction task, a syntactically valid JSON response is only the first check. The fields must agree with the answer key and reach the caller before its deadline. Freeze those checks and the policy for abstentions before sampling any configurations.

## A fleet operator's decision

Consider two synthetic windows of 100 requests, each lasting ten seconds. Both use 500 J at the board boundary. A emits 10,000 tokens and qualifies 80 requests. B emits 8,000 and qualifies 90. A wins on tokens per joule, 20 versus 16. B wins on joules per qualified task, 5.56 versus 6.25. The difference comes from the output and quality denominator. A longer answer may satisfy the task, repeat itself, or fail a parser. Count accepted answers directly.

Record all attempts, including work discarded by a retry. If five answers have no reliable labels, report known successes, known failures and unresolved labels. With 80 known successes and five unknown, the possible energy cost per success spans 500/85 to 500/80 J. Publishing a single figure requires resolving the unknowns or explicitly choosing a conservative bound.

## Reproduce the comparison

Freeze the tokenizer, request sequence, evaluation rubric, arrival schedule and latency budget. Issue each configuration in counterbalanced order over multiple independent windows. Join completions to request IDs before joining meter data. Predeclare where the energy window opens and closes. Report the accuracy and latency distributions alongside total measured energy. Estimate differences over windows; a thousand tokens from one answer still share one execution.

The synthetic example describes a board sensor. Whole-server capacity planning needs a compatible system boundary. MLPerf Inference provides scenario-specific performance and accuracy requirements that can inform experimental design. A custom workload needs its own published acceptance criteria. [MLCommons Inference Datacenter](https://mlcommons.org/benchmarks/inference-datacenter/)

**Open question.** Does the preferred configuration change when the workload includes valid abstentions or a stricter deadline? Replay the same inputs with separately declared acceptance policies before changing the serving stack.
