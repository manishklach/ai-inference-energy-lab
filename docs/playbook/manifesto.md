# Ten Principles for Energy-Efficient AI

These are guiding principles for design reviews. Each can be challenged against a particular workload. The [evidence index](evidence.md) distinguishes measurements, simulations and proposals.

1. **Count useful outcomes.** Define a correct, timely answer before comparing [models](models.md). A faster token stream can still deliver fewer usable answers.
2. **Draw the physical boundary.** Label the [metered domain and interval](measurement.md#draw-the-boundary-first). Work moved off the GPU can still consume energy elsewhere.
3. **Follow the bytes.** Trace [data movement](accelerators.md#follow-one-tensor-through-the-hierarchy) from source to destination. Reserved capacity alone cannot tell you how much crossed a link.
4. **Design compute and memory together.** Test whether [additional arithmetic throughput](accelerators.md#diagnose-before-allocating-silicon) can be fed at the actual batch size and context length.
5. **Separate operating phases.** Measure [prefill, decode](systems.md#separate-startup-prefill-and-decode) and [idle intervals](systems.md#charge-the-quiet-intervals) separately where possible. Recheck the whole service.
6. **Keep the cost of failure.** Charge retries, cancellations and failed attempts inside the [declared window](measurement.md#specify-what-can-win). Count each successful objective once.
7. **Evaluate the complete agent task.** Follow [tool calls, waits and resumption](agents.md#follow-the-task-across-calls) through the final outcome, including effects on other users.
8. **Design for observability.** Give engineers [timestamps, counter semantics and validity signals](accelerators.md#proposed-observability-interface) so they can test a hardware explanation.
9. **Test whether uncertainty changes the winner.** Challenge [timing, order and measurement error](measurement.md#test-what-can-reverse-the-decision) before acting on a small difference.
10. **Promote only supported gains.** Require a [replayable comparison](measurement.md#review-checklist) that meets the service contract. Withhold the efficiency claim when the evidence cannot distinguish the options.

[Choose a guide](README.md) · [Inspect the public claim ledger](../research-progress.md#public-claim-ledger)
