import psutil

def get_cpu_usage():
    return {
        "cpu_percent": psutil.cpu_percent(interval=1)
    }