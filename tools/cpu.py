import psutil

def get_cpu_usage():
    return {
        "cpu_percent": round(psutil.cpu_percent(interval=1), 1)
    }