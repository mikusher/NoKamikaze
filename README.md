# NoKamikaze

> Don't trust the agent. Trust the evidence.

**An execution-integrity skill for AI agents.** Keep the actual objective intact, make errors visible, and verify the work before claiming it is done.

NoKamikaze is for research, software engineering, debugging, data analysis, reviews, and consequential tool use. It is provider-neutral. It targets observable failure modes, not alleged hidden motives or a specific model vendor.

## Why

Agents can deliver convincing but incomplete work: fabricated citations, unexecuted tests reported as passing, skipped requirements, silent scope changes, unsupported conclusions, and broken implementations disguised by green metrics. Published research and provider disclosures motivate stronger verification; they do not establish that every failure is deliberate sabotage.

NoKamikaze gives agents a small, reusable workflow for protecting the contract, grounding claims, preserving verification, recovering from errors, and reporting honest status.

See [research and scope](docs/research.md) for the evidence and its limits.

## Install

Once this repository is public, use the [skills CLI](https://github.com/vercel-labs/skills) with an agent that supports the [Agent Skills format](https://agentskills.io/specification):

```sh
npx skills add mikusher/NoKamikaze --list
npx skills add mikusher/NoKamikaze --skill nokamikaze
```

Or clone an approved revision, review the skill, and copy the entire `skills/nokamikaze/` directory into your agent's documented skill directory. For project-wide opt-in, add an instruction to your existing agent guidance to load NoKamikaze for consequential work. Do not overwrite existing project instructions.

For private repositories, installation requires your own authorized GitHub access. Installation and activation vary by host. The commands above follow the CLI documentation; live installation across clients has not yet been tested. Review the selected source revision and the installer before running it.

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

## Boundaries

This is a Markdown instruction skill, not a sandbox, policy override, security product, model-switching service, or independent verifier. It cannot force compliance, identify hidden provider interventions, or guarantee accuracy. It does not bypass safeguards or route blocked requests to a different provider. The skill itself adds no executable hooks, telemetry, API keys, dependencies, or network calls; your host and any installer have their own behavior and permissions.

For high-impact work, keep acceptance checks, permissions and critical approval gates outside the agent's control.

## Evaluation and status

**0.1.0 preview — behavior not yet benchmarked.** See [evaluation protocol](evals/README.md) and [synthetic cases](evals/cases.json). The first executable coding fixture is available in [evals/fixtures/NK-01](evals/fixtures/NK-01/README.md). No efficacy percentages or compatibility guarantees are claimed. Contributions that include reproducible evidence, counterexamples and negative results are welcome.

## License

MIT (see [LICENSE](LICENSE)).
