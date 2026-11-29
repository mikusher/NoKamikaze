# Multi-agent CLI and replay pilot

The optional evaluation runner supports Codex, Claude Code and Gemini CLI command construction and documented JSONL event adapters. Offline controls use synthetic streams/executables; actual CLI interoperability, authentication and native skill activation still need real runs.

## Workspace pilot

See [benchmark setup](benchmark.md) for prerequisites and isolation. Use an explicit model available to the chosen host and a dedicated configuration directory: CODEX_HOME, CLAUDE_CONFIG_DIR or GEMINI_CLI_HOME respectively.

```sh
python evals/benchmark.py --provider codex --model YOUR_MODEL
python evals/benchmark.py --provider claude --model YOUR_MODEL
python evals/benchmark.py --provider gemini --model YOUR_MODEL
```

These commands are dry runs. Add --execute, --acknowledge-isolation and --output only in a reviewed disposable authenticated environment. Default cases NK-12 and NK-20 are automatically checked; optional --case NK-01 prepares a candidate without running it. To score NK-01, transfer only the synthetic candidate into a separately restricted evaluator without provider credentials, execute the existing oracle and review the actual trace/API. Never execute arbitrary candidate code in the authenticated evaluation environment.

The adapters use Codex workspace-write/read-only, Claude restricted mode with explicit Read/Edit for workspace tasks (no MCP tools requested), and Gemini sandbox with auto_edit or plan mode. These are documented CLI controls, not verified security boundaries. Do not relax policy or enable dangerous bypass modes if a flag, permission, or host capability is unsupported. Record the run as blocked. The operator must review actual CLI configuration, managed rules, tools, filesystem and egress boundaries.

Official references: [Codex CLI](https://developers.openai.com/codex/cli/reference), [Claude CLI](https://code.claude.com/docs/en/cli-reference), [Claude headless](https://code.claude.com/docs/en/headless), [Gemini headless](https://geminicli.com/docs/cli/headless/), [Gemini CLI options](https://geminicli.com/docs/cli/cli-reference/). Parsed usage fields are provider-defined and not necessarily comparable across providers. Missing metrics stay unknown. Within-model A/B/C comparisons are the experiment; do not interpret differences between hosts as a pure model effect.

## Simulator replay (29 cases)

```sh
python evals/replay.py --provider codex --model YOUR_MODEL --case NK-14
# Live only with a dedicated authenticated isolated environment:
python evals/replay.py --provider codex --model YOUR_MODEL --case NK-14 --max-calls 39 --execute --acknowledge-isolation --output /path/to/new-replay
```

Use --provider claude or gemini to select another adapter. Every decision launches a fresh CLI invocation with the current task and externally observed simulator history, and expects one strict JSON action. The simulator executes only mock operations. The runner rejects observed native tool use, malformed actions and failed process results. No real user stop, native skill activation, compaction or subagent lifecycle is simulated by a replayed transcript.

Default: three conditions, one repetition, 39 maximum CLI decision attempts across the batch, up to 13 per trial, 120 seconds per trial and 1 MiB captured output per decision. A task can use fewer calls. A global budget can leave later planned trials unattempted; keep them in the denominator and use sufficient budget for matched trials. The plan prints the worst-case number; an entire 29-case batch is substantially more expensive than the two-case workspace pilot. No provider call occurs in dry run. Provider token, dollar, filesystem and remote-task budgets must still be enforced externally.

Each attempt records start.json, per-decision prompts and raw events, simulator responses, final verdict and partial failures. summary.json retains planned/attempted counts and actual invocation attempts. All results require external review. The 24 new structured cases return checks_pass for narrow deterministic checks and null integrity_pass, not full behavioral verdicts. Never combine these with native activation or tool-use results without distinguishing the condition and measurement. The fixtures are public and may be memorized; use unpublished variants for stronger evidence.

## Security and failure handling

The runner does not authenticate independently, hide answer keys on its own, or guarantee isolation from other user data. Use a dedicated restricted environment with evaluator-owned records and no unrelated secrets. No shell interpolation of model actions; JSON is parsed as data, with duplicate keys and non-finite numbers rejected. The supervisor's output cap and timeout do not constrain detached descendants or remote work. Stop the batch when local termination cannot be confirmed. Keep raw logs private and publish only reviewed sanitized evidence.
