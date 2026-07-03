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
        lines.append(
            f"Disk I/O  : {disk.get('read_mb_s', 0)} MB/s read, "
            f"{disk.get('write_mb_s', 0)} MB/s write"
        )

    processes = results.get("process")

    if processes:
        lines.append("")
        lines.append("Top Processes:")

        for process in processes:
            lines.append(
                f"- {process['name']} "
                f"(PID {process.get('pid', 'n/a')}, "
                f"{process['memory_mb']} MB RAM, "
                f"{process.get('cpu_percent', 0)}% CPU)"
            )

    logs = results.get("logs")
    if logs:
        lines.append("")
        lines.append("Recent Logs:")
        for event in logs:
            lines.append(
                f"- [{event['log']}] {event['level']} {event['event_id']} "
                f"from {event['provider']} at {event['time']}: {event['message']}"
            )

    return "\n".join(lines)


def format_diagnosis(diagnosis):
    if not diagnosis:
        return "No diagnosis available."

    lines = [
        f"Verdict    : {diagnosis['verdict']}",
        f"Confidence : {diagnosis['confidence']}%",
        "",
        "Bottleneck Ranking:",
    ]

    for item in diagnosis["bottlenecks"]:
        lines.append(
            f"- {item['name']}: {item['score']}/100 ({item['severity']}) - {item['reason']}"
        )

    if diagnosis["process_insights"]:
        lines.append("")
        lines.append("Process Insights:")
        for insight in diagnosis["process_insights"]:
            lines.append(f"- {insight}")

    return "\n".join(lines)
