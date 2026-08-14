from fastapi import APIRouter, Depends
import app.services.system_stats as psutil
from app.api.deps import get_current_user
import os
import platform

router = APIRouter()

@router.get("/stats")
def get_system_stats(current_user = Depends(get_current_user)):
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    disk = psutil.disk_usage('/')
    net = psutil.net_io_counters()
    
    return {
        "cpu_percent": psutil.cpu_percent(interval=None),
        "ram_total": mem.total,
        "ram_used": mem.used,
        "ram_percent": mem.percent,
        "swap_used": swap.used,
        "disk_total": disk.total,
        "disk_used": disk.used,
        "disk_percent": disk.percent,
        "net_upload": net.bytes_sent,
        "net_download": net.bytes_recv,
        "os": platform.system(),
        "arch": platform.machine()
    }
