# When one answer takes several attempts

A synthetic example for teams comparing retry policies. No physical measurements or changes to the [verification contract](SPEC.md).

~~~mermaid
flowchart LR
  R["One request"] --> A["Attempt 1"]
  A --> F["Result saved"]
  F --> L["Acknowledgement lost"]
  L --> B["Attempt 2"]
  B --> V["Check saved result"]
  V --> C["One response reaches the client"]
~~~

A server can finish computation before the client learns the outcome. Link each attempt to the original request and preserve the original clock. Count a qualified answer once, even if two attempts return the same result.

| Synthetic case | Gross window energy | Correct replies within deadline | Joules per qualified answer |
|---|---:|---:|---:|
| Client receives the original reply | 12 J | 1 | 12 |
| Client receives a verified retry | 15 J | 1 | 15 |
| Client receives a correct reply too late | 18 J | 0 | Undefined |
| Pooled under the same policy | 45 J | 2 | 22.5 |

The three example windows are disjoint and use one policy and contract. Dropping the late window would give 13.5 J per qualified answer. Counting each retry as a new success also understates the cost.

For a real comparison, keep the offered workload fixed. Record the client-visible completion, the number of worker computations and the number of committed effects separately. A missing client receipt leaves delivery unverified. A single committed effect does not establish how many computations ran. Compare costs only after reconciling the billable boundary.
