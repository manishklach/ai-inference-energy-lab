# Measuring a first response across an agent workflow

What would a user experience if an inference replica had just started? A model benchmark often begins after readiness, while an agent can wait through routing, a tool call and several model invocations. Both boundaries matter to a capacity planner. A reproducible experiment records which wait belongs to which boundary.

~~~mermaid
flowchart LR
  A[Task admitted] --> B[Tool result]
  B --> C[Inference request sent]
  C --> D[First visible token]
  D --> E[Terminal response]
  E --> F[Task acceptance check]
~~~

## Draw two clocks on the timeline

Record replica launch, model readiness, dispatch, first visible content and terminal response. Use one monotonic clock for each elapsed interval. A server span can allocate time within the server; subtracting absolute timestamps from two unsynchronized hosts can produce a fictitious queue wait. Distinguish connection establishment, pooled connections and stream parsing. An empty stream event is a valid protocol event but does not give the reader a token.

In a **synthetic example**, a task starts at 0 ms, a tool completes at 80 ms, the model request leaves at 90 ms, and first content arrives at 240 ms. Client time to first token is 150 ms. Task arrival to first visible content is 240 ms. If replica provisioning happened before task admission, its duration belongs in a third, deployment-level metric. Moving warmup behind a readiness barrier moves when the delay is paid. It does not by itself show a reduction in total compute or energy. [Triton model configuration and warmup](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_configuration.html#model-warmup)

## Turn a trace into a controlled workload

Freeze the authorized input bytes or token IDs, tokenizer and model revision, generation settings, termination rule, and response oracle. Preserve causal edges. If a second request depends on a tool result, replaying both requests simultaneously changes the experiment. For privacy-limited traces, lengths and durations can support traffic modeling; they cannot establish output exactness. Preserve the original separately from the derived replay manifest. Request retries need their own attempt identifiers, including failed attempts. [OpenTelemetry traces and spans](https://opentelemetry.io/docs/concepts/signals/traces/)

| Study | Experimental unit | Measurement |
|---|---|---|
| First service response | Independently restarted replica | First qualified request, including failures |
| Steady service | Repeated workload window after fixed warmup | Completed outputs divided by elapsed time including drain |
| Agent outcome | Whole authorized task | Tool success, output oracle and end-to-end deadline |

Suppose a replay emits 600 tokens over 12 seconds with two terminal failures among ten tasks. The throughput is 50 tokens/s if the numerator includes every emitted token. Report eight completions out of ten and separately count how many completed outputs met the task oracle. Even a perfect model replay cannot validate an external tool that was replaced with its recorded result.

## Test a proposed explanation

Alternate which prompt runs first across clean process starts. Keep connection reuse and cache policy fixed. Repeat identical prompts in both positions and include a disjoint prompt of matched length. If latency follows position, a process-state effect deserves investigation. If it follows a particular prompt, inspect tokenization and execution shape. To distinguish isolation by process from driver or filesystem caching, define exactly which state a restart resets. Record the cost of collecting spans in matched instrumented and ordinary windows.

Show each cold observation and the distribution of steady windows separately. A thousand tokens from one process launch still provide one first-request observation. Missing first content, truncated streams and incorrect answers belong in the denominator. An open design question is how often real traffic encounters each state. Weighting cold and steady results for a production forecast requires an independently measured arrival and replica-lifecycle distribution.
