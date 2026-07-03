def format_system_data(results):
    lines = []

    cpu = results.get("cpu")
    if cpu:
        lines.append(f"CPU Usage : {cpu['cpu_percent']}%")

    ram = results.get("ram")
    if ram:
        lines.append(
            f"Memory    : {ram['used_gb']} GB / {ram['total_gb']} GB ({ram['percent']}%)"
        )

    disk = results.get("disk")
    if disk:
        lines.append(
            f"Disk      : {disk['used_gb']} GB / {disk['total_gb']} GB ({disk['percent']}%)"
        )

    processes = results.get("process")

    if processes:
        lines.append("")
        lines.append("Top Processes:")

        for process in processes:
            lines.append(
                f"- {process['name']} ({process['memory_mb']} MB)"
            )

    return "\n".join(lines)