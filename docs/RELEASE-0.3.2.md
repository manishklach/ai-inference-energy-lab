# v0.3.2 · The Intelligence Efficiency Playbook

**The Science of Designing More Energy-Efficient Intelligence**

[Open the Playbook](playbook/README.md) · [Ten guiding principles](playbook/manifesto.md) · [Evidence index and glossary](playbook/evidence.md)

Which design delivers more correct answers on time for the same energy budget? This release brings five engineering guides together around that question. Start with a decision, identify the resource you expect to change, then choose a comparison that could prove your explanation wrong.

## Five decisions to take into a design review

1. **[Model design](playbook/models.md)** — Compare precision, attention and speculative decoding against the same user tasks. Work through an illustrative case in which a model uses less energy per token but more energy per qualified answer.
2. **[Accelerator architecture](playbook/accelerators.md)** — Test whether compute, memory movement or submission gaps limit the workload. Review proposed sensor and timing capabilities for future hardware.
3. **[Inference systems](playbook/systems.md)** — Compare batching, cache reuse and startup under a declared traffic schedule. Preserve queueing, missed deadlines and the quiet interval after the last response.
4. **[Agentic AI](playbook/agents.md)** — Compare retention, recomputation and offload through a complete tool call. Account separately for measured board energy, invoiced cost and capacity displaced by waiting agents.
5. **[Measurement and verification](playbook/measurement.md)** — Decide when an apparent improvement survives timing error, measurement disagreement and variability across trials. Withhold the claim when the evidence cannot resolve the difference.

## Try the central example

Run this synthetic example from a checkout of this release in a Python 3.10+ virtual environment. Choose a fresh output directory. No model, GPU or credentials are needed.

~~~sh
python -m pip install .
python -I tools/demo.py trial
python -I tools/audit_traffic.py trial
~~~

The fixture offers nine requests. Three meet both correctness and service requirements. The simulated window uses 180 J including 48 J of idle tail. That is **60 simulated joules per qualified answer**, compared with 20 per completion. Both verifiers reject a changed copy. Independent replay succeeds because it reconstructs the service failure correctly.

Use the [BOARD-REF-01 simulation](board-power-validation.md#synthetic-demonstration) to explore a different failure mode. Two simulated board signals can pass an internal consistency check yet favor different schedules. The proposed external measurement setup remains uncalibrated.

## Evidence and compatibility

The [README](../README.md) now connects tools, evidence and guidance. The [public claim ledger](research-progress.md#public-claim-ledger) sets the scope of historical GPU observations. The Playbook distinguishes those summaries from runnable synthetic checks, external literature and proposed experiments. Restricted hardware traces are not part of this release.

This documentation release preserves the v0.3.1 commands, Python interfaces, fixture digests, qualification rules and measurement thresholds. No migration is required. It introduces no new physical benchmark result or autonomous hardware controls.

[Playbook integration PR #51](https://github.com/manishklach/ai-inference-energy-lab/pull/51) · [Publication index](publications/README.md)
