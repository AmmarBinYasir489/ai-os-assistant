import psutil

def get_top_processes(limit=5):
    processes = []

    for p in psutil.process_iter(['name', 'memory_info']):
        try:
            mem = p.info['memory_info'].rss / (1024**2)
            processes.append({
                "name": p.info['name'],
                "memory_mb": round(mem, 2)
            })
        except:
            continue

    processes.sort(key=lambda x: x["memory_mb"], reverse=True)

    return processes[:limit]