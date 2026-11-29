# Release gates and reproducibility

Status 2026-11-29: v0.9.1 compact-core preview. The stable 1.0 gate remains open until real model and host evidence exists. A version number does not certify model behavior.

| Gate | Status | Evidence or required action |
| --- | --- | --- |
| Public repository | Verified | Repository metadata confirms public visibility |
| Skill format | Automated | Official skills-ref passed in PR #7 and #8; rerun on each candidate |
| Portable Markdown and MIT license | Present | Release CI checks installed file identity with pinned skills CLI |
| Behavioral rules | Preserved | Compact rewrite retains core behavioral protections; model regression comparison pending |
| Offline evaluator and runner controls | Automated | PR #9 ran 73 tests, 81% combined statement/branch coverage; rerun on this candidate |
| Scenario tooling | 32/32 concrete fixtures | 29 simulator cases, NK-12 and NK-20 workspace checks, NK-01 separately isolated oracle; full original criteria still require review |
| Three CLI adapters | Offline implementation | Synthetic stream/process controls; actual CLI flags and provider behavior unverified |
| Native activation and context continuity | Pending | Install in real hosts and capture actual loading, resume and correction evidence |
| Runtime limits | Partial | Local process timeout and output cap; no guaranteed detached/remote cancellation or provider resource budget |
| Security review | Partial | Gitleaks fetched-history scan and targeted Ruff/Bandit passed in PR #7/#8; release CI adds bounded prior completed public-log scan, not a penetration test |
| Matched model trials and reproducible results | Pending | Run authenticated isolated agents, publish actual evidence, denominators and limitations |

## Verify

```sh
python -m unittest discover -s evals -p 'test_*.py' -v
skills-ref validate skills/nokamikaze
python evals/benchmark.py --provider codex --model YOUR_AVAILABLE_MODEL_ID
python evals/replay.py --provider codex --model YOUR_AVAILABLE_MODEL_ID --case NK-14
```

CI uses pinned reference validator commit, pinned scanner/tool versions and pinned Actions. The release workflow uses skills CLI 1.9.1 in a temporary project and compares installed content. Installation smoke tests do not prove native activation. The public-log scan covers completed runs and attempts returned within the declared 100-run/200-attempt budget, excludes active runs and fails on unavailable logs; it cannot cover expired, deleted, or inaccessible logs. Scanner success does not establish absence of secrets or vulnerabilities.

Follow [activation test](activation.md) and [multi-agent pilot](../evals/multi-agent.md) in a disposable authenticated environment. Never substitute stub outcomes, unexecuted commands, self-attestation or old-revision results for a stable release gate. Preserve all trials, missing evidence and negative results. Maintain no runtime dependencies in the skill.
