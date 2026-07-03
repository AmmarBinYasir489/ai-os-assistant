import psutil

def get_memory():
    mem = psutil.virtual_memory()

    return {
        "total": mem.total / (1024**3),
        "used": mem.used / (1024**3),
        "available": mem.available / (1024**3),
        "percent": mem.percent
    }