# The Intelligence Efficiency Playbook

**Which change delivers more correct work on time for the same energy budget?** Start with the decision you own. Each guide identifies a comparison, a way it could mislead you and a test that could change your decision.

| Decision | Guide | Bring to review |
|---|---|---|
| Ship a smaller model, a different precision or a drafter? | [1 · Model design](models.md) | Paired task outcomes and memory budget |
| Invest in compute, memory, links or sensors? | [2 · Accelerator architecture](accelerators.md) | Phase bottleneck and counter coverage |
| Change batching, cache policy or startup behavior? | [3 · Inference systems](systems.md) | Arrival trace and warm / cold comparisons |
| Hold an agent’s state across a tool call? | [4 · Agentic AI](agents.md) | Task timelines, capacity and cost |
| Accept an efficiency claim? | [5 · Measurement and verification](measurement.md) | Frozen contract, evidence and uncertainty |

[Manifesto](manifesto.md) · [Evidence index and glossary](evidence.md) · [Existing technical articles](../publications/README.md)

## Start with a failure you can reproduce

Run the [CPU benchmark](../../README.md#run-the-cpu-benchmark). **Synthetic example.** Three of nine requests qualify. The window uses 180 simulated joules, including 48 in the idle tail. Reporting 20 J per completion instead of 60 J per qualified answer would make a failing service look three times as efficient on a different objective. Removing the tail would change the boundary again.

Ask a reviewer to explain why replay succeeds when service fails. Then use the [verification checklist](measurement.md#review-checklist) on your own baseline. The [evidence index](evidence.md) distinguishes reproducible software results, historical summaries, literature and prospective tests.
