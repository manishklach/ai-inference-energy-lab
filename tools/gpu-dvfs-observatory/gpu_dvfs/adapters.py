"""Vendor query definitions. Each field retains its native unit, scope and status."""
import time


def native_error(exc):
    code = getattr(exc, "value", getattr(exc, "err_code", None))
    name = (type(exc).__name__ + " " + str(exc)).upper().replace("_", "").replace(" ", "")
    status = "api_error"
    for tokens, category in [
        (("NODATA",),"missing"),
        (("NOTSUPPORTED","NOTIMPLEMENTED","FUNCTIONNOTFOUND"),"unsupported"),
        (("NOPERM","PERMISSION","NOACCESS"),"permission_denied"),
        (("GPULOST","GPUISLOST","DEVICENOTFOUND","DEVICENOTINIT","NODRV","DRIVERNOTLOADED"),"device_unavailable"),
    ]:
        if any(t in name for t in tokens):
            status = category
            break
    return status, code if isinstance(code,int) else None, str(exc)


class Fields:
    """Cache a query within one snapshot so sibling fields share a read interval."""
    def __init__(self, library):
        self.library = library
        self.cache = {}
        self.fields = {}

    def read(self, field, api, args=(), *, unit=None, scope="device", select=None):
        key = (api, tuple(id(a) if not isinstance(a,(int,str)) else a for a in args))
        if key not in self.cache:
            start = time.monotonic_ns()
            fn = getattr(self.library, api, None)
            if fn is None or any(a is None for a in args):
                result = (None,"unsupported",None,"binding entry or enum unavailable")
            else:
                try:
                    result = (fn(*args),"ok",0,None)
                except Exception as exc:
                    result = (None,*native_error(exc))
            self.cache[key] = (*result,start,time.monotonic_ns())
        value,status,code,detail,start,end = self.cache[key]
        if status=="ok":
            try:
                value = select(value) if select else value
                if isinstance(value,bytes):
                    value = value.decode("utf-8",errors="replace")
                if value is None or (isinstance(value,str) and value in {"N/A","UNKNOWN",""}):
                    status,detail,value = "missing","vendor supplied no value",None
            except (KeyError,AttributeError,IndexError,TypeError) as exc:
                status,detail,value = "missing",str(exc),None
        self.fields[field] = dict(api=api,native_status=code,status=status,detail=detail,value=value,
                                  unit=unit,scope=scope,entry_ns=start,exit_ns=end)
        return value


class Nvidia:
    vendor="nvidia"

    def __init__(self,lib):
        self.lib=lib

    def open(self):
        self.lib.nvmlInit()

    def close(self):
        self.lib.nvmlShutdown()

    def handles(self):
        return [self.lib.nvmlDeviceGetHandleByIndex(i) for i in range(self.lib.nvmlDeviceGetCount())]

    def fields(self,h,capabilities=False):
        lib=self.lib
        f=Fields(lib)
        def read(name,method,*args,**kw):
            return f.read(name,"nvmlDeviceGet"+method,(h,*args),**kw)
        read("name","Name")
        read("uuid","UUID")
        f.read("driver","nvmlSystemGetDriverVersion",scope="host")
        f.read("library","nvmlSystemGetNVMLVersion",scope="host")
        for name,domain in [("sm_mhz","NVML_CLOCK_SM"),("memory_mhz","NVML_CLOCK_MEM")]:
            read(name,"ClockInfo",getattr(lib,domain,None),unit="MHz")
        read("pstate","PerformanceState",unit="P-state")
        read("power","PowerUsage",unit="mW",scope="device power sensor")
        read("temperature","Temperature",getattr(lib,"NVML_TEMPERATURE_GPU",None),unit="degC")
        read("utilization","UtilizationRates",unit="%",select=lambda v:v.gpu)
        for name in ("used","total"):
            read("memory_"+name,"MemoryInfo",unit="bytes",select=lambda v,n=name:getattr(v,n))
        method = "CurrentClocksEventReasons" if hasattr(lib,"nvmlDeviceGetCurrentClocksEventReasons") else "CurrentClocksThrottleReasons"
        read("limiting_reasons",method,unit="NVML bitmask")
        read("power_limit","PowerManagementLimit",unit="mW")
        if capabilities:
            read("energy_mj","TotalEnergyConsumption",unit="mJ",scope="NVML device counter")

            read("graphics_mhz","ClockInfo",getattr(lib,"NVML_CLOCK_GRAPHICS",None),unit="MHz")
            mem=read("supported_memory","SupportedMemoryClocks",unit="MHz")
            for clock in mem or []:
                read(f"graphics_at_memory_{clock}","SupportedGraphicsClocks",clock,unit="MHz")
            read("power_limit_range","PowerManagementLimitConstraints",unit="mW")
        return f.fields


class Amd:
    vendor="amd"

    def __init__(self,lib):
        self.lib=lib

    def open(self):
        self.lib.amdsmi_init()

    def close(self):
        self.lib.amdsmi_shut_down()

    def handles(self):
        return self.lib.amdsmi_get_processor_handles()

    def fields(self,h,capabilities=False):
        f=Fields(self.lib)
        def enum(group,name):
            return getattr(getattr(self.lib,group,None),name,None)
        def read(name,method,*args,key=None,**kw):
            return f.read(name,"amdsmi_get_"+method,(h,*args),select=(lambda v:v[key]) if key else None,**kw)
        read("name","gpu_asic_info",key="market_name")
        read("uuid","gpu_device_uuid")
        read("driver","gpu_driver_info",key="driver_version")
        f.read("library","amdsmi_get_lib_version",scope="host")
        for field,domain in [("graphics","GFX"),("memory","MEM")]:
            clock=enum("AmdSmiClkType",domain)
            read(field+"_mhz","clock_info",clock,key="clk",unit="MHz")
            if capabilities:
                for limit in ("min_clk","max_clk"):
                    read(field+"_"+limit,"clock_info",clock,key=limit,unit="MHz")
        read("pstate","gpu_perf_level",unit="AMD performance level")
        for field in ("current_socket_power","average_socket_power"):
            read(field,"power_info",key=field,unit="W",scope="socket")
        read("temperature","temp_metric",enum("AmdSmiTemperatureType","EDGE"),
             enum("AmdSmiTemperatureMetric","CURRENT"),unit="degC",scope="edge")
        read("utilization","gpu_activity",key="gfx_activity",unit="%")
        for field in ("used","total"):
            read("memory_"+field,"gpu_vram_usage",key="vram_"+field,unit="MB")
        mode=f.read("virtualization_mode","amdsmi_get_gpu_virtualization_mode",(h,),
                    select=lambda v:v["mode"].name)
        cap_unit={"BAREMETAL":"uW","HOST":"W"}.get(mode)
        read("power_limit","power_cap_info",key="power_cap",unit=cap_unit)
        if capabilities:
            for field,key,unit in (("energy_accumulator","energy_accumulator","count"),
                                   ("energy_counter_resolution","counter_resolution","uJ/count"),
                                   ("energy_timestamp","timestamp","native")):
                read(field,"energy_count",key=key,unit=unit,scope="AMD SMI device counter")

            for rail in ("VDDGFX", "VDDBOARD"):
                read(rail.lower()+"_voltage", "gpu_volt_metric", enum("AmdSmiVoltageType",rail),
                     enum("AmdSmiVoltageMetric","CURRENT"), unit="mV", scope=rail)
            for field in ("min_power_cap","max_power_cap"):
                read(field,"power_cap_info",key=field,unit=cap_unit)
        return f.fields
