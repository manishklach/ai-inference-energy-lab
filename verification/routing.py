"""Synthetic routing and useful-work audit. No model, network or provider dependency."""

import json, math, random, runpy, sys
from pathlib import Path
from collections import Counter, defaultdict, OrderedDict
from fractions import Fraction as F
from statistics import mean

HERE = Path(__file__).resolve().parent


def need(ok):
    if not ok:
        raise ValueError("invalid evidence")


def integer(x):
    return type(x) is int and 0 <= x < 2**63


def ratio(a, b):
    return str(F(a, b)) if a is not None and b else None


def counts(xs):
    need(isinstance(xs, list) and all(integer(x) for x in xs))
    m = sum(xs)
    n = len(xs)
    need(integer(m))
    p = [x / m for x in xs if x]
    h = -math.fsum(x * math.log(x) for x in p)
    return dict(
        total=m,
        counts=xs,
        share=[ratio(x, m) for x in xs],
        top=max(p, default=None),
        load=n * max(p) if p else None,
        coverage=ratio(len(p), n),
        entropy=h / math.log(n) if p and n > 1 else None,
        effective=math.exp(h) if p else None,
    )


def overlap(a, b):
    a, b = set(a), set(b)
    return ratio(len(a & b), len(a | b))


def routes(events, layers, experts, k, expected, seed=19):
    need(
        all(integer(x) and x > 0 for x in (layers, experts, k))
        and k <= experts
        and layers * experts <= 1000000
    )
    bins = Counter()
    seq = defaultdict(list)
    seen = set()
    groups = defaultdict(set)
    for e in events:
        need(
            type(e["mask"]) is bool
            and e["phase"] in ("prefill", "decode")
            and e["status"] in ("requested", "executed", "padding", "warmup")
        )
        if not e["mask"]:
            need(e["status"] in ("padding", "warmup"))
            continue
        key = (e["task"], e["token"], e["layer"])
        need(
            e["status"] in ("requested", "executed")
            and isinstance(key[0], str)
            and key[0]
            and key not in seen
            and integer(key[1])
            and integer(key[2])
            and key[2] < layers
            and integer(e["ns"])
        )
        seen.add(key)
        ids = e["ids"]
        need(
            len(ids) == k
            and all(integer(i) and i < experts for i in ids)
            and len(set(ids)) == k
        )
        for i in ids:
            bins[e["layer"], i] += 1
        seq[e["task"], e["layer"], e["phase"]].append(e)
        groups[e["batch"], e["layer"]].update(ids)
    need(seen == set(expected) and len(seen) == len(expected))
    rng = random.Random(seed)

    def adjacent(items):
        return [F(overlap(a, b)) for a, b in zip(items, items[1:])]

    observed = []
    shuffled = []
    growth = {}
    for key, rows in sorted(seq.items()):
        need(
            all(
                a["token"] + 1 == b["token"] and a["ns"] <= b["ns"]
                for a, b in zip(rows, rows[1:])
            )
        )
        items = [r["ids"] for r in rows]
        work = set()
        sizes = []
        for ids in items:
            work.update(ids)
            sizes.append(len(work))
        growth[str(key)] = sizes
        observed.extend(adjacent(items))
        rng.shuffle(items)
        shuffled.extend(adjacent(items))
    return dict(
        layers=[counts([bins[l, i] for i in range(experts)]) for l in range(layers)],
        pairs=len(observed),
        reuse=str(mean(observed)) if observed else None,
        shuffle=str(mean(shuffled)) if shuffled else None,
        growth=growth,
        diversity={str(g): len(v) for g, v in groups.items()},
        events=len(seen),
        semantics=sorted({e["status"] for e in events if e["mask"]}),
    )


def lru(stream, capacity):
    need(integer(capacity))
    cache = OrderedDict()
    unique = set()
    miss = 0
    for x in stream:
        unique.add(x)
        if x in cache:
            cache.move_to_end(x)
        else:
            miss += 1
            cache[x] = 1
            if len(cache) > capacity:
                cache.popitem(last=False)
    return dict(capacity=capacity, cold=len(unique), misses=miss)


def service(n, q, mj, seconds, micro):
    need(
        all(integer(x) for x in (n, q, mj, seconds, micro))
        and 0 <= q <= n
        and n
        and seconds
        and mj
    )
    return dict(
        n=n,
        q=q,
        mj=mj,
        coverage=ratio(q, n),
        goodput=ratio(q, seconds),
        jqa=ratio(mj, 1000 * q),
        answers_j=ratio(q * 1000, mj),
        answers_usd=ratio(q * 10**6, micro),
        usd_answer=ratio(micro, q * 10**6),
        service="PASS" if q == n else "FAIL",
        undefined=None if q and micro else "zero qualified or zero cost",
    )


def demo():
    # All times scripted in ms relative to a string-valued absolute origin.
    rows = []
    for i in range(9):
        at = i * 100

        def phases(wait, pre, done):
            return [at, at + wait, at + wait + pre, at + done]

        rows.append(
            dict(
                id=f"T{i+1}",
                due=at,
                deadline=at + 500,
                baseline=phases(10, 150, 420),
                candidate=phases(330 if not i else 20, 110, 560 if not i else 280),
                correct=True,
                batch=i // 3,
            )
        )
    events = []
    for i, r in enumerate(rows):
        for layer in range(2):
            for j in range(4):
                events.append(
                    dict(
                        task=r["id"],
                        batch=r["batch"],
                        layer=layer,
                        token=j,
                        ns=(r["due"] + j) * 10**6,
                        phase="prefill" if j < 2 else "decode",
                        ids=[
                            (layer + i + x) % 4
                            for x in [[0, 1], [0, 2], [0, 1], [0, 2]][j]
                        ],
                        status="requested",
                        mask=True,
                    )
                )

    def summarize(key, mj):
        q = sum(r["correct"] and r[key][-1] <= r["deadline"] for r in rows)
        return dict(
            service(9, q, mj, 2, 20000),
            mean_ms=mean(r[key][-1] - r["due"] for r in rows),
        )

    a = summarize("baseline", 90000)
    b = summarize("candidate", 80000)
    return dict(
        schema="routing-demo/1",
        source="SYNTHETIC",
        origin_ns="1000000000000000001",
        cutoff=2000,
        rows=rows,
        events=events,
        baseline=a,
        candidate=b,
        routing=routes(
            events,
            2,
            4,
            2,
            [(r["id"], j, i) for r in rows for j in range(4) for i in range(2)],
        ),
        control="unavailable",
        observer="unmeasured",
        memory_bytes=None,
        verdict="WITHHOLD",
        reason="Service failure and no independent physical pairs",
    )


def deadline_example():
    # Seconds from scheduled arrival, terminal state and answer correctness.
    arms = [
        [
            (1, 5, "eos", True),
            (0.2, 2, "eos", True),
            (0.3, 3, "limit", True),
            (1.1, 5, "eos", True),
        ],
        [
            (1, 5, "eos", True),
            (0.2, 2, "eos", True),
            (0.3, 3, "eos", True),
            (1.1, 5, "eos", True),
        ],
    ]
    q = [
        sum(
            0 <= t <= 1 and t <= end <= 5 and stop == "eos" and ok
            for t, end, stop, ok in rows
        )
        for rows in arms
    ]
    energy = [100, 120]
    per = [F(j, n) if n else None for j, n in zip(energy, q)]
    need(
        q == [2, 3]
        and per == [50, 40]
        and 1 - per[1] / per[0] == F(1, 5)
        and F(energy[1], energy[0]) - 1 == F(1, 5)
    )
    return dict(
        qualified=q,
        joules=energy,
        J_per_Q=list(map(int, per)),
        useful_per_second=[n / 10 for n in q],
        source="synthetic",
    )


def verify():
    deadline_example()
    data = demo()
    a, b = data["baseline"], data["candidate"]
    need(
        a["jqa"] == b["jqa"] == "10"
        and b["service"] == "FAIL"
        and b["mean_ms"] < a["mean_ms"]
    )
    m = counts([4, 2, 2, 0])
    need(
        m["total"] == 8
        and m["top"] == 0.5
        and m["coverage"] == "3/4"
        and m["load"] == 2
        and math.isclose(m["effective"], math.sqrt(8))
        and math.isclose(m["entropy"], 0.75)
    )
    need(overlap([1, 2], [2, 3]) == "1/3")
    need(service(1, 0, 1000, 1, 0)["jqa"] is None)
    need(
        100 * 1 < 70 * 2
        and a["usd_answer"] != b["usd_answer"]
        and F(1000000, 3600000) == F(5, 18)
    )
    need(F(90 + 20, 9 + 1) != F(10 + 20, 2))
    reader = runpy.run_path(str(HERE / "decision.py"))
    bound = dict.fromkeys("bias resolution integration boundary observer".split(), 0)
    for n in (1, 2, 5, 6):
        result = reader["credible_effect"](
            [10] * n, [1], practical=1, bounds=bound, independent=True
        )
        need((result["order"] > 0) == (n >= 6))
    return data


if __name__ == "__main__":
    data = verify()
    if len(sys.argv) == 1:
        print(json.dumps(data, indent=2))
    else:
        out = Path(sys.argv[1])
        page = (HERE / "routing.html").read_text("utf8")
        need(page.count("/*DATA*/") == 1)
        with out.open("x", encoding="utf8") as f:
            f.write(page.replace("/*DATA*/", json.dumps(data).replace("<", r"\u003c")))
        print(out.resolve().as_uri())
