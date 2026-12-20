"""FIFO workload driver with clock-based releases independent of worker progress."""

from queue import Queue
from threading import Thread
from time import monotonic_ns, sleep
from engine_types import Request
from .protocol import MS, require, validate


class Clock:
    virtual = False
    now = staticmethod(monotonic_ns)

    def until(self, t):
        while (remaining := t - self.now()) > 0:
            sleep(remaining / 1e9)


class Virtual(Clock):
    virtual = True
    t = 0

    def now(self):
        return self.t

    def until(self, t):
        self.t = max(self.t, t)


def run(plan, worker, clock, meter=None):
    validate(plan)
    return _drive(plan, worker, clock, meter)


def _drive(plan, worker, clock, meter):
    scheduled = plan["schedule"] != "back-to-back"
    fifo = Queue()
    trace = []
    error = None
    meter_start = None
    if meter:
        try:
            meter_start = meter.begin()
        except Exception as exc:
            error = str(exc)
    origin = clock.now()

    def release():
        for task in plan["requests"]:
            clock.until(origin + task["arrival_ms"] * MS)
            fifo.put(clock.now())

    sender = None
    if scheduled and not clock.virtual:
        sender = Thread(target=release)
        sender.start()
    previous = origin
    broken = False
    for task in plan["requests"]:
        due = origin + task["arrival_ms"] * MS if scheduled else previous
        if sender:
            arrived = fifo.get()
        else:
            clock.until(due)
            arrived = due if clock.virtual else clock.now()
        start = clock.now()
        row = dict(
            id=task["id"],
            due_ns=due,
            arrival_ns=arrived,
            start_ns=start,
            tokens=[],
            error=None,
        )
        if broken:
            row["status"] = "cancelled"
        else:
            try:
                ids = worker.inputs[task["id"]]
                worker.add_request(
                    Request(
                        task["id"], list(ids), plan["max_tokens"], (due - origin) / 1e9
                    )
                )
                for _ in range(plan["max_tokens"]):
                    events = worker.step()
                    now = clock.now()
                    require(
                        len(events) == 1 and events[0].req_id == task["id"],
                        "event accounting",
                    )
                    event = events[0]
                    row["tokens"].append([now, event.token_id, bool(event.finished)])
                    if event.finished:
                        require(not worker.has_unfinished(), "residual work")
                        row["status"] = "complete"
                        break
                else:
                    raise RuntimeError("token budget exceeded")
            except Exception as exc:
                row.update(status="failed", error=type(exc).__name__)
                broken = True
        previous = row["end_ns"] = clock.now()
        trace.append(row)
    if sender:
        sender.join()
    clock.until(origin + plan["window_ms"] * MS)
    end = clock.now()
    energy = None
    if meter_start is not None:
        try:
            energy = meter.finish(meter_start)
        except Exception as exc:
            error = str(exc)
    return dict(
        origin_ns=origin,
        end_ns=end,
        requests=trace,
        meter=energy,
        meter_error=error,
        partial_samples=getattr(meter, "samples", []) if error else [],
        inputs=worker.inputs,
        runtime=worker.runtime,
    )


class Fixture:
    """One deliberately bad answer, variable service time, no model execution."""

    def __init__(self, clock, plan):
        self.clock = clock
        self.inputs = [list(t["prompt"].encode()) for t in plan["requests"]]
        self.runtime = dict(kind="synthetic", version=1, uuid="fixture")

    def add_request(self, req):
        self.req = req
        self.pos = 0

    def step(self):
        from engine_types import TokenEvent

        self.clock.t += (300 if self.pos == 0 else 100) * MS
        i = self.req.req_id
        token = 151645 if self.pos else 15 + (0 if i == 5 else [5, 8, 7][i % 3])
        self.pos += 1
        return [TokenEvent(i, token, self.pos == 2)]

    def has_unfinished(self):
        return self.pos != 2


class SyntheticMeter:
    def __init__(self, clock):
        self.clock = clock

    def begin(self):
        return self.clock.now()

    def finish(self, t):
        end = self.clock.now()
        return dict(
            uuid="fixture",
            start_ns=t,
            end_ns=end,
            start_mj=0,
            end_mj=(end - t) * 10 // MS,
            samples=[
                dict(monotonic_ns=x, power_mw=10000, status=0)
                for x in range(t, end + 1, 100 * MS)
            ],
        )


def offsets_ms(count, spacing_ms, seed=None):
    """Fixed start-to-start spacing or seeded gaps in [0, 2 * spacing_ms]."""
    import random

    require(type(count) is int and count > 0, "count")
    require(type(spacing_ms) is int and spacing_ms >= 0, "spacing")
    if seed is None:
        return [i * spacing_ms for i in range(count)]
    require(type(seed) is int, "seed")
    rng = random.Random(seed)
    result = [0]
    for _ in range(count - 1):
        result.append(result[-1] + rng.randrange(2 * spacing_ms + 1))
    return result


def aggregate_jqa(windows):
    """Caller groups compatible, disjoint scored windows. Never discard failures."""
    from collections.abc import Mapping
    from math import fsum, isfinite

    rows = list(windows)
    if not rows:
        raise ValueError("empty windows")
    domain = None
    energies = []
    count = 0
    complete = True
    try:
        for row in rows:
            require(isinstance(row, Mapping), "window")
            require({"domain", "eligible_j", "qualified"} <= row.keys(), "fields")
            kind = row["domain"]
            require(isinstance(kind, str) and kind.strip(), "domain")
            require(domain is None or kind == domain, "incompatible windows")
            domain = kind
            j, q = row["eligible_j"], row["qualified"]
            if j is not None:
                require(type(j) in (float, int) and isfinite(j) and j >= 0, "energy")
                energies.append(j)
            if q is not None:
                require(type(q) is int and q >= 0, "qualified")
                count += q
            if "offered" in row:
                n = row["offered"]
                require(type(n) is int and n >= 0 and (q is None or q <= n), "offered")
            complete &= j is not None and q is not None
        total = fsum(energies)
        require(isfinite(total), "total energy")
        return total / count if complete and count else None
    except OverflowError as exc:
        raise ValueError("unrepresentable aggregate") from exc
