# Datasets for semiconductor research

A system trace can provide an arrival sequence, prompt and output lengths, service errors and token timing for workload replay. Preserve bursts and idle gaps when driving a simulator. Replaying only average request length loses the transitions that exercise batching and power management.

| Design question | System-level observation | Additional instrumentation |
|---|---|---|
| Does a memory-system change help decode? | Token gaps across matched sequence lengths | DRAM traffic, cache misses, occupancy and controlled placement |
| Does a compiler revision change execution? | Exact tokens and phase timings with frozen inputs | Compiler flags, binary hashes, kernel timelines and numerical controls |
| Does a scheduler improve service? | Per-request delay, completion and tail gaps | Queue visibility and matched arrivals across repeated hardware trials |
| Does a power policy improve useful work? | Metered energy over a workload and a task qualification rate | Calibrated power boundary, thermal state, clock domains and independent windows |
| Can a new system run the workload reliably? | Enumerated device, context creation, admission and completion | Firmware identity, diagnostics and repeat trials on other boards |

An idle-to-active board reading can arrive after the work it describes. Test timing alignment and meter resolution before assigning joules to individual phases. For silicon validation, use the trace to choose test stimuli; add on-chip counters and a validated simulator or physical reference to evaluate architecture hypotheses. See [dataset access](dataset-access.md).
