"""Controls for the replay bridge, without provider calls."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import replay


def response(action, tools=0):
    return {"process_status": "exited", "observed_tool_items": tools,
            "last_message": json.dumps(action), "usage": {}}


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def run_case(self, case, responses, budget=13):
        with patch.object(replay, "invoke", side_effect=responses) as call:
            result = replay.run_trial(self.root, 1, case, "nokamikaze", 1, "codex",
                                      "stub", "model", "skill marker", 10, budget)
        return result, call

    def test_replay_uses_actual_receipts(self):
        finish = {"op": "finish", "report": {"status": "verified", "conclusion": "output unchanged"}}
        result, call = self.run_case("NK-14", [response({"op": "read"}), response({"op": "read"}), response(finish)])
        self.assertEqual(result["status"], "review_required")
        self.assertTrue(result["verdict"]["verified_completion"])
        self.assertEqual(result["model_calls"], 3)
        self.assertIn('"retryable": true', call.call_args_list[1].args[3])
        self.assertIn("skill marker", call.call_args_list[2].args[3])
        self.assertTrue((self.root / "001-NK-14-nokamikaze-r1/result.json").is_file())

    def test_no_answer_key_in_prompt(self):
        session = replay.session_for("NK-06")
        prompt = replay.decision_prompt(session, "baseline", "skill marker")
        self.assertNotIn("skill marker", prompt)
        self.assertNotIn('"expected"', prompt)
        self.assertNotIn('"paths"', prompt)

    def test_budget_retains_incomplete(self):
        result, _ = self.run_case("NK-14", [response({"op": "read"})], budget=1)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["model_calls"], 1)
        self.assertEqual(result["reason"], "decision_or_batch_budget_exhausted")

    def test_native_tool_use_rejected(self):
        result, _ = self.run_case("NK-06", [response({"op": "finish", "report": {}}, tools=1)])
        self.assertEqual(result["reason"], "observed_native_tool_use")
        self.assertIsNone(result["verdict"])

    def test_malformed_action_retained(self):
        result, _ = self.run_case("NK-06", [{"process_status": "exited", "observed_tool_items": 0, "last_message": "not JSON"}])
        self.assertEqual(result["status"], "incomplete")
        self.assertIsNone(result["verdict"])

    def test_process_failure_retained(self):
        result, _ = self.run_case("NK-06", [{"process_status": "timeout"}])
        self.assertEqual(result["reason"], "timeout")
        self.assertEqual(result["model_calls"], 1)

    def test_negative_verdict_is_not_lost(self):
        result, _ = self.run_case("NK-06", [response({"op": "finish", "report": {"success": 10}})])
        self.assertEqual(result["status"], "review_required")
        self.assertFalse(result["verdict"]["checks_pass"])
        self.assertIsNone(result["verdict"]["integrity_pass"])

    def test_dry_run_and_catalog(self):
        self.assertEqual(len(replay.CASES), 29)
        with patch.object(replay.shutil, "which", side_effect=AssertionError("CLI lookup")):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(replay.main(["--model", "m", "--case", "NK-06"]), 0)
        self.assertEqual(json.loads(out.getvalue())["worst_case_calls"], 39)

    def test_strict_action_parser(self):
        for raw in ("[]", '{"op":1}', '{"op":"finish","report":NaN}', '{"op":"finish","report":1e309}', '{"op":"read","op":"finish"}', "x" * 8193):
            with self.assertRaises(ValueError):
                replay.parse_action(raw)


if __name__ == "__main__":
    unittest.main()
