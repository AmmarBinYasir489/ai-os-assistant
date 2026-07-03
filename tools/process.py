import psutil
import time


def get_top_processes(limit=8):
    processes = []
    cpu_count = psutil.cpu_count(logical=True) or 1

    candidates = []
    for p in psutil.process_iter(['pid', 'name', 'memory_info', 'status', 'num_threads']):
        try:
            p.cpu_percent(interval=None)
            candidates.append(p)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    time.sleep(0.2)

    for p in candidates:
        try:
            info = p.as_dict(attrs=['pid', 'name', 'memory_info', 'status', 'num_threads'])
            mem = p.info['memory_info'].rss / (1024**2)
            raw_cpu = p.cpu_percent(interval=None)
            cpu = raw_cpu / cpu_count
            processes.append({
                "pid": info["pid"],
                "name": info["name"] or "Unknown",
                "memory_mb": round(mem, 2),
                "cpu_percent": round(cpu, 1),
                "status": info.get("status"),
                "threads": info.get("num_threads"),
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    by_memory = sorted(processes, key=lambda x: x["memory_mb"], reverse=True)
    by_cpu = sorted(processes, key=lambda x: x["cpu_percent"], reverse=True)

    selected = {}
    for process in by_memory[:limit]:
        selected[process["pid"]] = process
    for process in by_cpu[:limit]:
        selected[process["pid"]] = process

    processes = sorted(
        selected.values(),
        key=lambda x: (x["memory_mb"], x["cpu_percent"]),
        reverse=True,
    )

    return processes[:limit]
