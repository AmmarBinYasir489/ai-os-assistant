def _severity(score):
    if score >= 90:
        return "critical"
    if score >= 75:
        return "high"
    if score >= 55:
        return "moderate"
    return "normal"


def _clamp(value, low=0, high=100):
    return max(low, min(high, value))


def _bottleneck(name, score, reason):
    score = int(round(_clamp(score)))
    return {
        "name": name,
        "score": score,
        "severity": _severity(score),
        "reason": reason,
    }


def _memory_score(ram):
    percent = ram["percent"]
    available_gb = ram.get("available", 0)

    score = percent
    if available_gb < 1:
        score += 15
    elif available_gb < 2:
        score += 8

    return _bottleneck(
        "RAM",
        score,
        f"{percent}% used with {available_gb:.1f} GB available.",
    )


def _cpu_score(cpu):
    percent = cpu["cpu_percent"]
    score = percent

    return _bottleneck(
        "CPU",
        score,
        f"Current CPU load is {percent}%.",
    )


def _disk_score(disk):
    percent = disk["percent"]
    free_gb = disk.get("free", 0)
    score = percent

    if free_gb < 10:
        score += 20
    elif free_gb < 25:
        score += 10

    return _bottleneck(
        "Disk Space",
        score,
        f"{percent}% used with {free_gb:.1f} GB free.",
    )


def _disk_io_score(disk):
    read_mb_s = disk.get("read_mb_s", 0)
    write_mb_s = disk.get("write_mb_s", 0)
    total_io = read_mb_s + write_mb_s
    score = min(total_io * 2, 100)

    return _bottleneck(
        "Disk Activity",
        score,
        f"{read_mb_s} MB/s read and {write_mb_s} MB/s write.",
    )


def _process_insights(results):
    processes = results.get("process", [])
    ram = results.get("ram")

    if not processes:
        return []

    insights = []
    by_memory = sorted(processes, key=lambda item: item["memory_mb"], reverse=True)
    by_cpu = sorted(processes, key=lambda item: item.get("cpu_percent", 0), reverse=True)

    top_memory = by_memory[0]
    insights.append(
        f"Top memory process is {top_memory['name']} using "
        f"{top_memory['memory_mb']} MB RAM."
    )

    if ram:
        total_mb = ram["total"] * 1024
        share = (top_memory["memory_mb"] / total_mb) * 100
        insights.append(
            f"{top_memory['name']} alone is using about {share:.1f}% of total RAM."
        )

    top_cpu = by_cpu[0]
    if top_cpu.get("cpu_percent", 0) > 5:
        insights.append(
            f"Most active CPU process is {top_cpu['name']} at "
            f"{top_cpu['cpu_percent']}% CPU."
        )

    heavy_memory = [
        process for process in by_memory
        if process["memory_mb"] >= 500
    ]
    if len(heavy_memory) > 1:
        names = ", ".join(process["name"] for process in heavy_memory[:3])
        insights.append(
            f"Multiple high-memory processes are present: {names}."
        )

    return insights


def _process_role(name):
    normalized = (name or "").lower()

    known_roles = {
        "llama-server.exe": "local AI model server; high RAM use is expected while a model is loaded",
        "memcompression": "Windows memory compression; usually appears when RAM pressure is present",
        "msmpeng.exe": "Microsoft Defender antivirus scanner; can cause CPU or disk spikes while scanning",
        "chrome.exe": "Google Chrome browser process; multiple tabs and extensions can add up quickly",
        "code.exe": "Visual Studio Code process; projects, extensions, and language servers can use extra memory",
        "codex.exe": "Codex desktop app process",
        "explorer.exe": "Windows shell and file explorer process",
    }

    return known_roles.get(normalized)


def _process_roles(processes):
    roles = []
    seen = set()

    for process in processes:
        name = process["name"]
        normalized = name.lower()
        if normalized in seen:
            continue

        role = _process_role(name)
        if role:
            roles.append(f"{name}: {role}.")
            seen.add(normalized)

    return roles[:4]


def _log_insights(results):
    logs = results.get("logs", [])
    if not logs:
        return []

    errors = [
        event for event in logs
        if event.get("level", "").lower() == "error"
    ]
    warnings = [
        event for event in logs
        if event.get("level", "").lower() == "warning"
    ]

    insights = [
        f"Recent logs include {len(errors)} errors and {len(warnings)} warnings."
    ]

    for event in logs[:3]:
        insights.append(
            f"{event['log']} {event['level']} {event['event_id']} from "
            f"{event['provider']}: {event['message']}"
        )

    return insights


def analyze(results):
    if not results:
        return {
            "verdict": "No live metrics were collected.",
            "confidence": 0,
            "bottlenecks": [],
            "process_insights": [],
            "observations": ["No live system metrics were collected."],
        }

    bottlenecks = []

    if results.get("cpu"):
        bottlenecks.append(_cpu_score(results["cpu"]))
    if results.get("ram"):
        bottlenecks.append(_memory_score(results["ram"]))
    if results.get("disk"):
        bottlenecks.append(_disk_score(results["disk"]))
        bottlenecks.append(_disk_io_score(results["disk"]))

    bottlenecks.sort(key=lambda item: item["score"], reverse=True)

    top_score = bottlenecks[0]["score"] if bottlenecks else 0
    available_signals = len(bottlenecks)
    confidence = _clamp(35 + (available_signals * 8) + (top_score * 0.2), high=92)

    if top_score >= 80:
        verdict = "Likely real slowness detected."
    elif top_score >= 60:
        verdict = "Possible slowness detected."
    else:
        verdict = "No strong system-wide slowness detected from current metrics."

    process_insights = _process_insights(results)
    process_insights.extend(_process_roles(results.get("process", [])))
    process_insights.extend(_log_insights(results))
    observations = [
        f"Top bottleneck is {bottlenecks[0]['name']} "
        f"with score {bottlenecks[0]['score']}/100."
    ] if bottlenecks else []
    observations.extend(process_insights)

    return {
        "verdict": verdict,
        "confidence": int(round(confidence)),
        "bottlenecks": bottlenecks,
        "process_insights": process_insights,
        "observations": observations,
    }
