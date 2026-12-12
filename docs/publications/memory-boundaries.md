# Memory Intelligence: measuring the cost of moving data during AI inference

*Methods note 1.0. All numbers below are illustrative.*

Suppose an allocator reserves 8 GiB both before and after a prefix-cache change. The operator sees shorter queues. A chip designer asks whether doubling on-chip SRAM would do the same thing. Neither the allocation graph nor queue length answers that question.

## Choose the interface first

```text
             CPU memory
                 |   host transfers
       HBM or GDDR device memory
                 |   external reads and writes
          shared on-chip cache
                 |   cache transactions
         local SRAM and registers
                 |   operand accesses
              arithmetic
```

Count a byte once at the boundary under study. The same datum may traverse several boundaries. Adding their counters and labeling the sum HBM traffic overstates the quantity of interest. Separately record transactions, logical payload and bytes reported by the counter. Cache line fills, writebacks and compression can change their relationships.

HBM and GDDR have different physical interfaces. Comparing two complete devices also changes compute throughput, cache organization, placement and often software. A device comparison can select a deployment. Isolating a memory mechanism takes a narrower intervention.

## An arithmetic control

A hypothetical dense model has 16 attention layers, eight KV heads per layer, 64 elements per head and two bytes per element. K and V together require 2 x 16 x 8 x 64 x 2 = 32,768 bytes per retained position. At 2,048 positions that is 64 MiB per sequence. Four sequences with a shared 512-token prefix could avoid three duplicate prefix copies, or 48 MiB. This idealization assumes complete aligned blocks and ignores allocator metadata.

A simplified cache with room for two blocks sees the references A B C A B C. Least-recently-used eviction yields six misses. Reorder to A A B B C C and it yields three misses. With three slots the original sequence also yields three misses. This is a useful design ambiguity. Either scheduling or capacity can change the miss count. Grouping requests might hurt deadlines. Additional SRAM can consume area and leakage power. A software prefix cache also has different lookup keys and lifetimes from a hardware cache.

## Test the mechanism

1. Freeze the checkpoint, tokenizer, arrivals, output oracle, deadline and cache starting state. Include priming and idle time if the question concerns the entire service period.
2. Measure matched windows in randomized order. Retain each failed request. Cover prefill, steady decode and mixed batches separately. Prompt processing can reuse tiles. During generation the retained state grows. A token callback cannot locate a kernel boundary.
3. In an isolated diagnostic run, obtain hardware-specific read and write counts. Record GPU identity, metric definitions, unit conversions, dispatch coverage, clock alignment and replay passes. If a profiler repeats kernels, attribute only the intended work. Run a profiler-off control to quantify perturbation.
4. Report useful completions and tail latency beside bytes per qualified answer and board joules per qualified answer. Include work spent on failures in both numerators. If no task qualifies, leave both ratios undefined.

Consider ten qualified answers. A baseline moves 60 GB over 2 s at 150 W. A candidate moves 48 GB over 2.5 s at 132 W. External bytes per answer fall from 6 to 4.8 GB. Average bandwidth falls from 30 to 19.2 GB/s. Board energy per answer rises from 30 to 33 J. Lower sampled watts can coexist with a larger electricity bill per answer.

A first sensitivity bound uses transfer time = bytes / sustained bandwidth. At fixed transfer volume a 50% bandwidth increase cuts pure transfer time by one third. Compute, launch and exposed synchronization time can dilute that gain. Time already overlapped with computation may disappear from the critical path calculation. A physical energy result requires a measured boundary. Neither a board counter nor this sensitivity calculation isolates memory-rail joules.

## What evidence would change the decision?

If grouping lowers measured traffic while preserving task quality and deadlines, test it on independent arrival families before proposing more cache. If group order cannot change, collect reuse-distance distributions, test replacement assumptions and cost additional SRAM. If traffic counters are absent, record that gap before considering any architectural extrapolation.

Read [PagedAttention](https://arxiv.org/abs/2309.06180) for logical-to-physical KV blocks, [FlashAttention](https://arxiv.org/abs/2205.14135) for attention I/O, and the [NVIDIA profiling guide](https://docs.nvidia.com/nsight-compute/ProfilingGuide/index.html) and [AMD profiler SDK](https://rocm.docs.amd.com/projects/rocprofiler-sdk/en/latest/) for collection constraints. Continue with [architecture-aware evaluation](architecture-aware-efficiency.md) and [prefix-cache payback](prefix-caching.md).
