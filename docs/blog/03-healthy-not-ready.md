# A Healthy Inference Server Is Not Necessarily Ready

**AI Inference Power & Energy Lab · Technical publication draft**
**Status:** Publication candidate — pending independent review.

## Abstract

Passing a health check does not mean a worker can serve inference under load. Readiness and service quality are distinct properties. This draft explains why a service can respond to a ping while every burst request times out, and why energy accounting must cover scheduled requests whether or not they receive a reply. It reports one observed case summary only, with no generalization.

## 1. Readiness is not service quality

A health endpoint answers whether a process is alive and reachable. It does not answer whether the model is loaded, whether the KV cache is populated, whether a batch slot is available, or whether a reply will arrive before its deadline. A worker can pass a health check and still fail every inference request in a burst.

Energy accounting makes this distinction visible. A service that reports only successful replies understates its energy cost: timed-out and expired requests still consumed power while waiting or executing. The gross window must keep every scheduled request in view, and only correct, on-time answers count as useful work.

## 2. Observed case (summary only)

One H200 serving trial reported every completed reply passing the format check, while some replies contained the wrong answer and other requests timed out or expired in the queue. A separate warm-up attempt stopped before scored inference began. The health check would have passed; the burst did not.

This is a single physical observation, summary only. The underlying trace is private. It supports no comparison, no ranking, and no readiness threshold.

## 3. What to measure instead

Before declaring a worker ready, an operator should observe:

- the first correct response under load, not the health endpoint alone,
- the backlog after later bursts,
- the cost of preparing the worker (startup, weight load, cache fill),
- which requests waited and for how long.

A fast health check with a long first-token time under load is a readiness failure, not a success.

## 4. Visual

![Cold start → ready → serving under load](visuals/infographic-cold-start.svg)

![Cold start versus serving readiness decision](visuals/flowchart-cold-start-readiness.svg)

## 5. What we do not claim

- No readiness SLA or threshold.
- No generalization from one observed case.
- No energy savings from readiness screening.
- No statement about any specific deployment.

## References (public, in this repository)

- [H200 service readiness and recovery](docs/research-progress.md#h200-service-readiness-and-recovery).
- [Public claim ledger — readiness](docs/research-progress.md#public-claim-ledger).
- [Fault tolerance and recovery](docs/vision.md#fault-tolerance-and-recovery).
- [Evaluation principles](docs/evaluation-principles.md).

---

*This draft is a publication candidate and expresses no claim beyond the public evidence cited.*
