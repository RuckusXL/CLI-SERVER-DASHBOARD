import csv
import os
import socket
import tempfile
import unittest

from dashboard import find_changes, get_overall
from history import log_checks
from metrics import format_uptime, get_cpu, get_memory, get_status
from services import check_service, load_services


class MetricTests(unittest.TestCase):
    def test_status_limits(self):
        expected = {79.9: "OK", 80: "WARNING", 89.9: "WARNING", 90: "CRITICAL"}
        for percent, status in expected.items():
            self.assertEqual(get_status("disk", percent), status, percent)

    def test_uptime_format(self):
        self.assertEqual(format_uptime(2 * 86400 + 3 * 3600 + 4 * 60 + 5), "2d 3h 4m")

    def test_real_readings_have_a_status(self):
        for check in (get_cpu(), get_memory()):
            self.assertIn(check["status"], ("OK", "WARNING", "CRITICAL"))


class OverallTests(unittest.TestCase):
    def test_worst_status_wins(self):
        checks = [{"status": s} for s in ("OK", "CRITICAL", "WARNING")]
        self.assertEqual(get_overall(checks), "CRITICAL")


class ChangeTests(unittest.TestCase):
    def test_only_changed_statuses_are_reported(self):
        previous = {"Plex": "OK", "CPU": "OK"}
        checks = [{"name": "Plex", "status": "CRITICAL"}, {"name": "CPU", "status": "OK"},
                  {"name": "New drive", "status": "WARNING"}]
        self.assertEqual(find_changes(previous, checks), ["Plex: OK -> CRITICAL"])


class HistoryTests(unittest.TestCase):
    def test_rows_are_added_under_one_header(self):
        checks = [{"name": "CPU", "status": "OK", "detail": "5% used, 2 cores"}]
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "history.csv")
            log_checks(path, checks)
            log_checks(path, checks)
            with open(path, newline="") as f:
                rows = list(csv.reader(f))
        self.assertEqual(rows[0], ["time", "check", "status", "detail"])
        self.assertEqual([row[1:] for row in rows[1:]], [["CPU", "OK", "5% used, 2 cores"]] * 2)


class ServiceTests(unittest.TestCase):
    def test_listening_service_is_ok_and_closed_one_is_critical(self):
        with socket.create_server(("127.0.0.1", 0)) as server:
            service = {"name": "Test", "host": "127.0.0.1", "port": server.getsockname()[1]}
            self.assertEqual(check_service(service)["status"], "OK")
        self.assertEqual(check_service(service)["status"], "CRITICAL")

    def load(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "services.json")
            with open(path, "w") as f:
                f.write(text)
            return load_services(path)

    def test_bad_service_lists_are_rejected(self):
        for text in ("not json", "{}", '[{"name": "x"}]', '[{"name": "x", "host": "y", "port": 70000}]'):
            with self.assertRaises(ValueError, msg=text):
                self.load(text)

    def test_example_list_is_valid(self):
        folder = os.path.dirname(os.path.abspath(__file__))
        self.assertEqual(len(load_services(os.path.join(folder, "services.example.json"))), 3)


if __name__ == "__main__":
    unittest.main()
