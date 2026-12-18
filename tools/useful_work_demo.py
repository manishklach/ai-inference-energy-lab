"""Two scripted services using the public scheduled stepping harness."""

import argparse
from pathlib import Path

from energybench.protocol import encode
from energybench.traffic import MS, SyntheticMeter, Virtual
from engine_types import Request, TokenEvent
from harness import measure


class Service:
    eos = {99}

    def __init__(self, clock, name):
        self.clock = clock
        self.name = name
        self.active = None

    def add_request(self, request):
        if self.active is not None:
            raise RuntimeError("unexpected overlap")
        self.active = request.req_id
        self.first = True

    def has_unfinished(self):
        return self.active is not None

    def step(self):
        i = self.active
        if self.first:
            self.clock.t += 100 * MS
            self.first = False
            return [TokenEvent(i, i + 1, False)]
        latency = {10: 550, 11: 650, 12: 750}.get(i, 400) if self.name == "B" else 400
        self.clock.t += (latency - 100) * MS
        self.active = None
        return [TokenEvent(i, 99, True)]


class Constant(SyntheticMeter):
    def __init__(self, clock, watts):
        super().__init__(clock)
        self.watts = watts

    def finish(self, start):
        m = super().finish(start)
        for point in m["samples"]:
            t = point["monotonic_ns"]
            point.update(power_mw=self.watts * 1000, entry_ns=t, exit_ns=t)
        mj = self.watts * (m["end_ns"] - start) // MS
        m.update(end_mj=mj, joules=mj / 1000, average_watts=self.watts)
        return m


def generate():
    result = {"schema": "useful-work/1", "task": "i + 1 then EOS 99", "services": {}}
    for name, watts in (("A", 10), ("B", 8)):
        clock = Virtual()
        result["services"][name] = measure(
            Service(clock, name),
            [Request(i, [i, 1], 2, i - 1) for i in range(1, 13)],
            Constant(clock, watts),
            clock=clock,
            scheduled=True,
            window_ms=12000,
            ttft_ms=200,
            deadline_ms=500,
            oracle=lambda task, tokens: tokens == (sum(task.prompt_ids), 99),
            device_uuid="fixture",
            capture_outputs=True,
            report_errors=True,
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    record = generate()
    if args.out:
        try:
            with args.out.open("xb") as f:
                f.write(encode(record))
        except FileExistsError:
            parser.error("choose a new output path")
    print("Synthetic CPU example | 500 ms completion | 200 ms first token")
    a, b = record["services"].values()
    for name, r in record["services"].items():
        late = [str(q["id"]) for q in r["requests"] if not q["timely"]]
        print(
            f"{name}  {r['eligible_j']:g} J  {r['correct']}/12 correct  {r['qualified']}/12 qualified  "
            f"{r['j_per_qualified']:.2f} JQA  late: {', '.join(late) or 'none'}"
        )
    print(
        f"B vs A  {100*(b['eligible_j']/a['eligible_j']-1):+.0f}% gross energy  "
        f"{100*(b['j_per_qualified']/a['j_per_qualified']-1):+.1f}% JQA"
    )
