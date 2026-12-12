# From Real Agent Traces to Reproducible GPU Inference Benchmarks

Can another team reproduce the inference demand of a tool-using task and still tell which parts of the task they actually tested? Consider a synthetic agent that retrieves a document, drafts an answer, checks the units and requests a correction. Removing the checker removes the second inference request. Preserving only prompt lengths loses the text responsible for the correction.

~~~mermaid
flowchart LR
  A[Authorized task] --> B[Retrieval result]
  B --> C[First model call]
  C --> D[Unit checker]
  D --> E[Conditional correction]
  E --> F[Task oracle]
~~~

### Freeze inputs at the model boundary

Give every task, attempt, tool invocation and inference request an identifier. Preserve dependency order, input token IDs, the tokenizer revision, model hash, decoding settings, stopping rule and expected output. Record how the chat template was applied. Retain authorized tool results or their derived model inputs under an explicit retention policy. A hash can check an available input but cannot recover withheld content. Spans help connect operations across processes. [OpenTelemetry trace concepts](https://opentelemetry.io/docs/concepts/signals/traces/)

| Available evidence | Replay question |
|---|---|
| Lengths and arrival times | How does the scheduler behave under this offered load? |
| Frozen inputs, configuration and output oracle | Does inference reproduce these answers? |
| Executable tools, reproducible external state and task grader | Does the complete agent accomplish the task? |

### Grade the timeline

Use a monotonic client clock. Measure TTFT from dispatch to first visible content. Record subsequent arrival gaps and identify coalesced chunks. Aggregate emitted tokens over elapsed time through drain. Preserve retries, cancellations, unfinished attempts and failures. Replay dependent requests only when their prerequisites complete. Record warmup separately and freeze the cache policy. First request and warmed service are different deployment conditions.

In a synthetic replay, two requests emit 12 tokens over three seconds, giving four tokens/s. Suppose the second answer still uses the wrong units. The inference service delivered both outputs, but the qualified task count is zero. Joules per qualified task is undefined. A frozen checker result exercises the inference path; only a live checker invocation tests its current behavior.

### Connect hardware evidence

Bracket the workload with timestamped meter reads, document the sensor scope, and retain the idle and drain intervals included in the numerator. A shared board measures overlapping activity. Attributing its energy to one tool call requires an isolation experiment or a validated allocation method. Agreement between a counter and integrated samples checks consistency; independent calibration requires a reference at a matched electrical boundary. [Measurement verification](verification.md)

A reproduction bundle should let a reviewer reorder two dependent calls, remove an input and corrupt an oracle in separate copies. The verifier should flag each defect before the corresponding claim is accepted. An open question is how frequently a frozen tool response changes the later route compared with re-executing that tool. Measure this with paired live and frozen runs on authorized tasks before extrapolating to production traffic.
