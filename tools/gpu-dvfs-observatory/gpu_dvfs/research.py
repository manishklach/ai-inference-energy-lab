"""Offline intervention rehearsal. This module has no GPU management binding."""
from contextlib import contextmanager
from dataclasses import dataclass


@dataclass
class SimulatedCap:
    value_mw: int
    minimum_mw: int
    maximum_mw: int


@contextmanager
def rehearse(device,requested_mw,journal,*,exclusive,authorized,confirmed):
    if type(device) is not SimulatedCap:
        raise TypeError("simulation only")
    if not (exclusive and authorized and confirmed):
        raise PermissionError("rehearsal prerequisites incomplete")
    if not device.minimum_mw <= requested_mw <= device.value_mw <= device.maximum_mw:
        raise ValueError("cap outside conservative simulated range")
    original=device.value_mw
    journal.append(("capture",original))
    try:
        device.value_mw=requested_mw
        journal.append(("apply",device.value_mw))
        yield
    finally:
        device.value_mw=original
        journal.append(("restore",device.value_mw))
        if device.value_mw!=original:
            raise RuntimeError("restoration mismatch")
        journal.append(("verified",original))


def watts(value,unit):
    """Convert only a successful numeric power field with documented units."""
    if type(value) not in (int,float):
        raise ValueError("numeric power required")
    return value*{"mW":0.001,"W":1,"uW":0.000001}[unit]
