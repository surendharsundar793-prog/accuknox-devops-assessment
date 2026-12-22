import psutil
from datetime import datetime

CPU_THRESHOLD = 80
MEMORY_THRESHOLD = 80
DISK_THRESHOLD = 85
PROCESS_THRESHOLD = 100


def check_health():
    cpu = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent

    processes = sum(
        1 for process in psutil.process_iter(['status'])
        if process.info['status'] == psutil.STATUS_RUNNING
    )

    print("\n===== SYSTEM HEALTH REPORT =====")
    print("Time:", datetime.now())
    print(f"CPU Usage: {cpu}%")
    print(f"Memory Usage: {memory}%")
    print(f"Disk Usage: {disk}%")
    print(f"Running Processes: {processes}")

    alerts = []

    if cpu > CPU_THRESHOLD:
        alerts.append("High CPU usage")

    if memory > MEMORY_THRESHOLD:
        alerts.append("High memory usage")

    if disk > DISK_THRESHOLD:
        alerts.append("High disk usage")

    if processes > PROCESS_THRESHOLD:
        alerts.append("Too many running processes")

    if alerts:
        for alert in alerts:
            print(f"ALERT: {alert}")
    else:
        print("STATUS: System is healthy")

    print("===============================\n")

    return 1 if alerts else 0


if __name__ == "__main__":
    raise SystemExit(check_health())
