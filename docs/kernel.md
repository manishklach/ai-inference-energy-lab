# GPU event replay

The v0.2.0 source archive omitted the synthetic JSON file. Use a checkout containing [the pinned fixture](../examples/kernel/synthetic.json). Only the synthetic example is affected by this omission.

Run from the source root with Python 3.10+.

```sh
python -m energybench.kernel_trace examples/kernel/synthetic.json ef10bbf1004b52eafc6b1f8baa72c101f139830525c8bbd7ea6036bedb2648e8
python -m unittest discover -s tests -p test_kernel_trace.py
```

Three synthetic complete events occupy 8 μs of a 10 μs span. Their durations sum to 11 μs because two streams overlap. Compare the printed nanoseconds with the tests. The digest checks bytes against a trusted pin. It cannot authenticate the producer.

## How to collect a compatible trace

On approved hardware, use [PyTorch Profiler](https://docs.pytorch.org/docs/stable/profiler.html) with GPU activity enabled around a warmed, synchronized workload. Export Chrome JSON. Retain the raw file under access control and record its SHA-256 separately. Inspect events for arguments containing sensitive inputs before sharing. Require complete X events with category kernel, numeric microsecond timestamps and durations and integer device and stream IDs. Other formats need explicit conversion. Use one process and clock per file. The parser ignores other categories and rejects empty censuses.

## Relationship to the traffic harness

Frozen input → ordinary service run → qualification and power check. A **separate** run with the same inputs → profiler trace → overlap census. Record matched plain, markers-only and profiled runs, rotate order, check outputs and report timing perturbation. Check lost events in the original profiler. Event start is device execution time. CPU launch order, synchronization, graph replay and phase ownership require correlated records. Unobserved fields stay null.

Neither union time nor allocation size measures cache traffic, bandwidth, occupancy or energy. Obtain named device counters with documented units and permissions for those questions. Report replay passes. Keep L2, on-chip shared memory, external memory and host transfers separate. Never allocate board joules in proportion to kernel duration. See [traffic evaluation](traffic.md).
