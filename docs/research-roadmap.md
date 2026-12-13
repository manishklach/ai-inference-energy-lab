# Research roadmap

[Product roadmap and evidence gates](product-roadmap.md) · [Public capability map](product-capabilities.md)

**[Start with the executable benchmark](traffic.md)**. Reproduce the CPU fixture first. The next evidence milestone is a reviewed physical run. The articles below provide interpretation and context.

[Methods and CPU walkthrough](research-release.md)

## Priority experiment · independent board power

[BOARD-REF-01 protocol and vendor shortlist](board-power-validation.md) separates internal consistency, physical accuracy and the precision needed to rank policies. The first prerequisite is access to a calibrated slot and auxiliary power measurement setup with synchronized raw export. This is an unfunded research proposal.

## From observation to controlled changes

[Platform responsibilities](platform.md) connect EnergyEval service decisions, Memory Intelligence, Research Intelligence, Digital Twin research and EnergyPilot. The next public milestones are a synthetic evidence graph, a verifier that rejects broken provenance and a grouped forecasting exercise. Require a held-out comparison against fixed policies before considering any optimization. Hardware changes require separate permission.

| Pillar | Question | First reproducible artifact |
|---|---|---|
| Measurement science | What does an instrument resolve? | Clock-aligned window and independent replay |
| Hardware operating points | Where does a supported policy spend time? | Read-only Observatory sample with scope, timestamp, units and status |
| Inference runtime efficiency | What does one scheduling or cache change buy? | Same-workload paired latency and energy distributions |
| Model efficiency | Does a smaller or quantized model still qualify? | Pinned rubric and matched prompt outcomes |
| Agent efficiency | How much work reaches terminal success? | Authorized root trace with tool calls, retries and outcome |
| Decision intelligence | Which decisions have comparative evidence? | Versioned trajectories with constraints, support and separate rewards |

Progress through observation, matched interventions, offline evaluation, simulation, shadow recommendations and human-reviewed changes. The read-only Observatory supplies hardware evidence for these studies. Measured throughput, qualified completion and energy eligibility belong in the same report. Selected private data may be available under separate research or commercial terms.

## From observations to decisions

Record supported readings first. Freeze the task oracle, deadlines and assignment unit before comparing policies. Require repeated independent groups and overlap before estimating counterfactual performance. Test a simulator on unseen traces before using it for shadow recommendations. Any physical intervention requires separate authorization and restoration checks. The [Observatory](../tools/gpu-dvfs-observatory/README.md#offline-coverage) remains read-only.
