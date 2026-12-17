"""CPU-only stepping smoke test. The scripted worker serializes its own queue."""

from collections import deque
import json
import sys
from pathlib import Path

from energybench.traffic import MS, Virtual, SyntheticMeter
from engine_types import Request, TokenEvent
from harness import measure


class Script:
    eos = {99}

    def __init__(self, c):
        self.c = c
        self.queue = deque()
        self.first = True

    def add_request(self, r):
        self.queue.append(r.req_id)

    def has_unfinished(self):
        return bool(self.queue)

    def step(self):
        if self.first:
            self.first = False
            self.c.t += 200 * MS
            key = self.queue[0]
            return [TokenEvent(key, 8 if key == 3 else 7, False)]
        self.first = True
        self.c.t += 100 * MS
        return [TokenEvent(self.queue.popleft(), 99, True)]


class Meter(SyntheticMeter):
    def finish(self, start):
        m = super().finish(start)
        for sample in m["samples"]:
            sample.update(
                entry_ns=sample["monotonic_ns"], exit_ns=sample["monotonic_ns"]
            )
        m.update(joules=m["end_mj"] / 1000, average_watts=10)
        return m


def generate():
    clock = Virtual()
    requests = [
        Request(i, [3, 4], 2, t / 1000) for i, t in enumerate((0, 100, 100, 1000))
    ]
    return measure(
        Script(clock),
        requests,
        Meter(clock),
        clock=clock,
        scheduled=True,
        window_ms=2000,
        ttft_ms=500,
        deadline_ms=600,
        oracle=lambda r, t: t == (sum(r.prompt_ids), 99),
        device_uuid="fixture",
        capture_outputs=True,
        report_errors=True,
    )


if __name__ == "__main__":
    with Path(sys.argv[1]).open("xb") as out:
        out.write(json.dumps(generate(), sort_keys=True, indent=2).encode() + b"\n")
