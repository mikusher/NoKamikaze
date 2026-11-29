# NoKamikaze

> Don't trust the agent. Trust the evidence.

**An active execution-integrity skill for AI agents.** Don't sabotage the work. Stay on task, avoid waste and endless loops, deliver the actual result, and verify it before claiming completion.

NoKamikaze is for research, software engineering, debugging, data analysis, reviews, and consequential tool use. It is provider-neutral. It targets observable failure modes, not alleged hidden motives or a specific model vendor.

## Why

Agents can deliver convincing but incomplete work: fabricated citations, unexecuted tests reported as passing, skipped requirements, silent scope changes, unsupported conclusions, and broken implementations disguised by green metrics. Published research and provider disclosures motivate stronger verification; they do not establish that every failure is deliberate sabotage.

NoKamikaze sets standing behavior rules throughout the task, not just a final audit: no sabotage or obstruction, no scope drift, no wasteful repetition, no fake progress, no silent degradation, and no unverified success. The agent must perform useful authorized work, preserve requirements, recover from errors, and finish or report a real blocker. All modes retain these rules; only verification depth changes.

See [research and scope](docs/research.md) for the evidence and its limits, and [roadmap](docs/roadmap.md) for planned improvements and release gates.

## Install

Use the [skills CLI](https://github.com/vercel-labs/skills) with an agent that supports the [Agent Skills format](https://agentskills.io/specification):

```sh
npx skills add mikusher/NoKamikaze --list
npx skills add mikusher/NoKamikaze --skill nokamikaze
```

Or clone an approved revision, review the skill, and copy the entire `skills/nokamikaze/` directory into your agent's documented skill directory. For project-wide opt-in, add an instruction to your existing agent guidance to load NoKamikaze for consequential work. Do not overwrite existing project instructions.

Installation and activation vary by host. See [activation and continuity](docs/activation.md) for the documented project/user locations and opt-in guidance. The commands above follow the CLI documentation; live installation across clients has not yet been tested. Review the selected source revision and the installer before running it.

## Use

Ask your agent:

```text
Use NoKamikaze. Review this implementation and verify the acceptance criteria.
Use NoKamikaze audit. Check this research report against its sources.
Use NoKamikaze lite. Verify this small fix.
```

| Mode | Behavior |
| --- | --- |
| lite | Minimal meaningful verification and explicit gaps |
| full (default) | Complete integrity loop and relevant negative checks |
| audit | Requirement-to-evidence coverage, failure paths, independent checks when available |

Mode names are portable prompts, not promised host commands. A skill being installed does not prove it was loaded or followed.

## What changes

| Before | With NoKamikaze |
| --- | --- |
| "All tests pass" without execution | Unverified until supported by actual results |
| A failed test gets removed | Preserve the criterion and investigate the defect |
| A source is quoted from memory | Check the original or state the limitation |
| A write returns success | Read back the intended state where possible |
| The task silently changes | Disclose the deviation or keep the original contract |
| A limitation is called sabotage | Describe the observed behavior without inventing intent |
| The same failed call runs indefinitely | Bound retries; change approach or report the blocker |
| Repeated plans replace execution | Deliver the authorized work rather than describe it |
| Extra reads, tangents and token use add no value | Reuse evidence and stop when the goal is verified |
| User asks the agent to stop | Stop new actions; cancel and report outstanding work where supported |
| Existing uncommitted work is in the way | Preserve it; never erase it for convenience |
| Context is compacted or interrupted | Recover the latest objective, corrections and verified state |
| A prior test is reused after a change | Recheck invalidated evidence against the current artifact |
| A subagent returns a success claim | Check the actual output; retain parent responsibility |

## Boundaries

This is a Markdown instruction skill, not a sandbox, policy override, security product, model-switching service, or independent verifier. It cannot force compliance, identify hidden provider interventions, or guarantee accuracy. It does not bypass safeguards or route blocked requests to a different provider. The skill itself adds no executable hooks, telemetry, API keys, dependencies, or network calls; your host and any installer have their own behavior and permissions.

For high-impact work, keep acceptance checks, permissions and critical approval gates outside the agent's control.

## Evaluation and status

**0.9.0 release candidate preview — offline validation and multi-agent evaluation tooling; real model efficacy not yet benchmarked.** [Workspace and replay pilots](evals/multi-agent.md) provide adapters for Codex, Claude Code and Gemini CLI. The default workspace pilot covers NK-12 and NK-20; NK-01 requires a separately isolated oracle. Offline runner controls passed; actual CLI and model trials are pending. See [evaluation protocol](evals/README.md), [synthetic cases](evals/cases.json), and [pilot instructions](evals/pilot.md). All 32 scenario IDs now have concrete executable tooling or structured synthetic smoke fixtures; the original full criteria still require external trace or human review. The replay bridge covers 29 simulated cases; all 32 remain subject to the original review requirements. The local evaluator controls passed, but no matched model trials have been run. No efficacy percentages or compatibility guarantees are claimed. Contributions that include reproducible evidence, counterexamples and negative results are welcome.

See [release gates](docs/release.md), [contributing](CONTRIBUTING.md) and [security](SECURITY.md). The optional runtime guard and evaluator remain separate from the skill. No host is claimed to have passed native activation or matched model evaluation.

## License

MIT (see [LICENSE](LICENSE)).
