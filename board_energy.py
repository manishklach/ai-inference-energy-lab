"""Read the single visible board's cumulative energy counter (millijoules)."""
import ctypes
import threading
import time


class BoardEnergy:
    def __init__(self):
        self.lib = ctypes.CDLL("libnvidia-ml.so.1")
        self.handle = ctypes.c_void_p()
        self.check(self.lib.nvmlInit_v2())
        self.check(self.lib.nvmlDeviceGetHandleByIndex_v2(0, ctypes.byref(self.handle)))

    @staticmethod
    def check(status):
        if status:
            raise RuntimeError(f"NVML energy counter unavailable (status {status})")

    def read(self):
        value = ctypes.c_ulonglong()
        self.check(self.lib.nvmlDeviceGetTotalEnergyConsumption(self.handle, ctypes.byref(value)))
        return time.monotonic_ns(), value.value

    def scalar(self, function, *args):
        value = ctypes.c_uint()
        code = getattr(self.lib, function)(self.handle, *args, ctypes.byref(value))
        return None if code else value.value

    def sample(self):
        return dict(monotonic_ns=time.monotonic_ns(),
                    power_mw=self.scalar("nvmlDeviceGetPowerUsage"),
                    enforced_limit_mw=self.scalar("nvmlDeviceGetEnforcedPowerLimit"),
                    sm_clock_mhz=self.scalar("nvmlDeviceGetClockInfo", 1),
                    memory_clock_mhz=self.scalar("nvmlDeviceGetClockInfo", 2),
                    temperature_c=self.scalar("nvmlDeviceGetTemperature", 0))

    def begin(self):
        self.samples = [self.sample()]
        self.stop_sampling = threading.Event()

        def collect():
            while not self.stop_sampling.wait(0.02):
                self.samples.append(self.sample())

        self.thread = threading.Thread(target=collect, daemon=True)
        self.thread.start()
        return self.read()

    def finish(self, start):
        end = self.read()
        self.stop_sampling.set()
        self.thread.join()
        self.samples.append(self.sample())
        result = self.window(start, end)
        result.update(samples=self.samples, requested_poll_ms=20,
                      counter_resolved=end[1] > start[1])
        return result

    @staticmethod
    def window(start, end):
        elapsed = (end[0] - start[0]) / 1e9
        joules = (end[1] - start[1]) / 1000
        if elapsed <= 0 or joules < 0:
            raise ValueError("Invalid board-energy counter interval")
        return dict(start_ns=start[0], end_ns=end[0], start_mj=start[1], end_mj=end[1],
                    seconds=elapsed, joules=joules, average_watts=joules / elapsed)
