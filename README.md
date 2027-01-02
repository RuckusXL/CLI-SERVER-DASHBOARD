# CLI Server Dashboard

[![Tests](https://github.com/RuckusXL/CLI-SERVER-DASHBOARD/actions/workflows/tests.yml/badge.svg)](https://github.com/RuckusXL/CLI-SERVER-DASHBOARD/actions/workflows/tests.yml)

A command-line dashboard that shows the health of a Windows or Linux computer, and whether its services are accepting connections.

## What it shows

- CPU, memory and disk use, each marked OK, WARNING or CRITICAL
- Uptime
- Whether services like Plex or SSH are up
- One overall status, taken from the worst result

## Try it

You need Python 3.11 or newer.

```bash
git clone https://github.com/RuckusXL/CLI-SERVER-DASHBOARD.git
cd CLI-SERVER-DASHBOARD
python -m pip install -r requirements.txt
python dashboard.py
```

On Windows, use `py` instead of `python` if `python` isn't found.

Example output:

```
========== SERVER DASHBOARD ==========
Host:   media-server (Linux)
Time:   2026-12-28 20:15:04
Uptime: 12d 4h 31m

[OK]        CPU     14% used (8 cores)
[OK]        Memory  52% used, 7.6 GB free
[WARNING]   Disk /  84% used, 36.5 GB free
[OK]        Plex    127.0.0.1:32400 is up

Overall: WARNING
```

## Options

| Option | What it does |
| --- | --- |
| `--watch 5` | Refreshes every 5 seconds until you press Ctrl+C, and lists the last 5 status changes |
| `--services services.json` | Also checks the services in that file |
| `--log history.csv` | Adds every result to a CSV file you can open in Excel. The file keeps growing |

## Checking services

Copy `services.example.json` to `services.json` and list your own:

```json
[
    {"name": "Plex", "host": "127.0.0.1", "port": 32400}
]
```

`services.json` is ignored by Git, so your private addresses aren't committed. Only check computers you're allowed to monitor.

## Warning levels

| Check | WARNING | CRITICAL |
| --- | --- | --- |
| CPU | 80% | 95% |
| Memory | 80% | 95% |
| Disk | 80% | 90% |
| Service | - | Not responding |

## Exit codes

Without `--watch`, the exit code tells other tools the result, using the same numbers as Nagios plugins. That lets a scheduled job react when something is wrong.

| Code | Meaning |
| --- | --- |
| 0 | OK |
| 1 | WARNING |
| 2 | CRITICAL |
| 3 | The service list couldn't be used |

## Limits

- An open port shows that something is listening, not that the service is healthy.
- It checks CPU, memory and disk on the computer it runs on, not on remote ones.

## Tests

```bash
python -m unittest
```

GitHub also runs them on Linux and Windows after every push to `main`.

## Where it started

`mockServerDashboard.py` is my first version, a menu that showed made-up numbers for a pretend media server.
