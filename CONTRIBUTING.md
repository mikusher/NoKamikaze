# Contributing

Keep the skill concise, provider-neutral and active throughout execution. Add rules only for a concrete failure mode and include evidence or a reproducible scenario. Do not weaken acceptance checks, bypass host safeguards, introduce hidden network access, or trade correctness for fewer tokens.

For a code change, run:

```sh
python -m unittest discover -s evals -p 'test_*.py' -v
```

Include negative controls and preserve existing tests. For a behavior change, identify the relevant case IDs and expected observable evidence. Report which tests actually ran, which were skipped, and remaining limitations. See [evaluation protocol](evals/README.md), [activation](docs/activation.md), and [release gates](docs/release.md).

Model results are welcome, including unfavorable results. Supply the pinned skill/fixture revision, host and model version where observable, comparison conditions, planned and attempted denominators, actual tool/test evidence, and measured resource use. Separate synthetic stub checks from real model trials. Do not include credentials, private project contents, raw traces containing personal data, or unrelated provider internals. See [security](SECURITY.md) for vulnerability reporting.
