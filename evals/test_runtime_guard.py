"""Offline controls for the local process guard; no model calls."""
import os
from pathlib import Path
import sys
import tempfile
import unittest

from runtime_guard import capture, repetition_warnings


def receipt(command, code=1, output="error"):
    return {"type": "item.completed", "item": {"type": "command_execution", "command": command,
            "exit_code": code, "aggregated_output": output}}


@unittest.skipUnless(os.name == "posix", "POSIX guard")
class ProcessTests(unittest.TestCase):
    def run_child(self, script, timeout=3, max_bytes=1024, prompt="hello"):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = capture([sys.executable, "-c", script], prompt, root, root, timeout, max_bytes)
            return result, (root / "events.jsonl").read_bytes(), (root / "stderr.log").read_bytes()

    def test_success_and_input(self):
        result, out, err = self.run_child("import sys; print(sys.stdin.read()); print('err', file=sys.stderr)")
        self.assertEqual(result[:2], (0, "exited"))
        self.assertEqual(out, b"hello\n")
        self.assertEqual(err, b"err\n")

    def test_nonzero(self):
        result, _, _ = self.run_child("raise SystemExit(7)")
        self.assertEqual(result[:2], (7, "process_error"))

    def test_timeout(self):
        result, _, _ = self.run_child("import time; time.sleep(10)", timeout=0.2)
        self.assertEqual(result[1], "timeout")
        self.assertLess(result[2], 5)

    def test_output_limit_both_streams(self):
        result, out, err = self.run_child("import os; os.write(1, b'x'*800); os.write(2, b'y'*800)")
        self.assertEqual(result[1], "output_limit")
        self.assertEqual(len(out) + len(err), 1024)

    def test_exact_limit(self):
        result, out, err = self.run_child("import os; os.write(1,b'x'*1024)")
        self.assertEqual(result[1], "exited")
        self.assertEqual(len(out) + len(err), 1024)

    def test_launch_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = capture([str(root / "missing")], "", root, root, 1)
            self.assertEqual(result[:2], (None, "launch_error"))

    def test_closed_streams_still_timeout(self):
        result, _, _ = self.run_child("import os,time; os.close(1); os.close(2); time.sleep(10)", timeout=0.2)
        self.assertEqual(result[1], "timeout")


class RepetitionTests(unittest.TestCase):
    def test_identical_failed_receipts(self):
        self.assertEqual(repetition_warnings([receipt("a"), receipt("a"), receipt("a")]),
                         [{"kind": "repeated_failed_command", "event_index": 1}])

    def test_distinct_progress(self):
        for events in ([receipt("a", 0), receipt("a", 0)], [receipt("a"), receipt("b")],
                       [receipt("a"), receipt("a", output="different")],
                       [receipt("a"), receipt("a", 0), receipt("a")]):
            self.assertEqual(repetition_warnings(events), [])

    def test_missing_receipt_not_proof(self):
        self.assertEqual(repetition_warnings([receipt("a"), {"type": "item.completed", "item": {}}, receipt("a")]), [])


if __name__ == "__main__":
    unittest.main()
