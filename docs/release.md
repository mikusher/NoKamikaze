# Release gates and reproducibility

Status 2026-11-29: public preview v0.6.0. A version number does not certify model behavior. The stable 1.0 gate remains open.

| Gate | Status | Evidence or required action |
| --- | --- | --- |
| Public repository | Verified | Repository metadata confirms public visibility |
| Portable Markdown skill and bundled MIT license | Present | Reference validator passed on PR #7; rerun in CI for each candidate |
| Existing behavioral rules | Preserved | Compare the core body against v0.4.1 |
| Evaluator/runner controls | CI | See [benchmark documentation](../evals/benchmark.md) |
| Native activation in each advertised host | Pending | Follow [activation test](activation.md); record real traces |
| Matched model trials | Pending | Run three conditions with identical tasks/permissions; publish observed counts and limitations |
| Runtime limits | Partial | Local CLI process timeout, trace byte cap and advisory repeated-failure detector; real host behavior unverified |
| Security review | Partial | PR #7 Gitleaks scanned 15 fetched-history commits, no leaks detected; Ruff and medium/high Bandit checks passed. Repeat at release; public Actions logs and full security review remain separate. |
| Published reproducible evidence | Pending | Pin commit, host versions, model identity where observable, fixtures, run budget and actual denominators |
| Remaining scenario coverage | Partial | All 32 have executable tooling or narrow structured smoke fixtures; original full oracle review and real model execution remain pending; only NK-12 and NK-20 integrated into the CLI pilot |

## Maintainer verification commands

From a reviewed checkout:

```sh
python -m unittest discover -s evals -p 'test_*.py' -v
# Install the official reference validator separately from its reviewed source.
skills-ref validate skills/nokamikaze
# No provider calls:
python evals/benchmark.py --model YOUR_AVAILABLE_MODEL_ID
```

The reference validator is documented at https://agentskills.io/specification. Its execution is still pending in the authoring environment. For actual runs, follow the isolation and authentication requirements in the benchmark documentation. Use a dedicated account or disposable machine, preserve all results, and keep raw traces out of the public repository. Use the report script to reconcile planned and attempted runs; independent review of traces is still required.

Do not mark these gates complete using stub outcomes, unexecuted commands, agent self-attestation, or prior-revision test results. A public preview is suitable for evaluation and feedback, not a guarantee of reliability. Report verified compatibility by host and version, not by brand alone. The core remains independent of the evaluator and runtime guard. Publish stable results only after the existing roadmap acceptance criteria are met.
