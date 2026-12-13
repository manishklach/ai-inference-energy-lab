# Where did the GPU time go?

Run `python -I tools/audit_failure.py` from the root. The [three synthetic records](../examples/failure.json) are small enough to inspect. They contain invented costs and observations, no hardware IDs, provider logs or customer data. The [checker](../tools/audit_failure.py) pins the original bytes and independently checks arithmetic. A hash does not authenticate a provider.

A loader stops after 30 seconds. Its retry returns a correct answer too late after 40 seconds. A separate task succeeds. The first two attempts occupy 70 seconds at a nominal $6/hour, about $0.116667 in estimated compute. Only the retry has a usage record ($0.07). Adding that to the estimate would double count. Even though the retry has a simulated 400 J reading, the pair's board energy is unknown. Neither the entire cost nor all 70 seconds can be classified as preventable.

| Stage | Observable symptom | Next check |
|---|---|---|
| Provisioning, hardware | Unexpected visible device | Compare provider identity with runtime enumeration and PCI identity |
| Environment, model acquisition | Missing import or weight file | Pin libraries, smoke imports and verify artifact hashes offline |
| Kernel, memory | Context error, unsupported target or allocation failure | Record native code, target and free memory before workload |
| Network, storage | Missing download or incomplete export | Retain receipt, digest and first failed step |
| Telemetry, thermal admission | Gaps, clock mismatch or unsettled state | [Replay coverage](gpu-dvfs-observatory.md) and retain rejected windows |
| Correctness, service | Wrong token or late completion | [Replay task and deadline independently](traffic.md) |
| Integrity, cleanup and billing | Altered bytes, absent deletion receipt or usage gap | Reject changed evidence. Confirm resource absence separately from invoicing |

Record all applicable symptoms, keep the original error and separate a suspected cause from a reproduced mechanism. Run cheap artifact and environment checks before allocation. Validate false rejections on known good environments. The public fixture tests accounting only. It cannot diagnose a real host, certify a meter, retry a request or terminate infrastructure. For the distinction between missing evidence and negative results see [classification](publications/failure-or-missing-evidence.md).
