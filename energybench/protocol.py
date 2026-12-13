"""A small closed task. One immutable contract per schedule."""

import hashlib
import json
from engine_types import QWEN_CHECKPOINTS

MS = 1_000_000
EOS = (151643, 151645)
OFFSETS = {
    "even": [2000 * i for i in range(9)],
    "bursts": [6000 * (i // 3) for i in range(9)],
    "burst": [0] * 9,
    "back-to-back": [None] * 9,
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def encode(data):
    return (
        json.dumps(data, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n"
    ).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


PROTOCOLS = ("RTX-PUBLIC-01", "RTX-PUBLIC-02")


def freeze(schedule, protocol=PROTOCOLS[0]):
    require(protocol in PROTOCOLS, "unknown protocol")
    if protocol == PROTOCOLS[1]:
        require(schedule in ("back-to-back", "even", "bursts"), "study schedule")
    checkpoint = QWEN_CHECKPOINTS["0.6B"]
    requests = []
    for i, arrival in enumerate(OFFSETS[schedule]):
        a, b = [(2, 3), (4, 4), (1, 6)][i % 3]
        requests.append(
            dict(
                id=i,
                arrival_ms=arrival,
                prompt=f"Add {a} and {b}. Reply with the single decimal digit only.",
                expected=a + b,
            )
        )
        if protocol == PROTOCOLS[1]:
            requests[-1].update(prompt=f"Calculate {a}+{b}.", prefix=f"{a}+{b}=")
    plan = dict(
        schema="traffic/1",
        task="one-digit-sum/1",
        schedule=schedule,
        requests=requests,
        window_ms=18000,
        drain="finish-all",
        ttft_ms=500,
        deadline_ms=1000,
        max_tokens=128,
        capacity=1,
        model=checkpoint.model,
        revision=checkpoint.revision,
    )
    if protocol == PROTOCOLS[1]:
        plan["protocol"] = protocol
    return plan


def validate(plan):
    require(
        plan["schedule"] in OFFSETS
        and encode(plan)
        == encode(freeze(plan["schedule"], plan.get("protocol", PROTOCOLS[0]))),
        "unrecognized or changed workload",
    )


def chat_ids(tokenizer, text, prefix=""):
    ids = list(
        tokenizer.apply_chat_template(
            [dict(role="user", content=text)],
            tokenize=True,
            add_generation_prompt=True,
            enable_thinking=False,
        )
    )
    if prefix:
        ids.extend(tokenizer.encode(prefix, add_special_tokens=False))
    return ids
