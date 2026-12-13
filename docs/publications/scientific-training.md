# Which inference traces belong in a training set?

A team wants to predict first-token delay before routing a request. Suppose it has thousands of token timestamps from one accelerator. Which uncertainty would a new run actually reduce?

## Count decisions and experiments separately

Start with a design grid. Our synthetic example varies prompt context and concurrency. Entries count attempts, including service failures.

| Input tokens | One stream | Four streams |
|---:|---:|---:|
|128|2|1|
|512|1|0|

Three of four design cells have observations. Coverage is 75%. Three of four attempts also qualified. These fractions coincide by construction. Repeating the fastest case a hundred times increases the number of examples and leaves cell coverage unchanged. Observing a failed request in the empty cell improves coverage even if it reduces the qualification rate.

Run the [dependency-free example](../../tools/coverage_example.py) from the checkout root.

~~~sh
python tools/coverage_example.py
~~~

The script identifies the missing 512-token, four-stream cell and rejects duplicated IDs or cross-fold reuse of a board, lease or prompt family. The synthetic holdout has just one task. Its performance cannot establish generalization.

## What would the model know at dispatch?

Keep frozen configuration, realized outcomes and provenance separate. A routing model may know prompt length, requested output limit and the proposed batch policy. Actual output length, final cache hit rate, completion status and future clocks leak outcomes. Make a graph of shared prompts, experiments and physical devices. Assign whole connected components to partitions for a strict cross-device claim. If all examples connect, obtain a genuinely independent collection or narrow the question.

## Follow a request through the hierarchy

| Boundary | Useful observation | Inference to avoid |
|---|---|---|
| Prefill | Bracket a synchronized forward pass and count input tokens | Treating client time to first token as prefill alone |
| Decode | Preserve token timestamps, pauses and final status | Treating each token as an independent experiment |
| KV cache | Compare logical geometry and allocated storage | Equating allocation with external memory traffic |
| Accelerator memory | Collect supported cache and memory events with overhead controls | Estimating SRAM access energy from hit rate alone |
| Host and storage | Separate page cache, file reads, transfers and waiting | Calling a file read a physical flash read |

For a conventional dense cache, logical bytes equal two times layers times KV heads times head width times stored positions times bytes per element. This assumes one sequence with no compression, sharing or padding. Hardware counters and service traces answer different questions. See [memory boundaries](memory-boundaries.md) and [execution assurance](execution-assurance.md).

## Pick the next experiment

An empty cell matters when it changes a decision. Compare concurrency one versus four at 512 input tokens with matched tasks, unchanged runtime and randomized paired blocks. Record startup separately, keep deadline misses and first uses, and report uncertainty across blocks. To isolate prompt length, hold concurrency fixed instead. Rank a new hardware replication above another warm repeat when deployment across machines is the intended claim.

A trace can support failure analysis while remaining unsuitable for supervised prediction. Require rights, source integrity and a reviewed target before fitting. Without a scoped energy reference, leave the physical label empty. Without policy identity, available choices and supported action probabilities, withhold propensity-based policy estimates. See [prediction boundaries](prediction-boundaries.md).

**Open question.** Would another device, a longer context or a different workload family most reduce the error relevant to the next deployment? Freeze that choice before opening the holdout.
