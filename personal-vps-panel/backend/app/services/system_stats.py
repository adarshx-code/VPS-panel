import os
import shutil
import time

class MemoryInfo:
    def __init__(self, total=0, used=0, percent=0.0):
        self.total = total
        self.used = used
        self.percent = percent

class SwapInfo:
    def __init__(self, used=0):
        self.used = used

class DiskInfo:
    def __init__(self, total=0, used=0, percent=0.0):
        self.total = total
        self.used = used
        self.percent = percent

class NetInfo:
    def __init__(self, bytes_sent=0, bytes_recv=0):
        self.bytes_sent = bytes_sent
        self.bytes_recv = bytes_recv

def virtual_memory() -> MemoryInfo:
    try:
        with open('/proc/meminfo', 'r') as f:
            lines = f.readlines()
            mem_info = {}
            for line in lines:
                parts = line.split()
                if len(parts) >= 2:
                    mem_info[parts[0].strip(':')] = int(parts[1]) * 1024 # convert kb to bytes
            
            total = mem_info.get('MemTotal', 0)
            available = mem_info.get('MemAvailable', mem_info.get('MemFree', 0))
            used = total - available
            percent = (used / total) * 100.0 if total > 0 else 0.0
            
            return MemoryInfo(total=total, used=used, percent=percent)
    except Exception:
        return MemoryInfo()

def swap_memory() -> SwapInfo:
    try:
        with open('/proc/meminfo', 'r') as f:
            lines = f.readlines()
            mem_info = {}
            for line in lines:
                parts = line.split()
                if len(parts) >= 2:
                    mem_info[parts[0].strip(':')] = int(parts[1]) * 1024
            
            total = mem_info.get('SwapTotal', 0)
            free = mem_info.get('SwapFree', 0)
            used = total - free
            return SwapInfo(used=used)
    except Exception:
        return SwapInfo()

def disk_usage(path: str) -> DiskInfo:
    try:
        usage = shutil.disk_usage(path)
        percent = (usage.used / usage.total) * 100.0 if usage.total > 0 else 0.0
        return DiskInfo(total=usage.total, used=usage.used, percent=percent)
    except Exception:
        return DiskInfo()

def net_io_counters() -> NetInfo:
    try:
        with open('/proc/net/dev', 'r') as f:
            lines = f.readlines()[2:]
            bytes_recv = 0
            bytes_sent = 0
            for line in lines:
                parts = line.split()
                if len(parts) >= 10:
                    bytes_recv += int(parts[1])
                    bytes_sent += int(parts[9])
            return NetInfo(bytes_sent=bytes_sent, bytes_recv=bytes_recv)
    except Exception:
        return NetInfo()

def cpu_percent(interval=None) -> float:
    # Reading CPU percent accurately without psutil requires two readings of /proc/stat
    # For a simple fallback, we return 0.0 if we can't reliably read it instantly.
    return 0.0

def get_process_stats(pid: int):
    # Returns (cpu_percent, memory_mb)
    try:
        # Memory
        mem_mb = 0.0
        try:
            with open(f'/proc/{pid}/statm', 'r') as f:
                parts = f.read().split()
                if len(parts) >= 2:
                    # parts[1] is resident set size in pages. 
                    # Android page size is usually 4096 bytes (4KB)
                    rss_pages = int(parts[1])
                    mem_mb = (rss_pages * 4096) / (1024 * 1024)
        except Exception:
            pass
            
        return (0.0, mem_mb)
    except Exception:
        return (0.0, 0.0)
