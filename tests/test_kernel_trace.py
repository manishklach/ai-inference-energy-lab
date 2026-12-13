import hashlib
import unittest
from pathlib import Path
from energybench.kernel_trace import parse, census

PIN = "ef10bbf1004b52eafc6b1f8baa72c101f139830525c8bbd7ea6036bedb2648e8"
RAW = (
    Path(__file__).resolve().parents[1] / "examples/kernel/synthetic.json"
).read_bytes()


class Kernels(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(
            census(parse(RAW, PIN)),
            {
                "0": dict(
                    events=3, sum_ns=11000, union_ns=8000, span_ns=10000, energy_j=None
                )
            },
        )

    def test_reject(self):
        with self.assertRaises(ValueError):
            parse(RAW + b" ", PIN)
        for raw in (RAW.replace(b"kernel", b"cpu_op"), RAW.replace(b":5,", b":-5,")):
            with self.assertRaises(ValueError):
                parse(raw, hashlib.sha256(raw).hexdigest())
