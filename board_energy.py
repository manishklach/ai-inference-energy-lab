"""Read the selected board's cumulative energy counter (millijoules)."""

import ctypes
import threading
import time


class BoardEnergy:
    def __init__(self, index=0, *, uuid=None):
        self.lib = ctypes.CDLL("libnvidia-ml.so.1")
        self.handle = ctypes.c_void_p()
        self.check(self.lib.nvmlInit_v2())
        self.thread = None
        self.closed = False
        try:
            if uuid:
                self.check(
                    self.lib.nvmlDeviceGetHandleByUUID(
                        uuid.encode(), ctypes.byref(self.handle)
                    )
                )
            else:
                self.check(
                    self.lib.nvmlDeviceGetHandleByIndex_v2(
                        index, ctypes.byref(self.handle)
                    )
                )
            buf = ctypes.create_string_buffer(96)
            self.check(self.lib.nvmlDeviceGetUUID(self.handle, buf, len(buf)))
            self.uuid = buf.value.decode()
            if uuid and self.uuid.lower() != uuid.lower():
                raise ValueError("CUDA/NVML identity mismatch")
        except BaseException:
            self.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def _stop(self):
        if self.thread:
            self.stop_sampling.set()
            self.thread.join()
            self.thread = None

    def close(self):
        if not self.closed:
            self._stop()
            self.closed = True
            self.check(self.lib.nvmlShutdown())

    @staticmethod
    def check(status):
        if status:
            raise RuntimeError(f"NVML energy counter unavailable (status {status})")

    def read(self):
        value = ctypes.c_ulonglong()
        self.check(
            self.lib.nvmlDeviceGetTotalEnergyConsumption(
                self.handle, ctypes.byref(value)
            )
        )
        return time.monotonic_ns(), value.value

    def sample(self):
        value = ctypes.c_uint()
        start = time.monotonic_ns()
        code = self.lib.nvmlDeviceGetPowerUsage(self.handle, ctypes.byref(value))
        end = time.monotonic_ns()
        return dict(
            monotonic_ns=(start + end) // 2,
            entry_ns=start,
            exit_ns=end,
            status=code,
            power_mw=None if code else value.value,
        )

    def begin(self):
        if self.closed or self.thread:
            raise RuntimeError("invalid meter lifecycle")
        self.samples = [self.sample()]
        self.stop_sampling = threading.Event()

        def collect():
            deadline = time.monotonic() + 0.02
            while not self.stop_sampling.wait(max(0, deadline - time.monotonic())):
                try:
                    self.samples.append(self.sample())
                except Exception:
                    self.samples.append(
                        dict(status=-1, power_mw=None, monotonic_ns=time.monotonic_ns())
                    )
                    return
                deadline += 0.02
                if deadline < time.monotonic():
                    deadline = time.monotonic() + 0.02

        start = self.read()
        self.thread = threading.Thread(target=collect, daemon=True)
        self.thread.start()
        return start

    def finish(self, start):
        try:
            end = self.read()
        finally:
            self._stop()
        self.samples.append(self.sample())
        result = self.window(start, end)
        result.update(
            samples=self.samples,
            uuid=self.uuid,
            requested_poll_ms=20,
            counter_resolved=end[1] > start[1],
        )
        return result

    @staticmethod
    def window(start, end):
        elapsed = (end[0] - start[0]) / 1e9
        joules = (end[1] - start[1]) / 1000
        if elapsed <= 0 or joules < 0:
            raise ValueError("Invalid board-energy counter interval")
        return dict(
            start_ns=start[0],
            end_ns=end[0],
            start_mj=start[1],
            end_mj=end[1],
            seconds=elapsed,
            joules=joules,
            average_watts=joules / elapsed,
        )
