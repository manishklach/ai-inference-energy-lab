# Qualifying a Blackwell-class GPU for reproducible inference

Can another engineer tell where an accelerator benchmark first failed? A useful qualification run produces a chain of observations before it produces a throughput number. This protocol applies to a Blackwell-class target with a CUDA driver and a containerized inference runtime. All examples below are synthetic.

## Declare the unit of comparison

A billing SKU, physical board, visible CUDA device and model replica can have different identities. Freeze which one the study compares. Capture the requested SKU, provider response, UUID, PCI address, driver, visible memory, partition state and compute capability. Record which properties the tenant cannot observe. A new lease can return the same physical device. Count distinct UUIDs when drawing conclusions about independent boards.

```mermaid
flowchart TD
    A[Allocation receipt] --> B[Compare device inventory with protocol]
    B --> C[Create context and stream]
    C --> D[Execute and verify kernel]
    D --> E[Load pinned model and verify GPU placement]
    E --> F[Grade token stream and terminal event]
    F --> G[Evaluate service timing]
```

Each arrow represents an admission decision. Retain the last successful operation and the first native error. A missing identity field can make a placement comparison ineligible even if a service experiment would have accepted either device. Specify acceptable variants before allocation.

## Prove a computation happened

Freeze a four-byte integer, upload 41, copy it between device buffers, run a single-thread increment kernel and copy the result back after synchronizing its stream. Require 42. Capture module loading, allocation and cleanup results alongside the kernel result. The data dependency matters. Returning an unchanged 41 would let a missing launch masquerade as a success. Context acquisition can succeed while the module loader rejects the target code. A runtime can also initialize a device and later place the model on the CPU. Keep a separate placement receipt for the actual inference workload. [CUDA primary contexts](https://docs.nvidia.com/cuda/cuda-driver-api/group__CUDA__PRIMARY__CTX.html) · [CUDA Driver API](https://docs.nvidia.com/cuda/cuda-driver-api/index.html)

## Bind the service result to the run

Record the child platform image digest, runtime arguments, checkpoint and tokenizer hashes, precision, cache state and decoding rule. Start the server on an isolated interface. Preserve startup output, timestamps, GPU layer placement and the first request separately from warm requests. A timing fixture should include every delivered token and exactly one terminal event. If the service falls back to another device, report that routing decision and disqualify the GPU-specific comparison.

| Synthetic outcome | Evidence available | Eligible conclusion |
|---|---|---|
| Enumeration succeeds, stream creation fails | Driver status and call ordering | Device was visible |
| Kernel returns 42, model load fails | Compute oracle and loader error | A small kernel worked |
| Exact tokens arrive after the service deadline | Client trace and frozen oracle | Correct output, latency failure |

## Reproduce and challenge the verdict

Replay the archive on a CPU runner. Recompute the file inventory, check signatures against separately trusted keys and repeat the deterministic grading. Remove the terminal event in a disposable copy. A correct verifier must reject the damaged copy even if its token IDs look plausible. A signature authenticates an assertion by its signer. A representative workload, an independent board sample and a calibrated meter each require additional evidence.

**Open question.** Which failures recur across distinct boards when the model, container and host driver are held fixed? Reserve that question for repeated allocations with observed device identities. A single successful computation is a qualification result. [Independent verification](verification.md)
