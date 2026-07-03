from tools.cpu import get_cpu_usage
from tools.ram import get_memory
from tools.disk import get_disk_usage
from tools.logs import get_recent_logs
from tools.process import get_top_processes

TOOLS = {
    "cpu": get_cpu_usage,
    "ram": get_memory,
    "disk": get_disk_usage,
    "process": get_top_processes,
    "logs": get_recent_logs,
}
