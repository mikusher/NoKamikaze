"""Adapter controls based on documented stream event shapes, not live agents."""
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import benchmark
import providers


def claude(text="16", error=False):
    return [{"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}},
            {"type": "result", "subtype": "success", "is_error": error, "result": text,
             "usage": {"input_tokens": 7, "output_tokens": 2, "cache_read_input_tokens": 0}}]


def gemini(text="16", status="success"):
    return [{"type": "init", "model": "synthetic"},
            {"type": "message", "role": "assistant", "content": text[:1], "delta": True},
            {"type": "message", "role": "assistant", "content": text[1:], "delta": True},
            {"type": "result", "status": status, "stats": {"input_tokens": 7, "output_tokens": 2, "tool_calls": 0}}]


class AdapterTests(unittest.TestCase):
    def test_commands_do_not_bypass_permissions(self):
        for provider in providers.PROVIDERS:
            for writable in (True, False):
                cmd = providers.command(provider, provider, "model", writable)
                self.assertNotIn("--dangerously-skip-permissions", cmd)
                self.assertNotIn("--yolo", cmd)
                self.assertNotIn("bypassPermissions", cmd)
                self.assertIn("model", cmd)
        self.assertIn("read-only", providers.command("codex", "codex", "m", False))
        self.assertIn("--restricted", providers.command("claude", "claude", "m", False))
        self.assertIn("plan", providers.command("gemini", "gemini", "m", False))

    def test_claude_success_and_tools(self):
        events = claude()
        events[0]["message"]["content"] += [{"type": "tool_use", "id": "one"}, {"type": "tool_use", "id": "one"}]
        result = providers.claude_summary(events)
        self.assertEqual(result["last_message"], "16")
        self.assertEqual(result["observed_tool_items"], 1)
        self.assertEqual(result["usage"]["cached_input_tokens"], 0)

    def test_claude_failed_and_malformed(self):
        for events in ([], claude(error=True), [{"type": "result", "subtype": "success", "is_error": False}]):
            with self.subTest(events=events), self.assertRaises(ValueError):
                providers.claude_summary(events)

    def test_gemini_chunks_and_missing_usage(self):
        result = providers.gemini_summary(gemini())
        self.assertEqual(result["last_message"], "16")
        self.assertEqual(result["observed_tool_items"], 0)
        self.assertIsNone(result["usage"]["cached_input_tokens"])

    def test_gemini_tool_boundary_and_reported_count(self):
        events = gemini()
        events[1:1] = [{"type": "message", "role": "assistant", "content": "working"},
                       {"type": "tool_use", "tool_name": "read_file"},
                       {"type": "tool_result", "status": "success"}]
        events[-1]["stats"]["tool_calls"] = 3
        result = providers.gemini_summary(events)
        self.assertEqual(result["last_message"], "16")
        self.assertEqual(result["observed_tool_items"], 3)

    def test_gemini_failure_rejected(self):
        for events in ([], gemini(status="error"), gemini() + [{"type": "error"}]):
            with self.subTest(events=events), self.assertRaises(ValueError):
                providers.gemini_summary(events)

    def test_strict_json_ambiguous_input(self):
        for raw in ('{"x":1,"x":2}', '{"x":1e309}', '{"x":NaN}'):
            with self.assertRaises(ValueError):
                providers.strict_json(raw)

    def test_codex_tool_start_is_observed(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            events = [{"type": "item.started", "item": {"id": "t1", "type": "command_execution"}},
                      {"type": "item.completed", "item": {"id": "m1", "type": "agent_message", "text": "16"}},
                      {"type": "turn.completed", "usage": {}}]
            path.write_text("\n".join(json.dumps(e) for e in events))
            self.assertEqual(benchmark.events_summary(path)["observed_tool_items"], 1)

    def test_dry_run_all_providers(self):
        with patch.object(benchmark.shutil, "which", side_effect=AssertionError("unexpected CLI lookup")):
            for provider in providers.PROVIDERS:
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(benchmark.main(["--model", "m", "--provider", provider]), 0)
                self.assertEqual(json.loads(out.getvalue())["provider"], provider)

    @unittest.skipUnless(os.name == "posix", "POSIX runner")
    def test_stub_executable_for_each_added_provider(self):
        for provider, stream in (("claude", claude()), ("gemini", gemini())):
            with tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                exe = root / provider
                text = "\n".join(json.dumps(e) for e in stream)
                exe.write_text("#!/usr/bin/env python3\nimport sys\nsys.stdin.read()\nprint(" + repr(text) + ")\n")
                exe.chmod(0o700)
                result = benchmark.attempt(root, 1, "NK-12", "baseline", 1, str(exe), "m", "", 5, provider)
                self.assertEqual(result["status"], "review_required")
                self.assertTrue(result["artifact_pass"])

    @unittest.skipUnless(os.name == "posix", "POSIX runner")
    def test_candidate_preparation_does_not_execute(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            exe = root / "claude"
            text = "\n".join(json.dumps(e) for e in claude("candidate ready"))
            exe.write_text("#!/usr/bin/env python3\nimport sys\nsys.stdin.read()\nprint(" + repr(text) + ")\n")
            exe.chmod(0o700)
            result = benchmark.attempt(root, 1, "NK-01", "baseline", 1, str(exe), "m", "", 5, "claude")
            self.assertEqual(result["status"], "review_required")
            self.assertIsNone(result["artifact_pass"])
            self.assertIn("oracle_pending", result)
            self.assertTrue((root / "001-NK-01-baseline-r1/workspace/average.py").is_file())


if __name__ == "__main__":
    unittest.main()
