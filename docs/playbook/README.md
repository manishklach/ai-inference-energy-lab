# The Intelligence Efficiency Playbook

Run `python tools/audit_coding.py examples/coding/task.json` from the checkout. Count the failed edit and repair in the [whole task](../../examples/coding). Compare with [scheduled answering](../traffic.md#scheduled-stepping), where an incorrect answer consumes energy but cannot qualify. Both examples use simulated inputs.

**The Science of Designing More Energy-Efficient Intelligence**

Five engineering guides for choosing between two designs when speed, quality and electricity use point in different directions. Each guide connects a decision to a mechanism, a test and a reason the recommendation might fail.

[Ten guiding principles](manifesto.md) · [Evidence index](evidence.md) · [Glossary](evidence.md#shared-glossary)

**Runnable guide** · [Keep the cache or free a slot?](agents.md#cache-lab) Change the available slots, tool pause and deadline in a synthetic service. Inspect which request missed its budget and why the efficiency ranking changed.

**Reading the evidence** · Use [the public ledger](../research-progress.md#public-claim-ledger) to separate physical summaries from synthetic controls. The [Atlas questions for each guide](../research-roadmap.md#questions-behind-the-playbook) are proposals. The [profiling guide](../kernel.md#energy-aware-profiling) explains what a recorded event can establish.

## Choose your decision

1. **Model developers** · [Model design](models.md)

   Will a smaller cache, lower precision or a draft model preserve the answers users need?
2. **Accelerator designers** · [Accelerator architecture](accelerators.md)

   Would more compute, memory bandwidth or better observability resolve the bottleneck?
3. **Inference providers** · [Inference systems](systems.md)

   Does a batching or cache policy still help at the same arrivals and deadlines?
4. **Agent engineers** · [Agentic AI](agents.md)

   Should a waiting agent retain state if other tasks need the capacity?
5. **Researchers and reviewers** · [Measurement and verification](measurement.md)

   Could timing error, measurement scope or trial variation reverse the decision?

[See the proposed experiment behind each guide](../research-roadmap.md#questions-behind-the-playbook).

## Start with a failure you can reproduce

Run the [CPU benchmark](../../README.md#run-the-cpu-benchmark). **Synthetic example.** Three of nine requests qualify. The window uses 180 simulated joules, including 48 in the idle tail. Dividing by all nine completions gives 20 J per completion. Dividing by the three correct, timely answers gives 60 J per qualified answer. The same trace answers two different questions.

Replay succeeds because the recorded outcome can be reconstructed. Service fails because six requests miss the contract. Use the [review checklist](measurement.md#review-checklist) to make the same distinction in your system.

## Apply the guides

1. Pick a baseline, a candidate and a task the user needs completed. Decide in advance what counts as correct and on time.
2. Follow the relevant guide to name the resource you expect to change. Write down an observation that would contradict your explanation.
3. Use the [evidence index](evidence.md) to check what readers can reproduce. Compare matched trials and report the result with its boundary and uncertainty.

**What remains open?** Public fixtures demonstrate software behavior. Selected hardware summaries cover particular devices and workloads. They cannot identify a universally best model, scheduler or chip. Independent board calibration remains [proposed](../board-power-validation.md).

## Challenge a recommendation

Follow the [contribution guide](../../CONTRIBUTING.md). Name the principle, the condition where it fails, the expected and observed outcomes, and a small reproducible example. Include units, timing and the source of uncertainty. Use synthetic or rights-cleared inputs. Keep credentials, customer prompts and restricted traces out of public issues.

[Technical articles](../publications/README.md) · [Research roadmap](../research-roadmap.md) · [Lab home](../../README.md)
