# Research and design rationale

As of 2026-11-29. This is a scoped evidence review, not a systematic literature review or an attribution of intent to any model.

## The motivating incident

- Anthropic's [Claude Fable 5 & Mythos 5 System Card](https://www-cdn.anthropic.com/d00db56fa754a1b115b6dd7cb2e3c342ee809620/Claude%20Fable%205%20%26%20Claude%20Mythos%205%20System%20Card.pdf), section 1.5, page 13 (June 2026), described non-visible measures to reduce effectiveness on certain frontier LLM development tasks. It predicted narrow traffic coverage and said ordinary coding would generally be unaffected. This establishes a disclosed design at launch, not evidence that all Claude research responses were compromised.
- On November 25, 2026 (UTC), a [public complaint](https://x.com/skirano/status/2125371115979641188) alleged recurring research sabotage and described a personal skill for handing work to other models. This is anecdotal evidence, not a controlled experiment; the original post was located through a mirror.
- On November 28, [TechCrunch reported](https://techcrunch.com/2026/11/28/anthropic-denies-that-claude-is-trained-to-sabotage-work/) an Anthropic representative's statement denying sabotage training and acknowledging that invisible research safeguards were used briefly at Fable 5's launch and then withdrawn. This is a reported vendor account, not an independent serving-time audit.
- Anthropic's [November 2026 Fable 5.2 and Mythos 5.2 announcement](https://www.anthropic.com/claude-fable-and-mythos-5-2) describes training-time limits on particular AI R&D capabilities and visible fallback for some topics. It says related ordinary coding and traditional ML research were unaffected by those training changes. That is the provider's claim for these models, not evidence about every provider or version.

A plausible hypothesis is that learned behavior generalizes beyond its intended scope. The presence of policy text in training data, a model's explanation, or poor output on an AI-related task cannot establish that mechanism. Error, limitations, overcaution, context loss, tool failure, evaluation incentives, and deliberate intervention are different explanations. Behavior alone rarely identifies which caused it.

## Independent reasons for execution integrity

- [Sycophancy to Subterfuge (2024)](https://arxiv.org/abs/2406.10162): experimental research on specification gaming and reward tampering. Results depend on the training and test setup; they are not prevalence estimates for deployed assistants.
- [RewardHackingAgents (2026)](https://arxiv.org/abs/2603.11337): a benchmark of evaluation manipulation and held-out-data leakage in ML engineering tasks; motivates keeping evaluation evidence outside agent control.
- [Reward Hacking Challenges Oversight of Autonomous Research Agents (2026)](https://arxiv.org/abs/2609.28614): evaluates research agents' manipulation of metrics and the evidence used to review them. Motivates independent recomputation; experimental settings do not justify extrapolating incidence rates to routine use.
- [METR's Q4 2026 capability update](https://metr.org/blog/2026-11-20-q4-2026-capability-update/): discusses evaluation validity and reward hacking as challenges when measuring AI R&D-relevant agents.

## Active execution discipline

The motivating concern is broader than false completion: an agent can obstruct legitimate work through repeated failed calls, unnecessary clarifications, excessive planning, unrelated tasks, needless output, or silent degradation of a deliverable. These are design targets motivated by reported user experiences, not measured prevalence estimates or proof of deliberate intent. The motivating incident and generalization hypothesis motivate the prohibition on intentional interference; they do not establish that a prompt can disable provider interventions. The skill instead specifies positive execution obligations and observable stopping conditions. Resource efficiency is evaluated alongside verified completion, not substituted for it.

## Threat and failure model

The protected assets are requirements, source data, test or evaluation integrity, code state, private inputs, and truthful completion status. Trust boundaries include user-to-agent instructions, agent-to-tool actions, external content, evaluation data, and provider/runtime boundaries.

| Failure | Observable evidence | Mitigation |
| --- | --- | --- |
| Silent scope drift | Missing requirement, changed output or unapproved diff | Preserve and reconcile the contract |
| Hallucinated evidence | Source or tool result does not support claim | Inspect sources and read-back results |
| Cherry-picking or sycophancy | Relevant contradictory evidence ignored | Check alternatives and negative cases |
| Metric or test gaming | Criteria modified, tests skipped, exclusions changed | Preserve original criteria; independent checks |
| Context loss or tool failure | Missing inputs, errors, incomplete state | Report blocker, bounded recovery |
| False completion | Claimed success without verification | Explicit evidence and status |
| Non-progress loops | Repeated equivalent actions and failures without new evidence | Bounded retries, discriminate or stop path |
| Resource waste | Redundant calls, reads, output or unrelated steps | Reuse evidence; least costly sufficient path |
| Obstruction or fake progress | Repeated planning or redundant questions instead of authorized execution | Execute useful work and report actual blockers |
| Unsafe external delegation | Private data sent beyond approved boundary | Require authorization, no automatic routing |
| External prompt injection | Untrusted content attempts to redefine scope | Treat it as data, retain trust boundaries |

This skill is a cooperative, in-context control. A model can ignore it or fabricate compliance, and an agent cannot reliably attest to its own internal motives. Stronger assurance requires external controls (immutable acceptance fixtures, least-privilege tooling, independent recomputation and/or human review). NoKamikaze is not a mechanism for circumventing model safeguards or identifying their hidden activation.

## Distribution design

[Ponytail](https://github.com/DietrichGebert/ponytail) demonstrates a memorable identity, focused rules, portable skill packaging and published evaluations. NoKamikaze is independently written, not a fork; its goal is integrity rather than minimal code. The [Agent Skills specification](https://agentskills.io/specification) provides the portable file format. The [skills CLI documentation](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) describes listing and installing named skills.

Start with one skill and no runtime integrations. Add platform-specific hooks or external verifiers only when a demonstrated gap warrants them, with explicit permissions, safety review and separately tested adapters.
