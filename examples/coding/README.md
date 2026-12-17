# A repair that needs two attempts

Run from the checkout with Python 3.10+. No service or model needed.

```sh
python tools/audit_coding.py examples/coding/task.json --svg examples/coding/task.svg
python -m unittest discover -s tests -p test_coding.py
```

![Replay of the synthetic task](task.svg)

One hand-authored MIT fixture, one task, two synthetic generations. A filter must include zero. A proposed strict comparison passes positive tests but fails at the boundary. The final grader interprets a tiny allowlist of source expressions against fresh signed inputs, never executing submitted code. Here “signed” means negative and positive integers. This is a pinned teaching case, with no generalization or agent competency claim. The verifier checks the artifact bytes, mandatory causal chain and independent acceptance cases. IDs link generations to edits and test failures to repairs. Times are simulated milliseconds on one clock.

A synthetic GPU-board interval covers each generation. A separate simulated **whole-task** meter spans specification through terminal verification including waiting, both attempts, tools and host work. These domains overlap. Never add them. No physical energy, hidden reasoning or private records are included. No customer data rights follow from this example. Keep both attempts in the same split. The fixture is public, so it cannot serve as a secret holdout.
