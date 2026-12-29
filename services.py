"""Check whether services like Plex or SSH are accepting connections."""

import json
import socket


def load_services(path):
    """Read the service list. Raises ValueError with a clear message if it's not usable."""
    with open(path, encoding="utf-8") as f:
        try:
            services = json.load(f)
        except json.JSONDecodeError as error:
            raise ValueError(f"{path} isn't valid JSON: {error}")

    if not isinstance(services, list):
        raise ValueError(f"{path} should hold a list of services")
    for service in services:
        if not isinstance(service, dict) or not {"name", "host", "port"} <= service.keys():
            raise ValueError(f"every service in {path} needs a name, host and port")
        port = service["port"]
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError(f"the port for {service['name']} should be a number from 1 to 65535")
    return services


def check_service(service, timeout=2):
    """Try to connect. An open port means something is listening, not that it's healthy."""
    address = f"{service['host']}:{service['port']}"
    try:
        with socket.create_connection((service["host"], service["port"]), timeout=timeout):
            status, detail = "OK", f"{address} is up"
    except OSError:
        status, detail = "CRITICAL", f"{address} is not responding"
    return {"name": service["name"], "status": status, "detail": detail}
