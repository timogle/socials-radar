import concurrent.futures
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ENTRY = Path(__file__).resolve().parents[1] / "scripts" / "todo.py"


class TodoCliTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.database = Path(directory) / "tasks.sqlite"

    def command(self, *args):
        return subprocess.run(
            [sys.executable, str(ENTRY), "--db", str(self.database), *args],
            text=True, capture_output=True, timeout=15,
        )

    def todo(self, *args):
        result = self.command(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_lifecycle_uses_the_same_database_across_invocations(self):
        task = self.todo("add", "Check signal", "--project", "Radar", "--notes", "Evidence link")
        identifier = str(task["id"])
        self.assertEqual(task["priority"], "normal")
        self.assertEqual(self.todo("list", "--project", "Radar"), [task])
        self.assertEqual(self.todo("list", "--project", "Other"), [])
        edited = self.todo("edit", identifier, "--priority", "high", "--title", "Check evidence")
        self.assertEqual(edited["notes"], "Evidence link")
        self.assertEqual(edited["priority"], "high")
        self.assertEqual(edited["title"], "Check evidence")
        self.assertTrue(self.todo("done", identifier)["done"])
        self.assertEqual(self.todo("list"), [])
        self.assertTrue(self.todo("list", "--all")[0]["done"])
        self.assertFalse(self.todo("undo", identifier)["done"])

    def test_request_key_is_idempotent_during_concurrent_adds_and_after_edit(self):
        request = ("add", "Research release", "--request-id", "signal-123")
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as workers:
            first, second = workers.map(lambda _: self.todo(*request), range(2))
        self.assertEqual(first, second)
        edited = self.todo("edit", str(first["id"]), "--title", "Edited title")
        self.assertEqual(self.todo(*request), edited)
        self.assertNotEqual(self.command("add", "Other task", "--request-id", "signal-123").returncode, 0)
        self.assertEqual(self.todo("list"), [edited])

    def test_invalid_input_reports_failure_without_json(self):
        for args in (("done", "999"), ("add", " "), ("undo", "0"), ("edit", "1")):
            with self.subTest(args=args):
                result = self.command(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertTrue(result.stderr)
