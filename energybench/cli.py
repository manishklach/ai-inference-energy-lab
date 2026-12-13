"""Freeze or execute a public workload. Each execution gets a fresh directory."""

import argparse
import json
import sys
from pathlib import Path
from contextlib import nullcontext
from .protocol import (
    chat_ids,
    PROTOCOLS,
    OFFSETS,
    freeze,
    encode,
    sha,
    validate,
    require,
    EOS,
)
from .traffic import Clock, Virtual, Fixture, SyntheticMeter, run
from .verify import evaluate


def cuda_uuid(torch, index):
    raw = str(torch.cuda.get_device_properties(index).uuid)
    require(not raw.startswith("MIG-"), "partition unsupported")
    import uuid

    return "GPU-" + str(uuid.UUID(raw.removeprefix("GPU-")))


def qwen(plan, index):
    import torch
    import transformers
    from qwen_compact import CompactQwen
    from engine_types import Request

    torch.cuda.set_device(index)
    tok = transformers.AutoTokenizer.from_pretrained(
        plan["model"], revision=plan["revision"]
    )
    for digit in range(10):
        require(
            tok.encode(str(digit), add_special_tokens=False) == [15 + digit],
            "digit mapping",
        )

    inputs = [chat_ids(tok, t["prompt"], t.get("prefix", "")) for t in plan["requests"]]
    warm = chat_ids(tok, "Hello")
    longest = max(map(len, inputs + [warm]))
    worker = CompactQwen(
        capacity=1,
        context=longest + plan["max_tokens"],
        prefill_budget=longest,
        fused=True,
    )
    require(set(worker.eos) == set(EOS), "EOS mismatch")
    worker.inputs = inputs
    worker.runtime = dict(
        kind="qwen",
        model=plan["model"],
        revision=plan["revision"],
        uuid=cuda_uuid(torch, index),
        device=index,
        name=torch.cuda.get_device_name(index),
        torch=str(torch.__version__),
        transformers=transformers.__version__,
    )
    worker.add_request(Request(99, warm, 8))
    while worker.has_unfinished():
        worker.step()
    torch.cuda.synchronize()
    import time

    time.sleep(2)
    return worker


def execute(plan, folder, backend, device=0, *, guard=False):
    validate(plan)
    if guard:
        require(
            backend == "qwen-metered" and plan.get("protocol") == "RTX-PUBLIC-02",
            "guard requires metered 02",
        )
    folder.mkdir()
    files = {}

    def put(key, value):
        raw = encode(value)
        with (folder / (key + ".json")).open("xb") as f:
            f.write(raw)
        files[key] = sha(raw)

    put("plan", plan)
    try:
        if backend == "fixture":
            clock = Virtual()
            worker = Fixture(clock, plan)
            context = nullcontext(SyntheticMeter(clock))
        else:
            from board_energy import BoardEnergy

            clock = Clock()
            worker = qwen(plan, device)
            context = nullcontext()
            if backend == "qwen-metered":
                try:
                    context = BoardEnergy(uuid=worker.runtime["uuid"])
                except (OSError, RuntimeError, AttributeError) as exc:
                    worker.runtime["meter_init_error"] = str(exc)
        with context as meter:
            trace = run(plan, worker, clock, meter)
            if guard:
                from .guard import capture

                extra = capture(meter, trace)
            put("trace", trace)
            if guard:
                with (folder / "guard.json").open("xb") as f:
                    f.write(encode(extra))
        result = evaluate(plan, trace)
        put("report", result)
    except Exception as exc:
        put(
            "failure",
            dict(
                error=type(exc).__name__,
                offered=len(plan["requests"]),
                unscored=[r["id"] for r in plan["requests"]],
                stage="startup_or_capture",
            ),
        )
        raise
    put("manifest", dict(files))
    return files["manifest"], result


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    f = sub.add_parser("freeze")
    f.add_argument("schedule", choices=OFFSETS)
    f.add_argument("path", type=Path)
    f.add_argument("--protocol", choices=PROTOCOLS, default=PROTOCOLS[0])
    r = sub.add_parser("run")
    r.add_argument("path", type=Path)
    r.add_argument("folder", type=Path)
    r.add_argument(
        "--backend", choices=["fixture", "qwen", "qwen-metered"], default="fixture"
    )
    r.add_argument("--device", type=int, default=0)
    r.add_argument("--guard", action="store_true")
    a = p.parse_args()
    if a.command == "freeze":
        raw = encode(freeze(a.schedule, a.protocol))
        with a.path.open("xb") as file:
            file.write(raw)
        print(sha(raw))
    else:
        require(a.device >= 0, "device")
        raw = a.path.read_bytes()
        plan = json.loads(raw)
        require(encode(plan) == raw, "changed plan encoding")
        pin, result = execute(plan, a.folder, a.backend, a.device, guard=a.guard)
        print(pin)
        if result["counts"]["failed"]:
            sys.exit(2)


if __name__ == "__main__":
    main()
