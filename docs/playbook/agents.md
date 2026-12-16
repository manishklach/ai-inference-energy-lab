# 4 · Energy-efficient agentic AI

[Playbook](README.md) / Agent systems · [Evidence and definitions](evidence.md)

**Should a service keep an agent’s KV state while it waits for a tool?** The answer depends on what other work could use those bytes, when the tool returns and what the agent must do next. Design the comparison around one completed user objective.

## Cache lab

[Install the package](../../README.md#run-the-cpu-benchmark), then run this synthetic sensitivity test. A slot stands for enough capacity to serve one request in parallel. It has no conversion to GPU memory bytes.

~~~sh
python -m energybench.memory --export memory-run --sweep
python -m energybench.memory --slots 4
python -m energybench.memory --deadline 200
python -m energybench.memory --peers 6 --slots 2 --deadline 80 --pause 50
~~~

Open `memory-run/index.html`. The selectors change the view locally. The JSON and two SVG files preserve the initial configuration. Use a new export directory to save a different case.

~~~mermaid
flowchart TD
  A["Parent pauses at time zero"] --> K["Retain one slot until resume completes"]
  A --> E["Release all slots for peers"]
  K --> C["Parent resumes in 40 ms"]
  E --> R["Parent joins queue on return and needs 120 ms"]
  C --> D["Check each task against its own deadline"]
  R --> D
  D --> Q{"Any qualified tasks?"}
  Q -->|Yes| J["Divide gross simulated J by qualified count"]
  Q -->|No| U["Undefined, with all costs preserved"]
~~~

**Reconstruct the default case.** Three peers arrive at zero. They run in arrival order, breaking ties by index, on the earliest available slot for 100 ms each. With retention only two slots initially serve peers. Their completion times are 100, 100 and 200 ms. With rebuild all three finish at 100 ms. The parent returns at 400 ms and finishes at 440 or 520 ms respectively. All answers are assumed correct. Each peer has 150 ms from arrival and the parent has 150 ms from return. Equality passes. This parent budget excludes the tool wait.

The one-second window starts after the original prefill and includes the pause, late work and idle tail. Count 12 W × 1 s once, then add 4 J for parent service and 2 J per peer. Rebuilding costs another 4 J. These invented costs deliberately hold gross energy constant within a policy at fixed peer count.

| Change from default | Retain, simulated J / qualified task | Rebuild, simulated J / qualified task |
|---|---:|---:|
| None | 22 / 3 = 7.33 | 26 / 4 = 6.50 |
| One extra slot | 22 / 4 = 5.50 | 26 / 4 = 6.50 |
| Peer deadline of 200 ms | 22 / 4 = 5.50 | 26 / 4 = 6.50 |

The last command creates a case where the rebuilt parent queues too long and all peers miss. Inspect `requests` in each row. Times are milliseconds from window start, `due` is arrival or return, and `deadline` is a relative budget. Zero qualified tasks gives `null`.

**Sensitivity.** The sweep crosses 1–6 peers, 2–6 slots, peer budgets of 80/100/150/200/300/600 ms and pauses of 50/200/400 ms. Compare unrounded ratios. Retention has lower cost per qualified task in 448 cells, rebuild in 76, with 16 undefined and zero ties. These counts weight every selected cell equally. Changing the grid changes the counts. They cannot estimate deployment probabilities.

**Challenge the assumptions.** A real scheduler may share capacity, overlap copies or slow down under contention. Before recommending a policy, hold prompts, tool results, offer times and qualification fixed. Randomize paired windows, record parent and peer waits separately, and check actual cache residency and reconstruction. Require a valid meter window, observer controls and repeated independent blocks. Leave energy undecided if measurement uncertainty can reverse the ranking.

## Follow the task across calls

A task arrives. The model requests a tool, waits for the result and resumes inference. Validate the outcome before deciding what happens next.

- **Success.** Count one qualified task if all required actions and deadlines hold.
- **Recoverable error.** Retry within the original task budget and revalidate.
- **Terminal failure.** Count one failed task and retain all attempts.

A timeout may end the task immediately. Retain one task ID across attempts and record parent call, policy version, model input length, generated IDs where permitted, tool arguments and result references, timestamps, retry reason and terminal status. Protect sensitive payloads. Record unavailable events explicitly.

At resumption compare expected and actual context length. A tool result can enlarge the prompt enough to change the batch or force eviction. Record new input, reused prefix and recomputed tokens separately. A pause in model output alone cannot prove the GPU was idle or the prefix stayed resident.

## Price the alternatives at the point of resumption

| Policy | Work avoided | Cost or failure to expose |
|---|---|---|
| Retain GPU state | Prefix reconstruction and reload | Reserved pages can block another agent. Track live bytes over the pause, evictions and admission delay. |
| Recompute | Long-lived allocation | Repeat prefill, check context reconstruction and charge late or changed answers. |
| Host offload | GPU residency while waiting | Include both PCIe directions, host buffering, synchronization and first resumed gap. |
| Storage offload | Extended host capacity | Measure serialization, device writes, read queue, restore and failure recovery. Distinguish cached reads from storage IO. |

For a specific pause distribution, compare the extra work at resume against what retention would displace. Byte-seconds measure occupancy. They are not electrical energy. Measure [memory movement](../publications/storage-to-silicon.md) and track board energy across the entire wait. Do not assign every waiting agent the full board idle draw.

### Run a policy comparison

1. Freeze a task set, tool outcomes, pause trace and service contract. First replay identical recorded waits, then validate live variability separately. Label scripted traces as such.
2. Start with one lane to isolate reconstruction. Repeat at fixed multitenant arrivals near capacity. Include long waits, overlapping returns, context growth and tool failures. Randomize policy order by independent block.
3. Record queue delays for peers as well as resumed tasks. Measure total qualified tasks per second, per-tenant tail latency, GPU busy and idle intervals, KV occupancy, directional traffic and gross energy on the same horizon. Unknown counters stay unknown.
4. Compare matched blocks by wait range and pressure. If a retention benefit disappears with competing tenants, restrict the recommendation to the tested load. Reject a policy that starves another class.

## Make the tool necessary

Give the tool information unavailable to the model. A negative control might return a different valid lookup value while keeping the prompt identical. The answer should change accordingly. Also withhold the result and check the prescribed abstention. A benchmark that leaks operands can reward skipping the tool.

Use hard oracles for required actions, arguments, final state and deadlines. Check that a person can solve each task with the allowed information and time. Have independent reviewers blind to policy label difficult examples, preserve disagreement and adjudicate before held-out evaluation. Stratify by difficulty. Keep the retry budget identical. A correct final answer after a forbidden action fails the task. See [agent traces](../publications/agent-trace-benchmarks.md) and [evaluation methodology](../evaluation-methodology.md).

## Keep three accounts

- **Physical.** Divide gross eligible board joules by unique qualified tasks across the shared window. Include failed attempts and waits. Whole-agent energy additionally needs coverage of hosts, tools and remote services. Explain any attribution weights and reconcile them to the shared total.
- **Financial.** For modeled cost, sum GPU-hours times applicable rates plus storage, host and tool charges without billing an included item twice. For actual cost, reconcile provider line items and the allocation interval. Divide by unique qualified tasks. Rates alone cannot establish a bill.
- **Opportunity.** Measure how many peer tasks miss admission or deadlines under retention. Report displaced capacity separately. Do not add hypothetical lost revenue to invoiced cost.

If no task qualifies, both per-qualified-task ratios are undefined. If only electricity evidence is missing, keep the qualified count and any valid financial result.

**Review checklist.** Can you reproduce every terminal state, distinguish retries from new tasks, account for concurrent peers exactly once and separate observed costs from estimates?

**Open question.** How does the retention crossover move when many long-running tools finish together? Test clustered returns against the same marginal pause distribution. The lab does not claim a production crossover.

Next · [Challenge an efficiency claim](measurement.md)
