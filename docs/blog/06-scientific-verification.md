# Why Scientific Verification Matters in AI Infrastructure

**AI Inference Power & Energy Lab · Technical publication draft**
**Status:** Publication candidate — pending independent review.

## Abstract

An energy claim is only as strong as the check that can reproduce it. This draft describes three questions a claim must answer — is the run valid, how accurate is the meter, and can it resolve the difference between policies — and why independent replay of the same trace, without trusting the service, is the gate. It reports no physical measurement and no verified result.

## 1. Three questions

Before any efficiency comparison is acted on, an operator should be able to answer:

1. **Is the run valid?** Coverage, boundaries, digest integrity; the replay passes the trusted pin.
2. **How accurate is the meter?** Agreement between two signals from the same device does not establish accuracy; shared hardware can create shared error.
3. **Can it resolve the difference between policies?** Matched windows, both run orders, controls that move as little as the proposed improvement.

If any answer is no, the comparison is withheld, not estimated.

## 2. Independent replay

The standalone fixture audit reconstructs arrivals, tokens, deadlines and energy arithmetic without importing the engine. A digest checks integrity against a trusted pin. It cannot calibrate a sensor, but it can reject tampering and reproduce a verdict. A second reviewer should be able to replay the same trace and reach the same conclusion from public files only.

## 3. Meter agreement is not accuracy

Two onboard readings can broadly agree over long windows and still miss a brief spike or misattribute post-reply energy. An independent electrical reference must cover every energized input exactly once on the same interval. Missing a feed makes the board measurement incomplete. Board-power validation remains an unfunded proposal with no claimed calibration result.

## 4. Visual

![Three questions before a claim](../visuals/flowchart-scientific-verification.svg)

![Physical measurement validation](../visuals/flowchart-physical-validation.svg)

## 5. What we do not claim

- No meter accuracy result.
- No verified physical energy figure.
- No independent replication claim (none has been performed publicly).
- No statement that any particular instrument suffices.

## References (public, in this repository)

- [Independent verification](../publications/verification.md).
- [One-window challenge](../../verification/README.md#one-window-challenge).
- [Board-power validation](../board-power-validation.md).
- [Public claim ledger](../research-progress.md#public-claim-ledger).
- [Evidence lifecycle](../scientific-data-platform.md).
- [Three layers of truth](../publications/three-layers-of-truth.md).

---

*This draft is a publication candidate and expresses no claim beyond the public evidence cited.*
