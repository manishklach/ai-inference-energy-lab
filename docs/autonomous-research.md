# Bounded research

Research Intelligence selects a question. EnergyPilot proposes a policy. Neither authorizes spend or deployment. The public example performs a single read-only diagnostic. The persistent research workflow is a separate experimental design.

```mermaid
flowchart TD
  O[Objectives] --> R[Review evidence] --> G[Coverage gaps]
  G --> H[Falsifiable hypotheses] --> S[Rank experiments]
  S --> A{Within signed or recorded scope}
  A -->|No| U[Request human decision]
  U -->|Explicit grant| A
  A -->|Yes| X[Bounded execution] --> V[Independent checks]
  V --> F[Finding or unresolved outcome] --> C[Update coverage]
  C --> B{Budget and eligible work remain}
  B -->|Yes| R
  B -->|No| Z[Stop]
```

### Reproduce a diagnostic

From the candidate repository root with Python 3.10+:

```sh
python -m energybench.diagnose examples/traffic --pin f64f0549d052f1355d1f03ddafc7af7a60beaccb9fbb4af9def6ba695c6ecd83
```

The [fixture](../examples/traffic) produces three qualified requests, five correct but late, and one both incorrect and late. Subtracting late and incorrect independently would count one miss twice. The displayed 60 J per qualified task is simulated. Use the [independent audit](traffic.md) before trusting a bundle. A digest must come from a trusted channel.

The next question is whether queue delay accounts for the five late-only outcomes. Freeze arrivals, model, oracle, inputs and deadlines. Compare two concurrency policies in balanced blocks. Report queue and service times separately. If queue time stays fixed while service time grows, the queue-only explanation fails. A changed output or missing trace invalidates a simple speed comparison.

### Authority and learning

0 recommends. 1 permits scoped local replay. 2 adds reviewed development in isolated branches. 3 needs a separate equipment and spending grant. 4 needs controlled intervention and restoration approval. 5 would allow production changes and remains unavailable. An interrupted action with unknown completion is quarantined.

Rank information value, importance, customer relevance, independent coverage, replication, measurement feasibility, cost and risk on disclosed ordinal scales. Bayesian selection needs calibrated uncertainty on held-out groups. Bandits need logged context, supported actions and reliable outcomes. Sequential RL additionally needs transitions, constraints, validated rewards, off-policy support and safety review. An updated queue alone demonstrates none of those properties.

## Learning readiness

Human review has three different jobs.

|Use|What to preserve|What it can change|
|---|---|---|
|Evaluator calibration|Task contract, blinded cases, independent votes, disagreement, adjudication tied to original votes, evaluator revision and held-out error bounds|Which graders may evaluate a specified population. Unresolved cases stay uncertain.|
|Scientific review|Hypothesis, experiment and evidence pins, reviewer role, interpretation, dissent and measurement limits|Scope and wording of a finding. Approval cannot repair a failed meter or missing control.|
|Learning feedback|Preference, context, candidate alternatives, reason and permission to reuse|Priority for further study. A preference for a faster answer establishes neither correctness nor joules.|

For example, an expert may prefer a shorter answer. A contract might still reject it for missing a required field. Even if it passes, a missing meter bracket rules out an energy reward. Preserve all three decisions.

**Promotion path.** Bind the reference set and versioned evaluator to an independently reviewed population. Recompute its confusion counts and uncertainty. Check a disjoint task against the approved grader and service deadline. Link qualified outcomes to a separately verified reward definition and its measured components. Only then inspect the trajectory, action support, reuse rights and independent evaluation. Abstain on any unsupported transition. A replayable digest detects changes relative to a trusted pin. It cannot establish reviewer independence.

|Prerequisite|Research status and missing evidence|
|---|---|
|Observable state and defined actions|Partial. Recorded context and fixed choices support replay. Hidden scheduler decisions stay unknown.|
|Rewards|Blocked for general learning. Task scores and service flags exist. Require validated reward provenance and separately eligible energy for energy objectives.|
|Transitions|Partial. A sequence of research receipts does not establish environment transitions or terminal outcomes for a serving policy.|
|Behavior policy and probabilities|Partial. Some fixed rules have identities. Missing propensities and absent alternative actions preclude unsupported off-policy estimates.|
|Independent evaluation|Limited. Independent arithmetic replay is possible. Require human calibration and held-out policy validation across independent groups.|
|Constraints|Local replay is bounded. A production safety envelope, rollback exercise and intervention authority remain prerequisites.|
|Training data|Insufficient evidence of rights, sample size, diversity and support for sequential learning.|

Human-in-the-loop review decides cases. Feedback-driven learning would use approved judgments to fit and evaluate a model. An autonomous agent can follow fixed rules without changing weights. Active learning selects informative labels. Bayesian design uses a validated uncertainty model to select experiments. A contextual bandit learns immediate action value. Reinforcement learning addresses consequences across transitions. Neither registry updates nor deterministic selection demonstrate training. No learned policy update or production deployment is claimed here.
