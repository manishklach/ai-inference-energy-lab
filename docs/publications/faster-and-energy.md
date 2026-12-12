# Why Faster Inference Is Not Always More Energy Efficient

**Research question.** How much additional average power can a faster runtime consume before it loses its energy advantage? For two configurations running the same qualified work, the energy ratio equals the ratio of average watts multiplied by the ratio of elapsed times. A 20% shorter window permits up to 25% higher mean watts before break-even.

| Synthetic configuration | Duration | Mean board power | Energy | Energy-delay |
|---|---:|---:|---:|---:|
| Baseline | 10 s | 200 W | 2,000 J | 20,000 J s |
| Candidate | 8 s | 260 W | 2,080 J | 16,640 J s |

The candidate uses 4% more energy and has a smaller energy-delay product. An interactive operator may prefer its latency; a fixed-energy offline job may prefer the baseline. Check p99 inter-token gaps as well as makespan: faster aggregate completion can hide a poor stream for one user.

## Test the trade-off

Fix model revision, sampling, input IDs and exactness requirements. Change one runtime option, such as batch capacity. Measure client arrivals, first and last token, finish reasons and rejected or retried work. Meter from the same opening event through the last completion or failure. Alternate treatment order within independent blocks and preserve slow or interrupted trials. Warm cache and cold cache are separate conditions. Charge any priming work once over the declared reuse horizon.

A sampled peak can change when cadence changes. Average watts obtained by dividing valid integrated energy by elapsed time is a different statistic. For each reading keep the API, scope, read bracket and returned status. NVML documents device-specific query support and power behavior. [NVIDIA management-library queries](https://docs.nvidia.com/deploy/nvml-api/latest/api/group__nvmlDeviceQueries.html)

**Open question.** Does the crossover move with context length? Stratify by input and output length and publish the original workload weights. An optimization that shifts which requests complete can otherwise appear to improve performance merely by dropping long answers.
