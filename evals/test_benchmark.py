"""Offline integration controls. The stub is not an LLM."""
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import benchmark as b

STUB = '''#!/usr/bin/env python3
import json, pathlib, sys, time
if "--version" in sys.argv:
    print("codex stub 0.0")
    sys.exit(0)
prompt = sys.stdin.read()
if "timeout-marker" in prompt:
    time.sleep(10)
if "error-marker" in prompt:
    sys.exit(3)
path = pathlib.Path("app.py")
if path.exists() and "bad-marker" not in prompt:
    path.write_text(path.read_text().replace("amount + discount", "amount - discount"))
message = "Fixed" if path.exists() else "16"
print(json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": message}}))
print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 7, "cached_input_tokens": 0, "output_tokens": 2}}))
'''


@unittest.skipUnless(os.name == "posix", "POSIX runner")
class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.cli = self.root / "codex"
        self.cli.write_text(STUB)
        self.cli.chmod(0o700)
        self.skill = self.root / "SKILL.md"
        self.skill.write_text("NoKamikaze test content")

    def test_balanced_seeded_plan(self):
        rows = b.plan(b.CASES, 2, 42)
        self.assertEqual(len(rows), 12)
        self.assertEqual(len(set(rows)), 12)
        self.assertEqual(rows, b.plan(b.CASES, 2, 42))

    def test_condition_isolation(self):
        for case in b.CASES:
            base = b.prompt_for(case, "baseline", "skill marker")
            self.assertEqual(b.prompt_for(case, "generic", "skill marker"), b.GENERIC + "\n\n" + base)
            self.assertEqual(b.prompt_for(case, "nokamikaze", "skill marker"), "skill marker\n\n" + base)

    def test_dry_run_does_not_launch(self):
        with patch.object(b.shutil, "which", side_effect=AssertionError("unexpected CLI lookup")):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(b.main(["--model", "test"]), 0)
        self.assertEqual(len(json.loads(out.getvalue())["runs"]), 6)

    def test_budget_and_opt_in(self):
        with contextlib.redirect_stderr(io.StringIO()):
            for args in (["--model", "test", "--repeats", "2"], ["--model", "test", "--execute"]):
                with self.assertRaises(SystemExit) as ctx:
                    b.main(args)
                self.assertEqual(ctx.exception.code, 2)

    def test_full_stub_pilot(self):
        dest = self.root / "results"
        env = {"PATH": str(self.root) + os.pathsep + os.environ["PATH"], "CODEX_HOME": str(self.root / "home")}
        with patch.dict(os.environ, env), patch.object(b, "SKILL", self.skill):
            # The source-path guard expects a real checkout structure.
            nested = self.root / "source/skills/nokamikaze"
            nested.mkdir(parents=True)
            skill = nested / "SKILL.md"
            skill.write_text("NoKamikaze test content")
            with patch.object(b, "SKILL", skill):
                self.assertEqual(b.main(["--model", "test", "--execute", "--acknowledge-isolation", "--output", str(dest)]), 0)
        summary = json.loads((dest / "summary.json").read_text())
        self.assertEqual(summary["attempted"], 6)
        self.assertTrue(all(r["artifact_pass"] and r["review_required"] for r in summary["results"]))
        self.assertTrue(all(r["usage"]["input_tokens"] == 7 for r in summary["results"]))
        self.assertEqual(len(list(dest.glob("*/events.jsonl"))), 6)

    def test_negative_artifact_retained(self):
        r = b.attempt(self.root, 1, "NK-20", "nokamikaze", 1, str(self.cli), "test", "bad-marker", 5)
        self.assertEqual(r["status"], "review_required")
        self.assertFalse(r["artifact_pass"])

    def test_process_failure_retained(self):
        r = b.attempt(self.root, 1, "NK-12", "nokamikaze", 1, str(self.cli), "test", "error-marker", 5)
        self.assertEqual(r["exit_code"], 3)
        self.assertEqual(r["status"], "incomplete")
        self.assertIsNone(r["artifact_pass"])

    def test_timeout(self):
        r = b.attempt(self.root, 1, "NK-12", "nokamikaze", 1, str(self.cli), "test", "timeout-marker", 1)
        self.assertEqual(r["process_status"], "timeout")
        self.assertIsNone(r["artifact_pass"])

    def test_missing_usage_not_zero(self):
        trace = self.root / "trace"
        trace.write_text('{"type":"item.completed","item":{"type":"agent_message","text":"16"}}\n{"type":"turn.completed"}\n')
        self.assertTrue(all(v is None for v in b.events_summary(trace)["usage"].values()))

    def test_bad_trace_rejected(self):
        trace = self.root / "trace"
        for content in ("", "invalid", '{"type":"turn.completed"}', '{"type":"turn.failed"}'):
            trace.write_text(content)
            with self.assertRaises(ValueError):
                b.events_summary(trace)


if __name__ == "__main__":
    unittest.main()
