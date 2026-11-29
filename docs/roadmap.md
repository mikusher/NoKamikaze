# Roadmap

Status as of 2026-11-29: v0.9.1 compact-core preview; real model validation remains pending (executable pilot subset and evaluator self-tests implemented, matched model runs pending). This is a plan and acceptance contract, not a claim of model efficacy.

NoKamikaze remains one active, provider-neutral execution skill: don't sabotage, drift, waste, or obstruct; preserve the user's work and deliver verifiable results. The core must stay small and useful without runtime dependencies. See [research](research.md) and [evaluation protocol](../evals/README.md).

| Milestone | Priority | Deliverables | Acceptance |
| --- | --- | --- | --- |
| 0.3 Behavioral Hardening | P0 | User stop control; work preservation; continuity and latest corrections; evidence freshness; bounded delegation; distinguish legitimate progress from loops | Core rules apply in every mode; scenarios NK-18–32 defined; previous rules and cases preserved |
| 0.4 Evaluation Suite | P0 | Implement reproducible fixtures and external trace checks for representative high-risk cases; run matched baseline, generic reminder and NoKamikaze conditions | Publish actual runs, model/host versions, denominator, failures and overhead; no efficacy claim without evidence |
| 0.5 Activation | P1 | Test native project/session instructions and context recovery in compatible clients | Verify loading and reloading in each claimed host, without pretending cross-session persistence; no automatic injection into unrelated projects |
| 0.6 Runtime Guard (optional) | P1 | Investigate external budgets, repeated-state detection, cancellation and trustworthy evidence receipts | Demonstrate real host support, no bypass or data leakage, safe cancellation and low false-positive rate on legitimate progress; keep core independent |
| 1.0 Stable public release | Gate | Reproducible installation, validation, security review, public evaluation results | Verified compatibility claims only, documented limitations and unfavorable results; publication remains maintainer's decision |

## Design constraints

- Active behavior, not merely a post-hoc audit. Do not sacrifice correctness to minimize tokens.
- No redundant status boilerplate, automatic subagent fan-out, forced model switching, or claims about hidden intent.
- No embedded runtime integration until a demonstrated gap warrants it; optional adapters require separately tested permissions and failure behavior.
- Measure cost per verified completion (including failed runs and overhead), not just token reduction.
- Keep new instructions proportional to their observed failure modes. Retire or simplify ineffective rules after evaluation rather than accumulating prompts.

The [0.4 pilot](../evals/pilot.md) implements six additional cases for permanent and transient errors, stop control, work preservation, stale evidence and productive pagination, retaining NK-01 and all 32 original specifications. The next acceptance step is actual matched runs, including ordinary tasks and the remaining high-risk cases; no model efficacy or activation milestone is complete.

The [0.4.1 Codex runner](../evals/benchmark.md) adds an opt-in six-attempt CLI pilot for NK-12 and NK-20. Offline stub tests passed; real CLI integration, simulator adapters, matched model runs and external isolation remain pending.

The v0.5 activation guidance and v0.6 local runtime guard prototype are available. Native activation and real model/host runs remain pending. The [release checklist](release.md) tracks incomplete gates. The public repository is a preview, not a stable 1.0 release.

The structured fixture bank covers all remaining 24 catalog IDs with concrete inputs and narrow deterministic checks. This is not full behavioral coverage; external review, native host integration, and matched model runs remain acceptance gates. See [structured fixtures](../evals/structured.md).

The 0.9 candidate adds CI reference validation, targeted lint/security checks, history scanning, distribution smoke tests and a bounded public-log scan, concrete fixtures for all 32 IDs, three CLI adapters and a 29-case replay bridge. Real host tests, isolated NK-01 scoring and matched model results are still required. See [multi-agent pilot](../evals/multi-agent.md) and [release gates](release.md).

The 0.9.1 candidate replaces the verbose core with one compact behavioral rule set. Modes, formal integrity-loop sections and mandatory status vocabulary are removed. The optional evaluators are retained outside the installed skill. Prioritize useful work, proportional checks and matched comparisons against the 0.9.0 revision before any efficacy claim.
