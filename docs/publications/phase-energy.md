# Estimating prefill and decode energy from paired workloads

How can a developer estimate the energy of continuing an answer when GPU telemetry cannot resolve each token? Define two workloads whose difference has a useful physical interpretation. Start by deciding where the first token belongs. Here, “through first token” includes prompt processing, first-token projection and selection. “Continuation” begins after that boundary.

Prefill can process multiple prompt positions together. Each continuation step depends on earlier outputs and attends to a growing context. Batch composition and memory traffic therefore matter. Comparing the first half and second half of a power trace by wall time provides no assurance that they contain the same operations.

~~~text
short arm   admit → process prompt → select token 1 → complete
long arm    admit → process prompt → select token 1 → ... → token K → complete
            |____________ independently metered repeated-request windows ____________|
~~~

## A paired estimate

In each block, repeat one fixed prompt $n_s$ times to the first token and $n_l$ times to a fixed length $K>1$. Use a fresh request and identical cache policy each time. Measure gross board energies $E_s$ and $E_l$. Two quantities follow:

- $E_s/n_s$ is observed whole-window energy per short completion. It includes admission, synchronization and residency.
- $(E_l/n_l-E_s/n_s)/(K-1)$ estimates marginal joules per added token over those contexts. It depends on comparable starting states and completion behavior.

Randomize arm order across independent blocks. Check that long answers have the specified length and share their first token with the short reference. Record finish reasons. A model that emits EOS early changes the operation count; do not silently divide by the requested cap. Compare endpoint-only measurement to instrumented measurement, retain idle controls, and inspect temperature and clocks. Derive uncertainty from paired block estimates. Thousands of tokens from one block still share its meter history.

## Interpreting the difference

The long arm might use a different scheduler path or batch shape. Then its difference includes that change. A small positive difference between noisy large energies can even yield an interval spanning zero. Report that interval and the unsupported attribution. Repeating more requests improves endpoint resolution but cannot fix a systematic change in what the engine executes.

For accelerator design, vary prompt context and concurrency separately. A rising continuation cost with context is a reason to investigate KV traffic. Distinguishing memory, compute and interconnect contributions requires additional counters or controlled interventions. The public decoder and meter expose the execution and measurement boundaries needed to design a reproduction; this article reports a proposed method. [Public decoder](../../qwen_compact.py) · [Meter limitations](board-energy.md)

**Open question.** Does the marginal estimate remain stable if the continuation is divided into early and late context ranges? Use independent length-paired windows before assigning a context-dependent energy cost.
