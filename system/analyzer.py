def analyze(results):
    observations = []

    if not results:
        return ["No live system metrics were collected."]

    cpu = results.get("cpu")
    if cpu:
        usage = cpu["cpu_percent"]

        if usage > 90:
            observations.append("CPU usage is critically high.")
        elif usage > 70:
            observations.append("CPU usage is elevated.")
        else:
            observations.append("CPU usage is normal.")

    ram = results.get("ram")
    if ram:
        usage = ram["percent"]

        if usage > 90:
            observations.append("Memory pressure is critical.")
        elif usage > 80:
            observations.append("Memory usage is high.")
        else:
            observations.append("Memory usage is normal.")

    disk = results.get("disk")
    if disk:
        if disk["percent"] > 90:
            observations.append("Disk is almost full.")
        else:
            observations.append("Disk space is healthy.")

    processes = results.get("process", [])

    if processes:
        biggest = processes[0]
        observations.append(
            f"Largest memory consumer is {biggest['name']} ({biggest['memory_mb']} MB)."
        )

    return observations
