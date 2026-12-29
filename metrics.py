"""Read real CPU, memory, disk and uptime numbers from this computer."""

import time

import psutil

# Percent used that counts as a warning or as critical
LIMITS = {
    "cpu": (80, 95),
    "memory": (80, 95),
    "disk": (80, 90),
}


def get_status(kind, percent):
    warning, critical = LIMITS[kind]
    if percent >= critical:
        return "CRITICAL"
    if percent >= warning:
        return "WARNING"
    return "OK"


def to_gb(size):
    return size / 1024 ** 3


def get_cpu():
    # Measure for one second, because an instant reading jumps around too much
    percent = psutil.cpu_percent(interval=1)
    return {"name": "CPU", "status": get_status("cpu", percent),
            "detail": f"{percent:.0f}% used ({psutil.cpu_count()} cores)"}


def get_memory():
    memory = psutil.virtual_memory()
    return {"name": "Memory", "status": get_status("memory", memory.percent),
            "detail": f"{memory.percent:.0f}% used, {to_gb(memory.available):.1f} GB free"}


def get_disks():
    disks = []
    seen = set()
    for partition in psutil.disk_partitions():
        # Snap packages are read-only and always look 100% full, so leave them out
        if partition.fstype == "squashfs" or partition.device in seen:
            continue
        try:
            usage = psutil.disk_usage(partition.mountpoint)
        except OSError:
            continue  # For example, an empty DVD drive or a card reader
        seen.add(partition.device)
        disks.append({"name": f"Disk {partition.mountpoint}", "status": get_status("disk", usage.percent),
                      "detail": f"{usage.percent:.0f}% used, {to_gb(usage.free):.1f} GB free"})
    return disks


def format_uptime(seconds):
    minutes = int(seconds // 60)
    days, minutes = divmod(minutes, 24 * 60)
    hours, minutes = divmod(minutes, 60)
    return f"{days}d {hours}h {minutes}m"


def get_uptime():
    return format_uptime(time.time() - psutil.boot_time())
