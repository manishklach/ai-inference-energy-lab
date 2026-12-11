# From GPU Power Telemetry to Qualified-Task Energy Evaluation

**Research question.** What evidence connects a meter sample to a useful completed task? Three joins are needed: device identity to sensor domain, sensor time to execution time, and request outcome to task qualification. Each join can fail independently.

    device identity + sensor scope → time-bracketed observations
    observations + shared window → integrated energy and uncertainty
    requests + frozen oracle → qualified terminal tasks
    window energy / qualified tasks → domain-specific average

For sampled power, integrate consecutive readings using their actual time difference. Endpoint interpolation requires samples spanning both endpoints. Retain missing windows, resets and long gaps. For a cumulative counter use the endpoint difference only after validating units, continuity and visibility of updates. Counter/power agreement on one management stack provides a consistency test. Physical accuracy requires a synchronized reference with documented uncertainty on the same electrical boundary. [NVIDIA query reference](https://docs.nvidia.com/deploy/nvml-api/latest/api/group__nvmlDeviceQueries.html)

## A shared window with failures

Suppose 12 simultaneous requests share a 360 J board window and nine meet the task and latency requirements. The window costs 40 board J per qualified task. Assigning all 360 J to each request would count the window twelve times. Per-request estimates need an allocation model whose parts sum to the original energy. A tool-using agent can consume CPU, network and external service resources outside the board boundary. A board-only measurement supports a board contribution over the observed interval.

For a reproducible report record the meter and clock domain, pre/post coverage, token IDs, oracle version, root completion and all retries. Repeat whole windows; report the distribution of paired differences and the cost of unresolved labels. The independent verifier should reproduce the arithmetic and reject a changed trace. A signed incorrect unit conversion still needs a negative test.

**Open question.** Can short phase intervals be distinguished from sensor delay? Repeat identical operations in longer windows, alternate matched controls, bracket the ends with recovery samples and report sensitivity to endpoint placement before attributing energy to individual tokens.
