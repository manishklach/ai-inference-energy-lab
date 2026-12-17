"""Measure a local burst or scheduled arrivals using prompts supplied on stdin."""

import argparse
import json
import math
import statistics
import sys
from energybench.traffic import Clock, MS, offsets_ms
from energybench.verify import screen_window

from engine_types import QWEN_CHECKPOINTS, Request


def measure(
    engine,
    requests,
    meter=None,
    *,
    capture_outputs=False,
    scheduled=False,
    window_ms=None,
    clock=None,
    oracle=None,
    ttft_ms=None,
    deadline_ms=None,
    device_uuid=None,
    report_errors=False,
):
    """Clock offsets in seconds. Oracle receives a request and immutable raw token IDs."""
    clock = clock or Clock()
    tasks = list(requests)
    if not tasks or len({r.req_id for r in tasks}) != len(tasks):
        raise ValueError("nonempty workload with unique IDs required")
    for r in tasks:
        if type(r.req_id) is not int or r.req_id < 0:
            raise ValueError("invalid request ID")
        t = r.arrival_time
        if type(t) not in (int, float) or not 0 <= t <= 2**32:
            raise ValueError("invalid arrival offset")
    if scheduled:
        tasks.sort(key=lambda r: r.arrival_time)
    limits = (ttft_ms, deadline_ms)
    if any(x is not None for x in (*limits, oracle)):
        if not callable(oracle) or not all(type(x) is int and x > 0 for x in limits):
            raise ValueError("provide oracle and both positive service limits")
    if window_ms is not None and (type(window_ms) is not int or window_ms <= 0):
        raise ValueError("invalid window")
    offsets = {
        r.req_id: math.ceil(r.arrival_time * 1e9) if scheduled else 0 for r in tasks
    }
    if window_ms and max(offsets.values()) >= window_ms * MS:
        raise ValueError("arrival outside window")
    budgets = {r.req_id: r.max_tokens for r in tasks}
    rows = {
        r.req_id: dict(
            id=r.req_id,
            admission_ns=None,
            execution_start_ns=None,
            enqueue_ns=None,
            terminal_ns=None,
            reason=None,
            status="pending",
            token_ns=[],
            gaps_ns=[],
            lateness_ns=None,
            queue_ns=None,
            first_ns=None,
            completion_ns=None,
            tokens=[],
        )
        for r in tasks
    }
    last = {}
    gaps = []
    tokens = 0
    index = 0
    horizon = None
    error = None
    meter_error = None

    def now_ns():
        nonlocal previous
        value = clock.now()
        if type(value) is not int or value < previous:
            raise ValueError("invalid monotonic clock")
        previous = value
        return value

    previous = 0
    energy_start = meter.begin() if meter is not None else None
    try:
        start_ns = now_ns()
        for key, row in rows.items():
            row["due_ns"] = start_ns + offsets[key]
        horizon = start_ns + window_ms * MS if window_ms else None
        while True:
            while index < len(tasks):
                r = tasks[index]
                due = start_ns + offsets[r.req_id]
                now = now_ns()
                if now < due:
                    break
                rows[r.req_id]["status"] = "submitting"
                engine.add_request(r)
                rows[r.req_id].update(
                    status="admitted",
                    admission_ns=now_ns(),
                    enqueue_ns=now,
                    lateness_ns=now - due,
                )
                index += 1
            if not engine.has_unfinished():
                if index == len(tasks):
                    break
                clock.until(due)
                continue
            events = list(engine.step())
            now = now_ns()
            if not events:
                raise RuntimeError("step returned no events")
            for event in events:
                key = event.req_id
                row = rows[key]
                if row["enqueue_ns"] is None or row["completion_ns"] is not None:
                    raise RuntimeError("unexpected event")
                if len(row["tokens"]) >= budgets[key]:
                    raise RuntimeError("token budget exceeded")
                row["token_ns"].append(now)
                row["tokens"].append([event.token_id, bool(event.finished)])
                if event.token_id not in engine.eos:
                    if key in last:
                        row["gaps_ns"].append(now - last[key])
                        gaps.append((now - last[key]) / MS)
                    else:
                        row["first_ns"] = now
                    last[key] = now
                    tokens += 1
                if event.finished:
                    row.update(
                        completion_ns=now,
                        terminal_ns=now,
                        status="complete",
                        reason=(
                            "eos"
                            if event.token_id in engine.eos
                            else (
                                "limit"
                                if len(row["tokens"]) == budgets[key]
                                else "engine_terminal"
                            )
                        ),
                    )
        if any(r["completion_ns"] is None for r in rows.values()):
            raise RuntimeError("Incomplete burst")
    except Exception as exc:
        if (
            not report_errors
            or isinstance(exc, ValueError)
            and str(exc) == "invalid monotonic clock"
        ):
            raise
        error = type(exc).__name__
        for row in rows.values():
            if row["completion_ns"] is not None:
                continue
            status = {"pending": "cancelled", "submitting": "rejected"}.get(
                row["status"], "timeout" if isinstance(exc, TimeoutError) else "failed"
            )
            row.update(reason=error, status=status, terminal_ns=now_ns())
    finally:
        try:
            drained = now_ns()
            if report_errors or sys.exc_info()[0] is None:
                if horizon is not None:
                    clock.until(horizon)
            end_ns = now_ns()
        finally:
            try:
                energy = meter.finish(energy_start) if meter is not None else None
            except Exception as exc:
                if not report_errors:
                    raise
                energy = None
                meter_error = type(exc).__name__
    completed = sum(r["completion_ns"] is not None for r in rows.values())
    for row in rows.values():
        for name, event in (("ttft_ns", "first_ns"), ("latency_ns", "completion_ns")):
            row[name] = row[event] - row["due_ns"] if row[event] is not None else None
    elapsed = (end_ns - start_ns) / 1e9
    first = [
        (r["first_ns"] - r["due_ns"]) / MS
        for r in rows.values()
        if r["first_ns"] is not None
    ]
    overrun = max(0, drained - horizon) if horizon else 0
    result = dict(
        schema="stepping/1",
        offered=len(tasks),
        admitted=index,
        completed=completed,
        error=error,
        meter_error=meter_error,
        domain=(
            "simulation"
            if clock.virtual
            else "board_sensor" if meter is not None else "unavailable"
        ),
        ttft_ms=ttft_ms,
        deadline_ms=deadline_ms,
        window_ms=window_ms,
        emitted_tokens=tokens,
        seconds=elapsed,
        tokens_per_second=tokens / elapsed if elapsed else None,
        answers_with_tokens=len(first),
        median_ttft_ms=statistics.median(first) if first else None,
        p99_gap_ms=sorted(gaps)[math.ceil(0.99 * len(gaps)) - 1] if gaps else None,
        tail_ns=end_ns - drained,
        overrun_ns=overrun,
        correct=None,
        timely=None,
        qualified=None,
    )
    if capture_outputs:
        result.update(outputs={k: r["tokens"] for k, r in rows.items()})
    if scheduled or capture_outputs or report_errors or oracle is not None:
        result.update(start_ns=start_ns, end_ns=end_ns)
    if oracle is not None:
        for task in tasks:
            r = rows[task.req_id]
            correct = r["status"] == "complete" and oracle(
                task, tuple(t[0] for t in r["tokens"])
            )
            if type(correct) is not bool:
                raise ValueError("oracle must return bool")
            timely = (
                r["status"] == "complete"
                and r["first_ns"] is not None
                and r["first_ns"] - r["due_ns"] <= ttft_ms * MS
                and r["completion_ns"] - r["due_ns"] <= deadline_ms * MS
            )
            r.update(correct=correct, timely=timely, qualified=correct and timely)
        for key in ("correct", "timely", "qualified"):
            result[key] = sum(r[key] for r in rows.values())
    screen = screen_window(energy, device_uuid, start_ns, end_ns, drained, stepped=True)
    if meter is not None:
        observed = screen["joules"]
        watts = None
        if observed is not None:
            watts = observed / ((energy["end_ns"] - energy["start_ns"]) / 1e9)
            if watts.is_integer():
                watts = int(watts)  # Preserve the stepping/1 fixture encoding.
        result.update(
            board_observation=energy,
            board_joules=observed,
            average_board_watts=watts,
            board_joules_per_answer=(
                observed / completed if observed is not None and completed else None
            ),
        )
    j = screen["joules"] if not overrun and not error else None
    q = result["qualified"]
    reason = (
        error
        or meter_error
        or (
            "overrun"
            if overrun
            else (
                screen["status"]
                if j is None
                else (
                    "quality unavailable"
                    if q is None
                    else "zero qualified" if not q else None
                )
            )
        )
    )
    result.update(
        scientific=(
            "ABSTAIN"
            if j is None
            else "SYNTHETIC" if clock.virtual else "BOARD_OBSERVATION_ONLY"
        ),
        measurement=screen,
        eligible_j=j,
        j_per_qualified=j / q if j and q else None,
        abstention=reason,
    )
    if scheduled or oracle is not None or report_errors:
        result["requests"] = [
            {k: v for k, v in r.items() if k != "tokens"} for r in rows.values()
        ]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-size", choices=QWEN_CHECKPOINTS, default="0.6B")
    parser.add_argument("--max-tokens", type=int, default=64)
    parser.add_argument("--capacity", type=int, default=4)
    parser.add_argument("--board-energy", action="store_true")
    parser.add_argument(
        "--capture-outputs",
        action="store_true",
        help="Include per-request tokens, completion flags and host monotonic bounds",
    )
    parser.add_argument("--device", type=int, default=0, help="CUDA visible ordinal")
    parser.add_argument(
        "--prefix-length",
        type=int,
        default=0,
        help="Opt in to fixed-length KV prefix reuse",
    )
    parser.add_argument("--prefix-capacity", type=int, default=4)
    parser.add_argument(
        "--arrivals-ms", help="comma-separated integer offsets in prompt order"
    )
    parser.add_argument("--spacing-ms", type=int)
    parser.add_argument(
        "--seed", type=int, help="randomize gaps up to twice --spacing-ms"
    )
    parser.add_argument("--window-ms", type=int)
    args = parser.parse_args()
    if min(args.device, args.prefix_length) < 0 or args.prefix_capacity < 1:
        parser.error("invalid device or cache parameters")
    prompts = [line.strip() for line in sys.stdin if line.strip()]
    if not prompts or min(args.max_tokens, args.capacity) < 1:
        parser.error(
            "Supply at least one prompt and positive token and capacity limits"
        )
    if args.seed is not None and args.spacing_ms is None:
        parser.error("--seed needs --spacing-ms")
    if args.spacing_ms is not None:
        if args.spacing_ms < 0 or args.arrivals_ms is not None:
            parser.error("use nonnegative spacing or a single arrival trace")
        args.arrivals_ms = ",".join(
            map(str, offsets_ms(len(prompts), args.spacing_ms, args.seed))
        )
    offsets = [0] * len(prompts)
    if args.arrivals_ms is not None:
        try:
            offsets = list(map(int, args.arrivals_ms.split(",")))
        except ValueError:
            parser.error("integer offsets required")
        if (
            len(offsets) != len(prompts)
            or min(offsets) < 0
            or max(offsets) > 2**32 * 1000
        ):
            parser.error("one nonnegative offset per prompt required")
    if args.window_ms is not None and max(offsets) >= args.window_ms:
        parser.error("window must extend beyond all arrivals")
    import torch

    torch.cuda.set_device(args.device)
    from transformers import AutoTokenizer
    from qwen_compact import CompactQwen

    checkpoint = QWEN_CHECKPOINTS[args.model_size]
    tokenizer = AutoTokenizer.from_pretrained(
        checkpoint.model, revision=checkpoint.revision
    )
    requests = []
    for index, prompt in enumerate(prompts):
        ids = tokenizer.apply_chat_template(
            [dict(role="user", content=prompt)],
            tokenize=True,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        requests.append(
            Request(index, list(ids), args.max_tokens, offsets[index] / 1000)
        )
    longest = max(len(r.prompt_ids) for r in requests)
    engine = CompactQwen(
        capacity=min(args.capacity, len(requests)),
        context=longest + args.max_tokens,
        prefill_budget=longest,
        fused=True,
        model_size=args.model_size,
    )
    if args.prefix_length:
        from prefix_cache import PrefixCache

        engine.prefix_cache = PrefixCache(args.prefix_length, args.prefix_capacity)
    from contextlib import nullcontext

    if args.board_energy:
        from board_energy import BoardEnergy
        from energybench.cli import cuda_uuid

        context = BoardEnergy(uuid=cuda_uuid(torch, args.device))
    else:
        context = nullcontext()
    with context as meter:
        result = measure(
            engine,
            requests,
            meter,
            capture_outputs=args.capture_outputs,
            report_errors=args.arrivals_ms is not None,
            scheduled=args.arrivals_ms is not None,
            window_ms=args.window_ms,
            device_uuid=cuda_uuid(torch, args.device) if args.board_energy else None,
        )
    if engine.prefix_cache is not None:
        result["prefix_cache"] = engine.prefix_cache.stats()
    if args.capture_outputs:
        import hashlib
        from pathlib import Path

        boot_path = Path("/proc/sys/kernel/random/boot_id")
        result["boot_id"] = (
            boot_path.read_text().strip() if boot_path.is_file() else None
        )
        inputs = json.dumps([r.prompt_ids for r in requests]).encode()
        result.update(
            checkpoint_revision=checkpoint.revision,
            input_sha256=hashlib.sha256(inputs).hexdigest(),
            capacity=args.capacity,
            max_tokens=args.max_tokens,
        )
    print(json.dumps(result, indent=2))
    if result["error"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
