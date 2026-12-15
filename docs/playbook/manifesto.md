# Manifesto · What an efficiency claim owes its reader

A user pays for a task to finish correctly and on time. An engineer chooses where to spend arithmetic, memory, time and electricity to make that happen. We want an efficiency claim that connects those two decisions.

**Name the work.** A model team should explain what the user receives, which answers count and how errors are detected. A new tokenizer should never win simply by producing more tokens.

**Follow the cost.** A runtime team should show what happened to queueing, retries and idle time. Moving a cache to host memory may shift expenditure beyond the board meter. Say which costs moved and which remain unknown.

**Expose the mechanism.** An accelerator team should be able to challenge a bandwidth explanation with measured traffic, or a power-state explanation with synchronized state transitions. A faster kernel earns a service claim only after a service test.

**Make disagreement useful.** Preserve the failed attempt, publish the decision rule before comparison and specify what would overturn the recommendation. If the uncertainty can change the winner, the result should say so.

A good review ends with a bounded statement an independent engineer can challenge. *On this workload and hardware, within this boundary, the candidate met these requirements. The estimated change was this large, with this uncertainty. These cases remain untested.*

[Choose a guide](README.md) · [Inspect the evidence](evidence.md)
