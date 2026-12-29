# Capability map

[Response and full-window replay](../verification/BOARD.md#when-does-stopping-at-the-final-reply-pick-the-wrong-winner) exercises synthetic service qualification and board accounting offline. Physical recovery and automatic control remain unvalidated.

[EnergyEval draft](../verification/README.md) · [Evidence status](research-progress.md#what-can-you-verify) · [v0.5.0 deadline replay](traffic.md#what-did-a-joule-buy)

The standalone synthetic profile checks identity, timing, delivered answers, interval coverage and exact pools. [Bounded exploration and solver checks](../verification/MODEL.md) cover accounting rules. Physical accuracy and general model quality remain outside that scope.

[Architecture](platform-architecture.md) · [Roadmap](product-roadmap.md)

Statuses describe public evidence in this release. **Operational and verified** means the stated fixture was replayed. **Operational with limited validation** identifies working paths with narrower tests than their intended scope. **Experimental prototype** describes an early diagnostic. **Planned** and **Blocked** indicate missing implementation or prerequisite evidence. A methods article documents a question, never hardware validation. Unless stated otherwise, no model, physical device or public dataset has been qualified for that row.

|Capability and intended use|Public status and evidence|Scope, dependency and next gate|
|---|---|---|
|Memory Intelligence · admission trade-offs|Operational and verified · [synthetic cache lab](playbook/agents.md#cache-lab)|Deterministic slots, timing and cost assumptions only. Hardware validation and policy deployment remain open.|
|RTX execution profiling · model and infrastructure teams|[Private research workflow](../README.md#rtx-execution-profiling) · public [synthetic example](../examples/kernel/synthetic.json)|PyTorch provides profiler events. The lab evaluates observer effects and useful work. Physical evidence and collection code are outside the public release.|
|Failure Intelligence · operators|Operational and verified · [synthetic failure accounting](gpu-failure-intelligence.md)|Partial billing and missing energy controls only. Live prevention requires independent validation.|
|Human Feedback & Learning · evaluator owners and scientific reviewers|Planned public workflow · [controls and readiness](autonomous-research.md#learning-readiness)|Development judgments and blinded packet tooling belong to the research program. No public panel dataset or hardware dependency. Require independent adjudication and held-out validation.|
|EnergyEval · operators checking useful work|Operational with limited validation · [task oracle](../energybench/verify.py)|Synthetic CPU digit tasks, Qwen path requires compatible GPU. Broaden tasks and compare against blinded labels.|
|GPU Observatory · engineers inspecting sensors|Operational with limited validation · [read-only adapters](gpu-dvfs-observatory.md)|NVIDIA and AMD adapter controls. Verify native status and measurement overhead per driver.|
|Scientific Execution Assurance · operators retaining failures|Experimental prototype · [failure audit](publications/deployment-failure-boundaries.md)|Traffic traces preserve failed requests. Provider receipts and runtime authentication require additional integration.|
|Evidence Graph · investigators tracing claims|Planned · [lifecycle](scientific-data-platform.md)|Manifest links exist in the CPU fixture. Add typed event relationships and orphan tests.|
|Research Findings Registry · scientists tracking scope|Planned · [data model](scientific-data-platform.md)|Requires stable protocol IDs and review history before promotion.|
|Scientific Data Platform · labs assessing reuse|Experimental prototype · [traffic bundle](../examples/traffic)|Synthetic CPU data only for this example. Require rights checks and grouped evaluation before reuse.|
|Memory Intelligence · serving engineers sizing KV|Experimental prototype · [engine](../qwen_compact.py)|Qwen GPU code. Validate resident bytes and transfers separately with counters.|
|Kernel Intelligence · profiler users|Operational and verified · [synthetic replay](kernel.md)|CPU interval union only. Require loss and correlation checks for real GPU capture.|
|Storage-to-Silicon Intelligence · infrastructure operators|Planned · [research questions](research-roadmap.md)|Need physical NVMe, host and link observations with aligned clocks.|
|Digital Twin · capacity planners|Blocked · [prediction gates](product-roadmap.md)|No transferable public prediction model. Require independent host holdouts and abstention tests.|
|EnergyPilot · operators testing policies|Planned · [shadow path](platform-architecture.md)|Require matched controls and intervention approval. No deployment agent.|
|Research Intelligence · scientists selecting tests|Experimental prototype · [diagnosis](autonomous-research.md)|CPU fixture generates follow-up questions. Persistent coordinator outside public distribution.|
|Agent Evaluation · application teams|Experimental prototype · [synthetic agent diagnostics](../verification/README.md#agent-diagnostics) · [public methods](research-progress.md#agent-tasks)|Scripted replies, team outcomes and recording failures. Real agent evaluation needs [authorized tool and outcome traces](publications/agent-trace-benchmarks.md).|
|Customer Research Reports · release owners|Experimental prototype · [JSON diagnosis](../energybench/diagnose.py)|Synthetic report. Validate interpretation with a customer-owned workload.|
|Public Benchmark · researchers comparing schedules|Operational and verified · [CPU instructions](traffic.md)|Virtual traffic and synthetic energy. Hardware comparisons await controlled replication.|
|Independent Verification · auditors recomputing metrics|Operational and verified · [standalone auditor](../tools/audit_traffic.py)|CPU fixture arithmetic. Require trusted pin and independent meter before stronger claims.|
