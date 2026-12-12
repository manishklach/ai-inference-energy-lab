# Low-Power and Low-Voltage AI Inference: Opportunities and Measurement Challenges

**Research question.** Under what workload conditions can a lower operating point reduce energy to a correct completion? Dynamic switching power can be modeled as activity times effective capacitance times voltage squared times frequency. Execution duration and nonswitching power also enter the energy budget. Near-threshold circuit research examines delay, variability and reliability as supply voltage approaches transistor threshold. Those circuit-level results require characterization before transfer to a packaged accelerator. [Dreslinski et al., Near-Threshold Computing](https://doi.org/10.1109/JPROC.2009.2034764)

## Calculate a crossover before testing hardware

Use synthetic inputs: activity 0.5, capacitance 100 nF, voltage 0.8 V and frequency 1 GHz. The dynamic term is 32 W. An illustrative fixed 12 W contribution gives 44 J for one second. At 0.7 V and 0.75 GHz the model gives 30.375 W total. The same completed work must finish in less than 44/30.375, approximately 1.45 seconds, to save energy. At two seconds it consumes 60.75 J. Holding leakage fixed simplifies this example; a device model would need leakage versus voltage and temperature, regulator losses and activity estimates.

## Separate the observable from the intervention

A clock limit is a request. Firmware chooses instantaneous states under thermal, voltage, power and utilization constraints. Record the requested range, achieved clock distribution, temperature and limiting reasons over the workload window. A memory-bound decode and a compute-heavy prefill can have different duration responses at the same observed core frequency. Allocation size alone cannot determine memory traffic.

When supported, AMD SMI reports rail-specific voltage in millivolts. Record the rail, read status and sample bracket. Missing voltage leaves voltage-frequency sensitivity unidentified. A board wattage reading cannot be algebraically inverted into core voltage without additional assumptions. [AMD SMI voltage metrics](https://rocm.docs.amd.com/projects/amdsmi/en/docs-7.0.1/reference/amdsmi-py-api.html)

**Experiment and limits.** On explicitly approved, exclusive hardware, compare the default policy to one supported cap with fixed prompts, batching, correctness tests and matched starting temperature. Restore the original setting and verify readback. Replicate windows in both orders. No direct voltage write is needed. An open question is whether energy-delay benefits survive mixed prefill and decode on the deployment workload.
