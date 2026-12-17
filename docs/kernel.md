# GPU event replay

The v0.2.0 source archive omitted the synthetic JSON file. Use a checkout containing [the pinned fixture](../examples/kernel/synthetic.json). Only the synthetic example is affected by this omission.

Run from the source root with Python 3.10+.

```sh
python -m energybench.kernel_trace examples/kernel/synthetic.json ef10bbf1004b52eafc6b1f8baa72c101f139830525c8bbd7ea6036bedb2648e8
python -m unittest discover -s tests -p test_kernel_trace.py
```

Three synthetic complete events occupy 8 μs of a 10 μs span. Their durations sum to 11 μs because two streams overlap. Compare the printed nanoseconds with the tests. The digest checks bytes against a trusted pin. It cannot authenticate the producer.

## Energy-aware profiling

**Working today.** The synthetic replay above measures event overlap in a trace. The [Observatory](gpu-dvfs-observatory.md) can separately report supported device sensors. Running both commands does not synchronize them.

**Research direction.** Consider a long pause in a CUDA timeline. A missing kernel could reflect a host wait, a memory transfer on another stream or a dropped record. Compare the request and tool timeline with launch, execution, copy and synchronization intervals. Keep native timestamps, show the alignment uncertainty and check for lost events. Compare like arrivals with and without detailed tracing before interpreting a change in latency.

| Evidence | Question it can answer | Open question |
|---|---|---|
| Complete execution trace | Which recorded intervals overlap? | Why did a gap occur? |
| Aligned board power, clocks and temperature | Did a state change coincide with work? | Which component consumed the energy? |
| Repeated controlled change with verified outputs | Did the service use fewer gross joules per qualified answer under these conditions? | Will it generalize to other workloads? |

Count shared board energy once. A timeline cannot divide it into measured kernel joules. [Independent board validation](board-power-validation.md) addresses a separate accuracy question. EnergyPilot recommendations remain a future goal subject to [review gates](product-roadmap.md#implementation-dependencies).

## Reading a CUDA timeline

![Illustrative prefill and decode intervals with host waits, kernels, a copy and sparse power observations](cuda-timeline.svg)

*Illustration only. Horizontal position shows order. The power markers indicate observation times, with no numerical values.* The copy overlaps computation. The host can wait while the device is busy. A sensor sample can reflect several activities, including work before the displayed interval. The executable fixture above checks overlap only.

### Which overhead would a change remove?

- **CUDA Graphs** replay a recorded sequence. Compare host submission gaps and end-to-end latency, including capture and changes in shape.
- **Fusion** combines operations. A fused kernel might avoid writing and rereading an intermediate. Check supported memory counters alongside register use and occupancy.
- **Persistent execution and megakernels** can move scheduling inside a long-lived kernel. Fewer launches can coexist with longer waits for peers. Test fairness, synchronization costs, numerical accuracy and deadline misses under mixed arrivals.

These are research comparisons. A launch count alone cannot establish a speedup or energy saving. For a serving decision, use [matched service windows](playbook/systems.md) and [declare the measurement boundary](research-progress.md#reading-a-measurement).

## How to collect a compatible trace

On approved hardware, use [PyTorch Profiler](https://docs.pytorch.org/docs/stable/profiler.html) with GPU activity enabled around a warmed, synchronized workload. Export Chrome JSON. Retain the raw file under access control and record its SHA-256 separately. Inspect events for arguments containing sensitive inputs before sharing. Require complete X events with category kernel, numeric microsecond timestamps and durations and integer device and stream IDs. Other formats need explicit conversion. Use one process and clock per file. The parser ignores other categories and rejects empty censuses.

## Relationship to the traffic harness

Frozen input → ordinary service run → qualification and power check. A **separate** run with the same inputs → profiler trace → overlap census. Record matched plain, markers-only and profiled runs, rotate order, check outputs and report timing perturbation. Check lost events in the original profiler. Event start is device execution time. CPU launch order, synchronization, graph replay and phase ownership require correlated records. Unobserved fields stay null.

Neither union time nor allocation size measures cache traffic, bandwidth, occupancy or energy. Obtain named device counters with documented units and permissions for those questions. Report replay passes. Keep L2, on-chip shared memory, external memory and host transfers separate. Never allocate board joules in proportion to kernel duration. See [traffic evaluation](traffic.md).
