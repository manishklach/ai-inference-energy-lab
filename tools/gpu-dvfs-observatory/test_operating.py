import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

from gpu_dvfs.adapters import Nvidia, Amd
from gpu_dvfs.operating import inspect_state, counter_j


class Operating(unittest.TestCase):
    def test_memory_temperature_and_denial(self):
        value = NS(nvmlReturn=0, fieldId=82, valueType=1, value=NS(uiVal=47))
        gpu = Nvidia(NS(NVML_FI_DEV_MEMORY_TEMP=82, nvmlDeviceGetFieldValues=lambda h, ids:[value]))
        self.assertNotIn("memory_temperature", gpu.fields(0))
        self.assertEqual(gpu.fields(0, diagnostic=True)["memory_temperature"]["value"], 47)
        value.nvmlReturn = 4
        self.assertEqual(gpu.fields(0, True)["memory_temperature"]["status"], "permission_denied")
        self.assertIsNone(gpu.fields(0, True)["current"]["value"])

    def test_scopes(self):
        gpu = Amd(NS(AmdSmiTemperatureType=NS(HOTSPOT=1,MEMORY=2),
                     AmdSmiTemperatureMetric=NS(CURRENT=0), amdsmi_get_temp_metric=lambda h,t,m:40+t))
        f = gpu.fields(0, diagnostic=True)
        self.assertEqual(f["memory_temperature"]["value"], 42)
        self.assertEqual(f["hotspot"]["value"], 41)
        self.assertIsNone(f["vddgfx_voltage"]["value"])
        self.assertIsNone(f["temperature"]["value"])

    def test_scale(self):
        f = {"energy_accumulator":dict(value=500000,status="ok",unit="count"),
             "energy_counter_resolution":dict(value=2,status="ok",unit="uJ/count")}
        self.assertEqual(counter_j(f), 1)
        f["energy_counter_resolution"]["unit"] = "mJ"
        self.assertIsNone(counter_j(f))

    def test_reset_and_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"test"
            a = json.loads(Path(__file__).with_name("synthetic.jsonl").read_text().splitlines()[0])
            a["fields"]["energy_mj"] = dict(a["fields"]["sm_mhz"],value=3000,unit="mJ",api="fixture")
            b = json.loads(json.dumps(a))
            for key in ("monotonic_ns", "end_ns"):
                b[key] += 10
            for f in b["fields"].values():
                for key in ("entry_ns", "exit_ns"):
                    f[key] += 10
            b["fields"]["energy_mj"]["value"] = 1
            def check():
                p.write_text(json.dumps(a)+"\n"+json.dumps(b))
                return inspect_state(p)
            result = check()
            self.assertIn("counter_decrease", result["warnings"])
            self.assertEqual(result["max_call_ns"]["fixture"],1)
            self.assertIsNone(result["energy_eligible"])
            b["fields"]["uuid"]["value"] = "changed"
            with self.assertRaises(ValueError):
                check()
            b["fields"]["uuid"]["value"] = a["fields"]["uuid"]["value"]
            b["end_ns"] = 0
            with self.assertRaises(ValueError):
                check()

    def test_bind_probe(self):
        with tempfile.TemporaryDirectory() as tmp:
            p, q = Path(tmp)/"trace", Path(tmp)/"probe"
            a = json.loads(Path(__file__).with_name("synthetic.jsonl").read_text().splitlines()[0])
            a["boot_id"]="demo"
            a["fields"]["driver"]=dict(a["fields"]["name"], value="driver")
            b=json.loads(json.dumps(a))
            a["fields"]["energy_mj"]=dict(a["fields"]["sm_mhz"],value=7000,unit="mJ")
            q.write_text(json.dumps(a))
            b.update(monotonic_ns=8,end_ns=12)
            for v in b["fields"].values():
                v.update(entry_ns=9,exit_ns=10)
            p.write_text(json.dumps(b))
            result=inspect_state(p,q)
            self.assertEqual(result["capability_counts"]["energy_mj"],{"supported_not_collected":1})
            b["boot_id"]="other"
            p.write_text(json.dumps(b))
            with self.assertRaises(ValueError):
                inspect_state(p,q)
