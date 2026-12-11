# Understanding GPU DVFS: Monitoring Frequency, Power, and Performance on NVIDIA and AMD Accelerators

A synthetic inference service finishes a long prefill and begins decoding one token at a time. Its reported graphics clock falls. Did a thermal limit engage, did the workload stop keeping the compute units busy, or did the management library report a value from an earlier sampling period? A clock trace alone cannot distinguish these explanations.

## Follow the feedback loop

Dynamic voltage and frequency scaling adjusts operating points as demand and constraints change. Platform firmware and drivers mediate this process. A requested cap is a constraint, the clock readout is an observation, and token delivery is a service outcome. They can change on different timescales.

```mermaid
flowchart LR
 Workload --> Demand
 Demand --> Governor
 Budget[Power and thermal constraints] --> Governor
 Governor --> OperatingPoint[Device operating point]
 OperatingPoint --> Service[Token delivery]
 OperatingPoint --> Sensors
 Sensors --> Governor
 Sensors --> Driver --> Collector
```

NVML exposes clocks by domain, performance states and reasons that may limit clocks. Supported graphics frequencies can depend on the memory clock. Consult the device-specific semantics of the power query: NVIDIA documents averaging on some architectures. Treat a bitmask as contextual evidence, and retain the original value for future decoding. [NVML device queries](https://docs.nvidia.com/deploy/nvml-api/latest/api/group__nvmlDeviceQueries.html)

AMD SMI exposes graphics and memory clock information, performance levels and socket power fields. Current and average readings have distinct meanings and availability. A host may see capabilities hidden from a guest. Retain the API name, units and scope rather than converting a missing power or clock value to zero. Hardware management settings depend on the part, driver, permission model and deployment. Neither the existence of a read API nor a returned frequency range grants voltage control. [AMD SMI Python API](https://rocm.docs.amd.com/projects/amdsmi/en/latest/reference/amdsmi-py-api.html)

## Match the observation to the question

Imagine three readings of 30 W, 130 W and 30 W at 0, 0.1 and 0.3 seconds. Linear interpolation gives 24 J by trapezoidal integration. That arithmetic assumes those readings represent point estimates on a common clock. A moving average, an unmeasured spike, delayed reporting or missing endpoint coverage can make the estimate inappropriate. Board and socket sensors also omit other parts of a server. Independent physical accuracy needs a reference at the intended boundary.

For a frequency question, distinguish a successful zero from an unsupported call. Even a successfully returned zero leaves physical clock gating unresolved. Check the native status, multiple domains, observed workload, device state and timing. For an energy question, preserve cumulative endpoints where available and test agreement across sufficiently long repeated windows.

## Design a reproducible comparison

```mermaid
flowchart TD
 Pin[Freeze prompts, model and runtime] --> Baseline
 Pin --> Alternative[Authorized supported alternative]
 Baseline --> Parity[Compare tokens and completion]
 Alternative --> Parity
 Parity --> Timing[Compare TTFT, gaps and throughput]
 Timing --> Evidence[Inspect sensor scope, timing and missing samples]
 Evidence --> Pairs[Summarize independent paired blocks]
```

Repeat both orders so a progressively warmer machine does not systematically favor one policy. Verify the effective configuration and restore the original configuration before returning an exclusive device. Preserve failed trials and observer overhead. A lower median wattage can coexist with higher energy per answer if completion takes longer. Establish output qualification and the energy boundary before claiming a benefit. The [Observatory research guide](../gpu-dvfs-observatory.md) provides a read-only protocol and CPU-testable interfaces.
