import psutil

def get_disk_usage():
    disk = psutil.disk_usage("/")

    return {
        "total": disk.total / (1024**3),
        "used": disk.used / (1024**3),
        "free": disk.free / (1024**3),
        "percent": disk.percent
    }