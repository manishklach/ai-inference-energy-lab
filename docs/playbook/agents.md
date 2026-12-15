# 4 · Energy-efficient agentic AI

[Playbook](README.md) / Agent systems · [Evidence and definitions](evidence.md)

**Should a service keep an agent’s KV state while it waits for a tool?** The answer depends on what other work could use those bytes, when the tool returns and what the agent must do next. Design the comparison around one completed user objective.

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
