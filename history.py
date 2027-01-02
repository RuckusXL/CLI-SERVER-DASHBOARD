"""Save check results to a CSV file, so you can see what happened while you were away."""

import csv
import os
from datetime import datetime

COLUMNS = ["time", "check", "status", "detail"]


def log_checks(path, checks):
    """Add one row for every check. A new file gets a header row first."""
    is_new = not os.path.exists(path) or os.path.getsize(path) == 0
    time = datetime.now().isoformat(timespec="seconds")

    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(COLUMNS)
        for check in checks:
            writer.writerow([time, check["name"], check["status"], check["detail"]])
