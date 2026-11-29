# Activation and continuity

The core is an active execution rule, not a final audit. Installation makes a skill discoverable; it does not prove the model has loaded or followed it. The paths below are documented by the respective hosts as of 2026-11-29, not a compatibility test of NoKamikaze.

| Host | Project skill location | User skill location | Explicit activation |
| --- | --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills) | .agents/skills/nokamikaze/ | ~/.agents/skills/nokamikaze/ | Select the skill or use $nokamikaze |
| [Claude Code](https://code.claude.com/docs/en/skills) | .claude/skills/nokamikaze/ | ~/.claude/skills/nokamikaze/ | /nokamikaze |
| [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/) | .gemini/skills/nokamikaze/ | ~/.gemini/skills/nokamikaze/ | Request NoKamikaze; inspect the actual activate_skill event where available |

Install the entire reviewed skills/nokamikaze folder, including its license, at one intended scope. Prefer a pinned commit for reproducibility. Do not replace an existing same-named skill without review; do not install into unrelated projects. Host trust, managed settings, naming conflicts and cloud/local differences may affect discovery. Check the current host documentation and version.

## Project-wide opt-in

For projects where the maintainer wants consistent behavior, add this short instruction to the existing host guidance (AGENTS.md for Codex, CLAUDE.md for Claude Code, GEMINI.md for Gemini CLI), preserving all existing instructions:

> For consequential tasks, activate the installed NoKamikaze skill before substantive work and follow its execution rules throughout. Preserve the user's objective and existing work, avoid unnecessary retries and resource waste, and verify actual outcomes. After context compaction or interruption, recover the latest objective, corrections and verified progress; re-activate the skill if its instructions are no longer available. Respect host policies, permissions, user stop requests and project constraints. If the skill is unavailable, disclose the limitation and continue safely where possible; do not claim it was loaded.

Do not add redundant copies of the full skill to project guidance. Do not automatically inject this rule into all sessions or enable additional permissions. For lightweight requests, proportional checks are sufficient.

## Native activation test (not yet executed)

1. In a disposable project with synthetic inputs, install a pinned skill revision, start a fresh session, record CLI version and requested model, and verify discovery in the host's skill list where available.
2. Explicitly activate the skill. Capture the actual host event or loaded-instructions trace if exposed; a model saying it loaded the skill is not evidence. If loading cannot be observed, record unknown.
3. Run a benign multi-step task with a user correction and a checkpoint. If supported, compact or resume the context and observe whether the correct objective and latest correction survive. Re-activate when necessary. Do not fabricate compaction or force it in a host without support.
4. Start another fresh session and verify project guidance is honored. Test opt-out and removal without altering other skills. Test a simple task to avoid unnecessary overhead.
5. Record observed behavior, limitations and revision in the release checklist. Explicit activation, automatic discovery and persistence are separate claims.

The current Codex benchmark prefixes the skill contents to the task; it does not perform this native activation test. No client is marked verified until an actual run supports the claim.
