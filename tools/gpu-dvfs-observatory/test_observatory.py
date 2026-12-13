import hashlib
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch

from gpu_dvfs.adapters import Amd, Nvidia, Fields
from gpu_dvfs.cli import snapshot, export, samples, main, select
from gpu_dvfs.research import rehearse, SimulatedCap, watts
from compare import compare


class Fault(Exception):
    def __init__(self,status):
        self.value=37
        super().__init__(status)


def fixture():
    return NS(NVML_CLOCK_SM=1,NVML_CLOCK_MEM=2,nvmlDeviceGetClockInfo=lambda h,c:0,
              nvmlDeviceGetName=lambda h:b"synthetic",nvmlDeviceGetUUID=lambda h:"synthetic-device",
              nvmlDeviceGetSupportedMemoryClocks=lambda h:[100],
              nvmlDeviceGetSupportedGraphicsClocks=lambda h,m:[200])


class Tests(unittest.TestCase):
    def test_nvidia_zero_and_capabilities(self):
        fields=Nvidia(fixture()).fields(0,True)
        self.assertEqual((fields["sm_mhz"]["status"],fields["sm_mhz"]["value"]),("ok",0))
        self.assertEqual(fields["graphics_at_memory_100"]["value"],[200])
        self.assertEqual(fields["power"]["status"],"unsupported")

    def test_amd_fields(self):
        module=NS(AmdSmiClkType=NS(GFX=0,MEM=1),amdsmi_get_clock_info=lambda h,c:dict(clk=0,max_clk=100),
                  amdsmi_get_power_info=lambda h:dict(current_socket_power="N/A",average_socket_power=12))
        f=Amd(module).fields(0,True)
        self.assertEqual(f["graphics_mhz"]["value"],0)
        self.assertEqual(f["memory_max_clk"]["value"],100)
        self.assertEqual(f["graphics_min_clk"]["status"],"missing")
        self.assertEqual(f["current_socket_power"]["status"],"missing")
        self.assertEqual(f["average_socket_power"]["value"],12)

    def test_voltage_scope_and_missing_rail(self):
        def voltage(handle, rail, kind):
            if rail == 2:
                raise Fault("NOT_SUPPORTED")
            return 710
        module = NS(AmdSmiVoltageMetric=NS(CURRENT=0),
                    AmdSmiVoltageType=NS(VDDGFX=1, VDDBOARD=2),
                    amdsmi_get_gpu_volt_metric=voltage)
        adapter = Amd(module)
        fields = adapter.fields(0, True)
        reading = fields["vddgfx_voltage"]
        self.assertEqual((reading["value"], reading["unit"], reading["scope"]), (710, "mV", "VDDGFX"))
        missing = fields["vddboard_voltage"]
        self.assertEqual((missing["value"], missing["status"], missing["native_status"]), (None, "unsupported", 37))
        self.assertNotIn("vddgfx_voltage", adapter.fields(0))

    def test_native_failures(self):
        for msg,expected in [("NO_PERMISSION","permission_denied"),("GPU_IS_LOST","device_unavailable"),
                             ("NOT_SUPPORTED","unsupported"),("unexpected","api_error")]:
            def fail():
                raise Fault(msg)
            f=Fields(NS(call=fail))
            f.read("x","call")
            self.assertEqual(f.fields["x"]["status"],expected)
            self.assertEqual(f.fields["x"]["native_status"],37)

    def test_export_and_invalid_time(self):
        row=snapshot(Nvidia(fixture()),0,0,False)
        with tempfile.TemporaryDirectory() as tmp:
            src,dst=Path(tmp)/"in",Path(tmp)/"out"
            src.write_text(json.dumps(row)+"\n")
            info=export(src,dst)
            self.assertEqual(info["sha256"],hashlib.sha256(dst.read_bytes()).hexdigest())
            self.assertEqual(json.loads(dst.read_bytes()),row)
            row["end_ns"]=0
            src.write_text(json.dumps(row))
            with self.assertRaises(ValueError):
                export(src,Path(tmp)/"invalid")
            self.assertFalse((Path(tmp)/"invalid").exists())

    def test_interruption_closes_binding(self):
        mod=fixture()
        called=[]
        mod.nvmlInit=lambda:None
        mod.nvmlShutdown=lambda:called.append("shutdown")
        mod.nvmlDeviceGetCount=lambda:1
        mod.nvmlDeviceGetHandleByIndex=lambda i:i
        with patch("gpu_dvfs.cli.display",side_effect=KeyboardInterrupt),patch("importlib.import_module",return_value=mod):
            self.assertEqual(main(["monitor","--vendor","nvidia"]),130)
        self.assertEqual(called,["shutdown"])
        with self.assertRaises(ValueError):
            select([1],-1)

    def test_schedule(self):
        now=[0]
        def read():
            now[0]+=3_000_000
            return {}
        def sleep(s):
            now[0]+=round(s*1e9)
        seq=list(samples(read,2,.01,lambda:now[0],sleep))
        self.assertEqual([r["scheduled_ns"] for r in seq],[0,4_000_000,8_000_000])

    def test_restore_and_conversion(self):
        cap=SimulatedCap(20000,10000,30000)
        log=[]
        with self.assertRaises(KeyboardInterrupt):
            with rehearse(cap,15000,log,exclusive=True,authorized=True,confirmed=True):
                raise KeyboardInterrupt
        self.assertEqual(cap.value_mw,20000)
        self.assertEqual(log[-1],("verified",20000))
        self.assertEqual(watts(15000,"mW"),15)
        with self.assertRaises(PermissionError):
            with rehearse(cap,15000,log,exclusive=False,authorized=True,confirmed=True):
                pass

    def test_pair_rejects_mismatch(self):
        r=dict(input_sha256="a",checkpoint_revision="b",max_tokens=1,capacity=1,completed=1,
               outputs={"0":[[1,True]]},tokens_per_second=1,median_ttft_ms=1,p99_gap_ms=None)
        self.assertTrue(compare((r,"device",{}),(r,"device",{}))["exact_output_parity"])
        with self.assertRaises(ValueError):
            compare((r,"device",{}),(r,"other",{}))


class CoverageTests(unittest.TestCase):
    def test_capture(self):
        from gpu_dvfs.cli import coverage
        source = Path(__file__).with_name("synthetic.jsonl")
        a = json.loads(source.read_bytes().splitlines()[0])
        b = json.loads(json.dumps(a))
        for obj in [b,*b["fields"].values()]:
            for k in list(obj):
                if k.endswith("_ns"):
                    obj[k] += 100
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"capture"
            def write(second):
                p.write_text(json.dumps(a)+"\n"+json.dumps(second))
            write(b)
            r=coverage(p)
            self.assertEqual(r["max_start_gap_ns"],100)
            self.assertEqual(r["field_status"]["sm_mhz"]["ok"],2)
            self.assertIsNone(r["energy_eligible"])
            a["boot_id"]="11111111-1111-4111-8111-111111111111"
            b["boot_id"]="22222222-2222-4222-8222-222222222222"
            write(b)
            with self.assertRaises(ValueError):
                coverage(p)
            b["boot_id"]=a["boot_id"]
            write(b)
            self.assertEqual(coverage(p)["samples"],2)
            write(a)
            with self.assertRaises(ValueError):
                coverage(p)
            b["fields"]["uuid"]["value"]="other"
            write(b)
            with self.assertRaises(ValueError):
                coverage(p)


if __name__=="__main__":
    unittest.main()
