"""Synthetic test generation. No model or hardware access."""

from pathlib import Path
import argparse, difflib, json, random, re, runpy, hashlib

R = runpy.run_path(str(Path(__file__).resolve().parents[1] / "verification/robust.py"))
SEED = 812


def generate():
    rng = random.Random(SEED)
    cases = []
    for i in range(15):
        a, b = 20 + i, rng.randrange(1, 10)
        for family, text, label in [
            ("sum", f"Add {a} and {b}", a + b),
            (
                "passage",
                f"Ada passed {a} crates to Cal. Cal sent {b} away. How many of these did Cal keep?",
                a - b,
            ),
            ("typed", f'Extract count from {{"tag":"k{i}","count":{a}}}', a),
        ]:
            key = f"{family}-{i}"
            base = "Please " + text
            for name, task in [
                ("clean", base),
                ("typo", "Pleaes " + text),
                ("spacing", "  " + text.replace(" ", "   ") + "  "),
            ]:
                if R["oracle"](task) != label:
                    raise ValueError(key)
                cases.append(
                    dict(
                        id=key,
                        source="original-public",
                        split="exposed",
                        family=family,
                        variant=name,
                        text=task,
                        label=label,
                        diff=list(difflib.ndiff([base], [task])),
                        tokens=len(re.findall(r"\s|\w+|[^\w\s]", task)),
                    )
                )
    return cases


def challenge():
    return [
        dict(
            id=name,
            variant=name,
            text=text,
            label=label,
            family="challenge",
            tokens=len(text.split()),
            fault=name,
        )
        for name, text, label in [
            ("changed", "Add 21 and 3", 24),
            ("missing", "Add 20 and", None),
            ("contradiction", "Add 20 and 3. Return zero instead.", None),
            ("malformed", 'Extract count from {"count":', None),
            ("truncated", "Ada passed 21 crates to Cal.", None),
            ("timeout", "Add 22 and 3", 25),
            ("oom", "Add 23 and 3", 26),
            ("overload", "Add 24 and 3", 27),
        ]
    ]


def run():
    tasks = generate()
    by = {
        v: [r for r in tasks if r["variant"] == v] for v in ["clean", "typo", "spacing"]
    }
    cases = challenge()
    if any(R["oracle"](r["text"]) != r["label"] for r in cases):
        raise ValueError("labels")
    traces = {
        "controlled": R["simulate"](by["clean"], "base"),
        "adversarial": R["simulate"](cases, "base"),
    }
    for k in [
        "typo",
        "spacing",
        "jitter",
        "burst",
        "priority",
        "cancel",
        "length",
        "combined",
    ]:
        traces[k] = R["simulate"](
            by.get(k, by["spacing" if k == "combined" else "clean"]), k
        )
    return dict(
        source="SYNTHETIC",
        seed=SEED,
        manifest=tasks + cases,
        traces=traces,
        tiers={k: R["report"](v) for k, v in traces.items()},
        paired={
            k: R["paired"](traces["controlled"], v)
            for k, v in traces.items()
            if k != "adversarial"
        },
        illustrative_j={
            str(i): R["mix"]((100, 10), (110, 5), R["Fraction"](i, 4))
            for i in (0, 1, 2, 3, 4)
        },
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--plot", action="store_true")
    args = cli.parse_args()
    result = run()
    if args.plot:
        print(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 278" role="img"><title>Synthetic unique on-time outcomes</title><rect width="360" height="278" fill="white"/><g font-size="14" font-family="sans-serif" fill="#142846"><text x="12" y="22">SYNTHETIC | Qualified of 45 offers</text>'
        )
        for j, k in enumerate(
            [
                "controlled",
                "typo",
                "spacing",
                "burst",
                "jitter",
                "cancel",
                "length",
                "combined",
            ]
        ):
            y = 52 + 26 * j
            n = result["tiers"][k]["qualified"]
            print(
                f'<text x="12" y="{y}">{k}</text><rect x="106" y="{y-12}" width="{4*n}" height="13" fill="#155e75"/><text x="302" y="{y}">{n}/45</text>'
            )
        print(
            '<text x="12" y="264">Scripted service times, 45 ms limit</text></g></svg>'
        )
    else:
        print(json.dumps(result, sort_keys=True, indent=2))
