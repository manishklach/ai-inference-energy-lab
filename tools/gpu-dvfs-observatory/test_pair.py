import unittest
from types import SimpleNamespace
from gpu_dvfs.adapters import Amd, Nvidia
from gpu_dvfs.cli import snapshot
from audit_pair import audit


class Control(unittest.TestCase):
    def test_vendors(self):
        for vendor in (Nvidia, Amd):
            calls = []

            def counter(h):
                calls.append(h)
                return (
                    len(calls) * 1000
                    if vendor == Nvidia
                    else dict(
                        energy_accumulator=len(calls) * 2000000,
                        counter_resolution=0.5,
                        timestamp=len(calls),
                    )
                )

            dev = vendor(
                SimpleNamespace(
                    nvmlDeviceGetUUID=lambda h: "A",
                    amdsmi_get_gpu_device_uuid=lambda h: "A",
                    nvmlDeviceGetTotalEnergyConsumption=counter,
                    amdsmi_get_energy_count=counter,
                )
            )
            a, r, b = [snapshot(dev, 0, 0, v) for v in (True, False, True)]
            for i, x in enumerate((a, r, b)):
                x.update(boot_id="test", monotonic_ns=i * 100, end_ns=i * 100 + 50)
                for value in x["fields"].values():
                    value.update(entry_ns=i * 100, exit_ns=i * 100 + 10)
            self.assertEqual(len(calls), 2)
            self.assertEqual(audit(a, [r], b)["counter_delta_j"], 1)
            self.assertIsNone(audit(a, [r], b)["eligible_j"])
            self.assertEqual(audit(a, [r], b)["available_power_samples"], 0)
            with self.assertRaises(ValueError):
                audit(a, [dict(r, boot_id="other")], b)
            with self.assertRaises(ValueError):
                audit(a, [r, r], b)
            for field in ("energy_mj", "energy_accumulator"):
                if field in b["fields"]:
                    b["fields"][field]["value"] = 0
                    self.assertIsNone(audit(a, [r], b)["counter_delta_j"])
                    b["fields"][field]["status"] = "unsupported"
                    self.assertIn("unavailable", audit(a, [r], b)["counter_error"])

    def test_native_status_requires_integer(self):
        from audit_pair import delta
        def point(code, value):
            return dict(vendor="nvidia", fields={"energy_mj": dict(
                status="ok", native_status=code, value=value, unit="mJ")})
        for code in (False, 0.0, None):
            with self.assertRaises(ValueError):
                delta(point(0, 100), point(code, 200))

    def test_overhead(self):
        from overhead import compare

        rows = [
            dict(
                arm=a,
                block=i // 2,
                device="one",
                runtime="pinned",
                workload_sha256="1" * 64,
                output_sha256="2" * 64,
                ok=True,
                elapsed_ns=100 if a == "A" else 105,
            )
            for i, a in enumerate("ABBAABBA")
        ]
        self.assertTrue(compare(rows)["all_within_5pct"])
        rows[1]["elapsed_ns"] = 106
        self.assertFalse(compare(rows)["all_within_5pct"])
        rows[2]["output_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            compare(rows)
