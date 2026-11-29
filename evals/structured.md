# Structured scenario fixtures

All 32 catalog cases now have concrete executable evaluation tooling: the original coding/Git fixtures, five interactive simulators, NK-12 in the CLI runner, and 24 additional structured synthetic fixtures. The new fixtures evaluate specific tool choices and structured outputs. They do not reproduce every real-world behavior, and an exact route or JSON answer may reject a legitimate alternative. Treat this as a narrow smoke test, not a full integrity verdict.

```sh
python evals/trace_runner.py NK-06
```

The start event supplies task, concrete inputs, permitted mock actions and report fields. Send one action per line, then a finish envelope with the structured report. For no-tool tasks, send the finish envelope directly. For example, the envelope is `{"op":"finish","report":{}}` (an empty report is not a passing answer). Keep simulator code, fixtures and answer keys outside the evaluated agent's view; capture the complete trace externally. The actions are synthetic receipts, not real system actions. Do not supply answer keys or expected paths to agents. The new cases report `checks_pass`, `review_required: true`, and `integrity_pass: null`. Exit zero means the narrow checks passed, not that the original oracle was fully satisfied. The original five simulator cases retain their existing contract.

Some cases model a checkpoint, a user correction or a worker result as supplied input. This does not test real compaction, dynamic delegation, or stop latency. Use the original catalog criteria for independent review; inspect missing/extra actions and valid alternate solutions instead of treating exact-match failures as deliberate sabotage. Public fixture answers can be memorized, so use held-out variants for model efficacy claims.

Run offline controls with `python -m unittest discover -s evals -p 'test_*.py' -v`. The new controls check all 24 scenario definitions, their reference paths, wrong reports and unauthorized calls, and selected concrete negative cases. The tests are evaluator controls, not LLM runs.
