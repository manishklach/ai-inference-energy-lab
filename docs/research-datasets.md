# Research datasets


The lab studies how much useful inference work a system completes at a stated service level and measurement boundary. Its research program spans RTX 3090, H200, MI300X and B300 systems. Collection methods vary by runtime, driver, workload and available sensors.

A request trace can describe arrival, streamed tokens and completion. A deployment trace can describe an attempted launch that failed before admission. A meter trace can describe timestamped board readings. Keep these units separate. For example, a startup failure belongs in the deployment denominator while its first-token latency is undefined.

Reproducibility requires an immutable source, an observation identifier, explicit units and a versioned derivation. Recompute a label from event timing, then compare it to the reported label. A hash detects changes against a trusted reference. Instrument accuracy requires additional evidence.

For applications see [AI labs](datasets-for-ai-labs.md) and [semiconductor research](datasets-for-semiconductor-research.md). Access to underlying evidence is controlled through [research and rights review](dataset-access.md).
