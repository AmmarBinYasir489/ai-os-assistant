def format_system_data(results):
    lines = []

    cpu = results.get("cpu")
    if cpu:
        lines.append(f"CPU Usage : {cpu['cpu_percent']}%")

    ram = results.get("ram")
    if ram:
        lines.append(
            f"Memory    : {ram['used']:.1f} GB / {ram['total']:.1f} GB "
            f"({ram['percent']}%, {ram['available']:.1f} GB available)"
        )

    disk = results.get("disk")
    if disk:
        lines.append(
            f"Disk      : {disk['used']:.1f} GB / {disk['total']:.1f} GB "
            f"({disk['percent']}%, {disk['free']:.1f} GB free)"
        )

    processes = results.get("process")

    if processes:
        lines.append("")
        lines.append("Top Processes:")

        for process in processes:
            lines.append(
                f"- {process['name']} ({process['memory_mb']} MB RAM)"
            )

    return "\n".join(lines)
