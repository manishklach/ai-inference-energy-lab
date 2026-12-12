# Comparing inference efficiency across accelerator architectures

When can two systems share a joules-per-answer chart? Start by asking whether the numerator measures the same electrical boundary and whether the denominator represents the same service. Matching model names answers neither question.

~~~mermaid
flowchart LR
  W[Freeze offered work] --> Q[Check answer and deadline]
  S[Identify sensor and boundary] --> M[Validate window and units]
  Q --> C[Compare qualified windows]
  M --> C
~~~

### A synthetic eligibility test

System A records 240 J at a module sensor for ten qualified answers. System B records 260 J at the wall for ten qualified answers. The arithmetic gives 24 and 26 J/answer. The difference includes host power and conversion losses on one side. A defensible experiment could meter both systems at the wall under matched load, or publish the two scoped observations separately. Subtracting a guessed host offset introduces a new uncertainty that requires its own validation.

| Check | Evidence to retain |
|---|---|
| Work | Model and tokenizer hashes, precision, arrivals, cache state, termination and exactness criteria |
| System | SKU, physical device, partitions, driver, runtime, offload, colocated work and clocks |
| Meter | Native field, unit, electrical boundary, timestamp bounds, counter resolution and reset behavior |
| Service | All attempts, first content, streaming gaps, completion, correctness and deadlines |

NVIDIA exposes hardware observations through NVML. AMD provides management interfaces through AMD SMI. Support varies by installation and device. Preserve raw values and return status before converting units. A missing energy counter leaves cumulative energy unavailable. Integrated power can be reported as a separately identified estimate when sample timing and coverage support it. [NVIDIA NVML](https://developer.nvidia.com/management-library-nvml) · [AMD SMI](https://rocm.docs.amd.com/projects/amdsmi/en/latest/)

### Build a transferable experiment

Freeze the workload and the software stack on each system. Record backend-specific changes such as a quantized kernel or host offload. Present tuned-stack comparisons as system results. Alternate configurations within each platform across independent workload windows. Test idle, warmup and drain explicitly. Report the distribution of service outcomes before filtering by quality. Include failed work in total energy for the cohort.

For a negative control, remove a sensor endpoint from a copy of the trace. Throughput should remain reproducible while energy eligibility falls. Duplicate a completed request in a second copy; the task count should stay fixed. Finally, inspect whether the reported difference exceeds measurement uncertainty and between-window variation. A useful next question is whether the ranking survives a change from saturated traffic to the same offered load with idle gaps. [Verification protocol](verification.md) · [Choosing an energy denominator](useful-answer.md)
