"""Measure one local burst using prompts supplied on stdin."""
import argparse
import json
import math
import statistics
import sys
import time

from engine_types import QWEN_CHECKPOINTS, Request


def measure(engine, requests, meter=None, *, capture_outputs=False):
    outputs = {request.req_id: [] for request in requests} if capture_outputs else None
    first = {}
    last = {}
    gaps = []
    completed = tokens = 0
    energy_start = meter.begin() if meter else None
    start_ns = time.monotonic_ns()
    start = time.perf_counter()
    for request in requests:
        engine.add_request(request)
    while engine.has_unfinished():
        events = engine.step()
        now = time.perf_counter()
        for event in events:
            key = event.req_id
            if outputs is not None:
                outputs[key].append([event.token_id, bool(event.finished)])
            if event.token_id not in engine.eos:
                first.setdefault(key, now - start)
                if key in last:
                    gaps.append(1000 * (now - last[key]))
                last[key] = now
                tokens += 1
            completed += int(event.finished)
    elapsed = time.perf_counter() - start
    end_ns = time.monotonic_ns()
    energy = meter.finish(energy_start) if meter else None
    if completed != len(requests):
        raise RuntimeError("Incomplete burst")
    result = dict(completed=completed, emitted_tokens=tokens, seconds=elapsed,
                  tokens_per_second=tokens / elapsed, answers_with_tokens=len(first),
                  median_ttft_ms=1000 * statistics.median(first.values()) if first else None,
                  p99_gap_ms=sorted(gaps)[math.ceil(.99 * len(gaps))-1] if gaps else None)
    if energy:
        result.update(board_observation=energy,board_joules=energy["joules"], average_board_watts=energy["average_watts"],
                      board_joules_per_answer=energy["joules"] / completed)
    if outputs is not None:
        result.update(outputs=outputs, start_ns=start_ns, end_ns=end_ns)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-size", choices=QWEN_CHECKPOINTS, default="0.6B")
    parser.add_argument("--max-tokens", type=int, default=64)
    parser.add_argument("--capacity", type=int, default=4)
    parser.add_argument("--board-energy", action="store_true")
    parser.add_argument("--capture-outputs", action="store_true",
                        help="Include per-request tokens, completion flags and host monotonic bounds")
    parser.add_argument("--device", type=int, default=0, help="CUDA visible ordinal")
    parser.add_argument("--prefix-length", type=int, default=0, help="Opt in to fixed-length KV prefix reuse")
    parser.add_argument("--prefix-capacity", type=int, default=4)
    args = parser.parse_args()
    if min(args.device,args.prefix_length)<0 or args.prefix_capacity<1:
        parser.error("invalid device or cache parameters")
    prompts = [line.strip() for line in sys.stdin if line.strip()]
    if not prompts or min(args.max_tokens, args.capacity) < 1:
        parser.error("Supply at least one prompt and positive token and capacity limits")
    import torch
    torch.cuda.set_device(args.device)
    from transformers import AutoTokenizer
    from qwen_compact import CompactQwen
    checkpoint = QWEN_CHECKPOINTS[args.model_size]
    tokenizer = AutoTokenizer.from_pretrained(checkpoint.model, revision=checkpoint.revision)
    requests = []
    for index, prompt in enumerate(prompts):
        ids = tokenizer.apply_chat_template([dict(role="user", content=prompt)], tokenize=True,
                                            add_generation_prompt=True, enable_thinking=False)
        requests.append(Request(index, list(ids), args.max_tokens))
    longest = max(len(r.prompt_ids) for r in requests)
    engine = CompactQwen(capacity=min(args.capacity, len(requests)), context=longest+args.max_tokens,
                         prefill_budget=longest, fused=True, model_size=args.model_size)
    if args.prefix_length:
        from prefix_cache import PrefixCache
        engine.prefix_cache=PrefixCache(args.prefix_length,args.prefix_capacity)
    from contextlib import nullcontext
    if args.board_energy:
        from board_energy import BoardEnergy
        from energybench.cli import cuda_uuid
        context=BoardEnergy(uuid=cuda_uuid(torch,args.device))
    else:
        context=nullcontext()
    with context as meter:
        result = measure(engine, requests, meter, capture_outputs=args.capture_outputs)
    if engine.prefix_cache is not None:
        result["prefix_cache"]=engine.prefix_cache.stats()
    if args.capture_outputs:
        import hashlib
        from pathlib import Path
        boot_path = Path("/proc/sys/kernel/random/boot_id")
        result["boot_id"] = boot_path.read_text().strip() if boot_path.is_file() else None
        inputs = json.dumps([r.prompt_ids for r in requests]).encode()
        result.update(checkpoint_revision=checkpoint.revision, input_sha256=hashlib.sha256(inputs).hexdigest(),
                      capacity=args.capacity, max_tokens=args.max_tokens)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
