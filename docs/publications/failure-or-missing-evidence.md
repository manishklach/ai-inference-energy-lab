# Why Inference Evals Must Distinguish Wrong Answers, Missing Evidence, and Corrupted Evidence

AI Inference Energy Lab · 10 December 2026

Imagine opening a benchmark report that says “one failure.” Would you roll back a model, repair the collector, or restore a damaged file? Each can be the right action. The word *failure* alone provides too little information to choose.

Consider a synthetic task: read a shipping label and return the number of crates. The test author has independently established that the correct count is seven. The service must return the count and finish its reply within the agreed deadline. All cases below are invented illustrations.

| What the reviewer receives | Defensible conclusion | Next investigation |
|---|---|---|
| A verified, complete exchange with a normal finish; the returned count is nine | The service completed the request with an incorrect answer | Check the task reference, then reproduce the model or parsing error |
| A verified prefix of the exchange showing seven; capture ends while the reply is still open | The observed content agrees so far. Completion and final content are unresolved | Check for an independently recorded terminal receipt and for collector loss |
| A file containing seven and a normal finish whose bytes differ from a separately trusted capture digest | These bytes cannot support the decision associated with that digest | Preserve the suspect copy, verify the expected digest and recover a trusted original |

A verified deadline-expired event belongs with observed service outcomes. It shows the user did not receive the required completion in time. A silent recorder that stops before the deadline provides weaker evidence. The operator may elect to hold a rollout in both cases, but the incident records should tell different stories.

## Ask the question of one assertion at a time

```mermaid
flowchart TD
    A[Choose an assertion such as correct count or timely completion] --> B{Required record available?}
    B -->|No| M[Mark the assertion unresolved]
    B -->|Yes| C{Record matches trusted evidence?}
    C -->|No| I[Reject this evidence and investigate integrity]
    C -->|Yes| D{Enough observations to test the assertion?}
    D -->|No| M
    D -->|Yes| E{Service met the declared criterion?}
    E -->|Yes| P[Criterion satisfied for this request]
    E -->|No| F[Document the observed service failure]
```

One request can support different answers to different assertions. A trustworthy client clock may establish when the first bytes arrived even if the final frames were lost. Conversely, the completed text can establish answer correctness while leaving individual token gaps unknown if the client buffered an entire reply. A distributed trace can relate service operations across components, but sampling or absent instrumentation can leave parts of the execution unobserved. [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/)

## Show what is known about the denominator

Suppose 50 requests were scheduled. Of 48 fully verified replies, 46 met the task criterion and two returned a wrong count. The other two exchanges have missing tails. Reporting 46/48 answers the conditional question “how many *verified replies* met the criterion?” Reporting 46/50 gives the known qualified fraction across the scheduled workload. If both unresolved exchanges ultimately qualified, the true fraction would be 48/50. With these records the identified range is **92% to 96%**. This is an arithmetic bound from missing outcomes, not a statistical confidence interval.

A safety-critical deployment can require complete evidence for approval while still reporting the two known service errors. Combining the two wrong answers and two unresolved replies into “four wrong” would overstate the model's error rate. Discarding unresolved replies would risk overstating reliability, particularly if the collector loses events during overload.

Integrity adds another wrinkle. A digest mismatch establishes a difference relative to an expected byte sequence. It cannot identify who changed the file or distinguish a transfer error from a malicious edit. If the expected digest came from the same untrusted download, matching it provides little independent assurance. Establish the provenance of the comparison value and preserve the failed verification before attempting recovery.

## Turn the distinction into an engineering test

Start with a complete synthetic exchange and a reviewed answer key. Make three copies. In the first, have the simulated service actually return the wrong count and capture that response faithfully. In the second, record only the beginning of an otherwise plausible exchange. In the third, alter a retained copy *after* establishing its trusted digest. A useful evaluator directs those cases to service debugging, observation repair and integrity investigation respectively. Changing a byte after capture is a poor test of model correctness because it exercises the evidence path instead of the service.

Repeat the controls when collection software, routing, telemetry or grading rules change. Reviewers should be able to say what observation could resolve an unknown: a terminal client event, a verified original, or a rerun with an explicitly equivalent workload. A rerun is a new observation and should stay distinguishable from recovery of the original record.

The same discipline applies to energy efficiency. If completion is unresolved, joules per useful answer has an uncertain denominator. If the power record fails verification, even a perfectly correct answer cannot recover the energy numerator. Keeping these questions separate makes a release decision easier to defend and a failed experiment easier to learn from. [Three layers of truth](three-layers-of-truth.md) · [Independent verification of energy claims](verification.md)
