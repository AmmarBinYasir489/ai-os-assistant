import psutil

def get_disk_usage():
    disk = psutil.disk_usage("/")

    return {
        "total_gb": round(disk.total / (1024**3), 1),
        "used_gb": round(disk.used / (1024**3), 1),
        "free_gb": round(disk.free / (1024**3), 1),
        "percent": round(disk.percent, 1)
    }