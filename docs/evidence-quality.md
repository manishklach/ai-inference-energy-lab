# When a correct table leads to a wrong explanation

**Research note · Exploratory observation and proposed tests**

A research assistant read a summary of our [CPU cache study](research-roadmap.md#can-a-runtime-setting-change-the-answer). It quoted the latency ranges correctly and assigned them to the wrong settings. We had given it three numeric identifiers for execution strategies without a legend. The experiment also used three numeric microbatch limits. The assistant guessed a correspondence between the two.

After we supplied the definitions in the same conversation, the assistant correctly separated timing from acceptance. It still mislabeled an individual decision. A correct total can hide a wrong explanation of who was affected.

## Two questions for every request

The CPU study used six synthetic documents, three microbatch limits and two passes per limit. That gives 36 observations per strategy, **not 36 independent documents**. The two-second clock included restore and verification where applicable and excluded one-time preparation of the saved state.

| Strategy | Met deadline | Accepted within deadline | On time but unaccepted |
|---|---:|---:|---:|
| Full recomputation | 0/36 | 0/36 | 0 |
| Shared prefix prepared alone | 36/36 | 18/36 | 18 |
| Shared prefix prepared with extra text, then trimmed | 36/36 | 10/36 | 26 |

```mermaid
flowchart TD
    R["108 CPU observations"] --> T{"Within two seconds?"}
    T -->|No| L["36 late"]
    T -->|Yes| V{"Verifier accepted?"}
    V -->|Yes| A["28 accepted on time"]
    V -->|No| U["44 on time but unaccepted"]
```

Timing alone ruled out every full recomputation under this deadline. It cannot explain the 44 unaccepted cached requests. A late result may still be semantically correct. A deferral and an incorrect answer also have different consequences for a user.

When the limit moved from 63 to 64, scores changed on all six joint comparisons and **two winning classes changed**. One went from payroll to review, the other from supplier to review. The assistant described both as supplier cases. Counting changed cache elements, comparing output scores and checking final decisions answer three different questions.

## What went wrong in the audit

We pooled the measurements across limits, omitted a field definition and asked for more detail than the aggregates could support. The follow-up supplied corrections and kept the earlier answer in context. Prompt length, conversation history and response length also changed. This was a debugging exercise. It cannot establish that formatting caused a quality, cost or latency improvement.

The CPU measurements and the assistant's interpretation are separate experiments. Neither establishes energy savings, a hardware fault or a universally safe batch size. The table summarizes internal observations. The raw records are private.

## A proposed evidence format

Keep one observation per request and a separate comparison linking two observations. This example uses invented identifiers and values to illustrate the distinction.

```json
{
  "observations": [
    {"id":"a","case":"example","strategy":"joint_trimmed","cap":63,"elapsed_ms":900,"deadline_ms":2000,"decision":"payroll","accepted":true},
    {"id":"b","case":"example","strategy":"joint_trimmed","cap":64,"elapsed_ms":910,"deadline_ms":2000,"decision":"review","accepted":false}
  ],
  "comparison":{"before":"a","after":"b","changed_class":true,"energy_j":null,"energy_status":"unmeasured"}
}
```

For a real study, retain the source revision, record locator, pass, input identity and clock definition. Derive deadline compliance from unrounded times. Compute transitions from paired records in a declared direction. Keep cache differences separate from score differences, with units and reference states. Return “unknown” when the records cannot support a claim.

## What to test next

| Audience | Proposed test | What to check |
|---|---|---|
| Model training and evaluation | Give the same facts in prose and labeled records. Shuffle identifiers and hold out entire document families. | Can the model preserve transition direction, distinguish deadlines from acceptance and abstain on missing evidence? |
| Inference engine developers | Replay identical inputs while varying one batching or reuse setting at a time. | Which requests lose a correct answer, defer or miss the original deadline? Include preparation and retries in end-to-end timing. |
| Accelerator and chip designers | On instrumented hardware, replay matched workloads across a dispatch boundary. Capture the actual execution path, memory traffic and energy over a defined interval. | Do changes in precision, data movement or execution order coincide with changed decisions? Report joules per accepted answer alongside coverage. |

### How to compare assistants fairly

Freeze the questions and reference answers before testing. Use fresh sessions, matched facts and identical output requirements. Randomize order and repeat each condition. Compare prose with labeled inputs on each model. Score the same outputs before and after deterministic validation. Track retries separately. Include a calculation-only baseline for questions that need no model.

- **Cost per verified answer** = total cost of all attempts, including retries and failures, divided by verified answers. Report as undefined if none qualify.
- **Calls avoided** = baseline calls minus actual calls for the same workload, including retries. A model that abstains after being called still used inference.
- **Coverage** = verified answers divided by all assigned questions. Report incorrect answers and abstentions separately so rejecting everything cannot look like success.

These are proposed evaluations. No training, production rollout or chip comparison was performed as part of this audit.
