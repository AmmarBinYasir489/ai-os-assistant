import subprocess


def _run_powershell(command):
    completed = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            command,
        ],
        capture_output=True,
        text=True,
        timeout=8,
    )

    if completed.returncode != 0:
        return []

    return [
        line.strip()
        for line in completed.stdout.splitlines()
        if line.strip()
    ]


def _read_log(log_name, limit):
    command = (
        f"Get-WinEvent -FilterHashtable @{{LogName='{log_name}'; Level=2,3}} "
        f"-MaxEvents {limit} | "
        "Select-Object TimeCreated, ProviderName, Id, LevelDisplayName, Message | "
        "ForEach-Object { "
        "\"{0}|{1}|{2}|{3}|{4}\" -f "
        "$_.TimeCreated, $_.ProviderName, $_.Id, $_.LevelDisplayName, "
        "($_.Message -replace \"`r|`n\", \" \") "
        "}"
    )
    rows = _run_powershell(command)
    events = []

    for row in rows:
        parts = row.split("|", 4)
        if len(parts) != 5:
            continue

        time_created, provider, event_id, level, message = parts
        events.append({
            "log": log_name,
            "time": time_created,
            "provider": provider,
            "event_id": event_id,
            "level": level,
            "message": message[:220],
        })

    return events


def get_recent_logs(limit=5):
    events = []

    for log_name in ["System", "Application"]:
        events.extend(_read_log(log_name, limit))

    return events[:limit * 2]
