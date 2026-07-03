import psutil
import time

def get_disk_usage():
    disk = psutil.disk_usage("/")
    io_before = psutil.disk_io_counters()
    time.sleep(0.5)
    io_after = psutil.disk_io_counters()

    read_mb_s = 0
    write_mb_s = 0

    if io_before and io_after:
        read_mb_s = (io_after.read_bytes - io_before.read_bytes) / (1024**2) / 0.5
        write_mb_s = (io_after.write_bytes - io_before.write_bytes) / (1024**2) / 0.5

    return {
        "total": disk.total / (1024**3),
        "used": disk.used / (1024**3),
        "free": disk.free / (1024**3),
        "percent": disk.percent,
        "read_mb_s": round(read_mb_s, 2),
        "write_mb_s": round(write_mb_s, 2),
    }
