# The Energy Cost of Moving Intelligence: From NAND Flash to GPU Compute

Three linked experiments for a serving engineer. All numbers are synthetic. The examples explain measurement boundaries and carry no hardware ranking.

## I. Did the checkpoint touch NAND?

A service opens a 6 GB checkpoint and finishes its read loop in 0.75 s. What sustained the apparent 8 GB/s? Start by identifying the filesystem. A remote mount, a memory mapping and a direct device path support different conclusions.

~~~mermaid
flowchart LR
    A[NAND] --> B[NVMe controller]
    B --> C[Host pages]
    D[Filesystem cache hit] --> C
    E[Remote object] --> F[NIC]
    F --> C
    C --> G[Device memory]
    B -. supported direct path .-> G
    G --> H[On-chip caches and compute]
~~~

On a buffered path, the OS can serve reads from host memory. A digest check before timing can populate those pages. A freshly started process is compatible with hot files. [Windows file caching](https://learn.microsoft.com/en-us/windows/win32/fileio/file-caching) explains the system cache.

Record application offsets, lengths, return codes and monotonic brackets. Capture device identity and counter snapshots around the whole loop, with timestamps on both sides of each query. Record the queue depth, buffered mode, backing mount and flush policy. A synchronous write return alone cannot prove persistence. Counter resets, device changes and dropped events invalidate a delta.

Suppose the drive counter advances by 50 MB. Subtracting that from 6 GB does **not** prove 5.95 GB of cache hits. Device totals can include unrelated traffic or readahead and report at coarse intervals. The [NVMe health log](https://learn.microsoft.com/en-us/windows/win32/api/nvme/ns-nvme-nvme_health_info_log) defines data units, temperature and errors. Retain its native scaling. A controller counter, power-state descriptor or temperature cannot provide measured NAND joules.

For a replication compare first access and immediate repeat with the same immutable payload. Report unknown cache state unless an independent residency check succeeds. On isolated systems, balance intervention order where possible and repeat across sessions. Can the apparent gain survive moving digest verification outside the timed session?

## II. What crosses PCIe when a cache moves?

A synthetic dense attention model has 16 layers, four KV heads, head dimension 128, 2,048 cached positions and two bytes per element. A single sequence stores

~~~text
2 × 16 × 4 × 128 × 2048 × 2 = 67,108,864 B = 64 MiB
~~~

The factor two counts keys and values. A full eviction and restoration logically copies 128 MiB. At an illustrative sustained 16 GB/s in both directions the serial payload term is 8.39 ms. Small transfers, synchronization, pinned buffers, overlap and link state change observed time. See [CUDA data transfer guidance](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html) and [Transformers cache strategies](https://huggingface.co/docs/transformers/en/kv_cache).

|Boundary|Observable|Additional evidence needed|
|---|---|---|
|Host DRAM|Copy bytes and elapsed time|Controller counters for physical traffic|
|PCIe or fabric|Tensor size and direction|Link counters or supported profiler for wire bytes|
|HBM or GDDR|Allocation and peak usage|Device memory reads and writes|
|L2 and SRAM|Working-set sensitivity|Architecture-specific events and counter scope|

Freeze the input IDs and sampling policy. Compare resident decoding with a single cache round trip after the first token. Check every emitted ID, terminal reason, first-token latency and maximum gap. Separate memory freed while evicted from peak memory needed to restore. A shorter resident interval may provide no benefit if the allocator retains the reservation. Would overlapping prefetch recover the gap while preserving qualification? [Memory accounting exercise](memory-boundaries.md).

## III. When does unloading save energy?

Compare identical qualified requests across an idle interval t. Use one electrical boundary for both policies. Define extra reload work R in joules relative to the resident route outside the idle interval and idle power reduction D in watts. With stable differences, unloading saves D × t − R joules. If D is positive the crossover is R / D seconds.

Suppose R ranges from 36 to 48 J and D from 3 to 6 W. The crossover lies between 6 and 16 s. At 10 s the sign is uncertain. These bounds are sensitivity scenarios, not a confidence interval. If D includes zero there is no finite guaranteed threshold. An answer delivered after its deadline can still disqualify the policy.

Integrate a synchronized whole-system meter once. Keep board, package, DRAM and SSD channels as separate diagnostic views. Adding them to that total would count overlapping work twice. Separately document any facility multiplier. For a shared serving window report gross joules divided by the number of qualified tasks, including idle and failed work in the numerator. With zero qualified tasks the ratio is undefined.

Before changing a scheduler, replay fixed rules over unseen arrival groups, check quality and tail latency, and publish the abstentions. What happens when the idle interval is unknown at decision time? A rule using future arrivals gives an optimistic upper bound. See [prediction boundaries](prediction-boundaries.md) and the [methods map](../platform.md).
