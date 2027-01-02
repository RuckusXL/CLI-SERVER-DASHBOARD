"""A command-line dashboard that shows the health of this computer and its services."""

import argparse
import os
import platform
import sys
import time
from datetime import datetime

from history import log_checks
from metrics import get_cpu, get_disks, get_memory, get_uptime
from services import check_service, load_services

# Monitoring tools like Nagios use these exit codes
EXIT_CODES = {"OK": 0, "WARNING": 1, "CRITICAL": 2}
EXIT_UNKNOWN = 3


def run_checks(services):
    checks = [get_cpu(), get_memory()] + get_disks()
    return checks + [check_service(service) for service in services]


def get_overall(checks):
    """The overall status is the worst single status."""
    return max((check["status"] for check in checks), key=EXIT_CODES.get)


def find_changes(previous, checks):
    """Describe every check whose status is different from last time."""
    changes = []
    for check in checks:
        before = previous.get(check["name"])
        if before and before != check["status"]:
            changes.append(f"{check['name']}: {before} -> {check['status']}")
    return changes


def show(checks):
    print("========== SERVER DASHBOARD ==========")
    print(f"Host:   {platform.node()} ({platform.system()})")
    print(f"Time:   {datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"Uptime: {get_uptime()}\n")

    width = max(len(check["name"]) for check in checks) + 2
    for check in checks:
        print(f"{'[' + check['status'] + ']':<12}{check['name']:<{width}}{check['detail']}")

    print(f"\nOverall: {get_overall(checks)}")


def save(path, checks):
    """Log the results if asked to. A log problem shouldn't stop the monitoring."""
    if path is None:
        return
    try:
        log_checks(path, checks)
    except OSError as error:
        print(f"Couldn't write the log: {error}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="Show the health of this computer and its services.")
    parser.add_argument("--services", metavar="FILE", help="JSON list of services to check")
    parser.add_argument("--watch", metavar="SECONDS", type=int, help="refresh every this many seconds until you press Ctrl+C")
    parser.add_argument("--log", metavar="FILE", help="add the results to a CSV file")
    args = parser.parse_args()

    try:
        services = load_services(args.services) if args.services else []
    except (OSError, ValueError) as error:
        print(f"Can't use the service list: {error}", file=sys.stderr)
        return EXIT_UNKNOWN

    if args.watch is None:
        checks = run_checks(services)
        show(checks)
        save(args.log, checks)
        return EXIT_CODES[get_overall(checks)]

    os.system("")  # Lets older Windows terminals understand the clear-screen code below
    previous = {}
    recent = []
    try:
        while True:
            checks = run_checks(services)
            print("\033[2J\033[H", end="")
            show(checks)
            save(args.log, checks)

            # Keep the latest changes on screen, because each refresh clears it
            now = f"{datetime.now():%H:%M:%S}"
            recent = (recent + [f"{now}  {change}" for change in find_changes(previous, checks)])[-5:]
            previous = {check["name"]: check["status"] for check in checks}
            if recent:
                print("\nRecent changes:")
                for line in recent:
                    print(f"  {line}")

            print("\nPress Ctrl+C to stop", flush=True)
            time.sleep(max(args.watch, 1))
    except KeyboardInterrupt:
        print("\nStopped")
        return 0


if __name__ == "__main__":
    sys.exit(main())
