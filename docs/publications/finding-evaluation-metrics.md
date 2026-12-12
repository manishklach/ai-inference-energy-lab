# Finding the Right AI Evaluation Metrics Through Real Execution Traces

Suppose an agent reserves a seat, times out, retries and receives a confirmation. The example is synthetic. A task-completion metric records success. An operator may still need to know whether the system made two reservations. Answering that question requires evidence from the booking service.

## Record what a second reviewer could find

An open-coded observation might read “Two submissions share an operation ID. Only the second has a recorded acknowledgment.” Retain references to both events and the capture version. A lost response is a hypothesis. Two distinct bookings would require two committed reservation records. A missing acknowledgment alone establishes neither explanation.

Reviewers can record multiple observations for the same execution. Later they can group them, write inclusion and exclusion criteria and recode earlier traces. Keep both assignments so a reviewer can reconstruct the previous report. A shared codebook also makes disagreements about wording visible. [Qualitative analysis and codebook development](https://www.cdc.gov/pcd/issues/2022/22_0134.htm)

## Define a question with an observable answer

An evaluator for repeated submissions can compare operation identifiers. An evaluator for duplicate effects needs records of committed state. Give each a separate name, unit and insufficient-evidence outcome. The same distinction matters in infrastructure diagnostics: successful device discovery answers one question, while successful runtime initialization requires evidence from a later operation. Parent and child spans help reconstruct these boundaries when the runtime emits them. [OpenTelemetry trace concepts](https://opentelemetry.io/docs/concepts/signals/traces/)

## Evaluate the evaluator

Freeze the question before asking a human to label positives, negatives, threshold boundaries and incomplete captures. Preserve the source reference and reviewer rationale. For subjective judgments, obtain independent annotations before adjudication. Keep retries and alternate views of a single incident together when splitting cases.

If a synthetic test yields three true positives, one false negative and two true negatives, sensitivity is 3/4 and specificity is 2/2. Report those denominators. Record abstentions on answerable cases and correct abstentions on incomplete cases separately. A perfect score on two examples has little precision. [Classification metric definitions](https://scikit-learn.org/stable/modules/model_evaluation.html)

## Test a release decision prospectively

Version the codebook, evaluator, evidence references and approved labels together. Replay a previous version when a category splits. Evaluate the revised rule on independent deployments, including healthy cases observed through the same collection path. Estimate the effects of missed incidents, false alerts and abstentions before assigning a release gate. An accurate detector of repeated submissions can justify further investigation even when duplicate bookings remain unresolved.
