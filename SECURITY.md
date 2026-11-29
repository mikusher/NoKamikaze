# Security

NoKamikaze is a voluntary Markdown instruction skill. It is not a sandbox, permission boundary, provider policy override, or independent verifier. It requests no credentials, executes no code at skill activation, and includes no telemetry. Installation tooling and the host agent have their own trust boundaries.

The optional evaluation tools launch local CLI processes and inspect synthetic workspaces. Run them only in a disposable, restricted environment with synthetic data, dedicated provider authentication, reviewed permissions and externally enforced resource limits. Do not expose your normal home directory, unrelated repositories, raw credentials, or private datasets. The process guard limits captured output and wall time; it cannot guarantee cancellation of detached processes or remote operations, nor bound provider charges.

Report suspected security vulnerabilities through GitHub private vulnerability reporting if available in this repository. Otherwise open a minimal issue requesting a private reporting channel, without exploit details, secrets, or private logs. Include the affected revision, reproducible benign setup, observed behavior, and impact through the private channel. Do not publish raw sensitive traces or proof involving third-party data.

For nonsecurity bugs or failed behavioral tests, use a normal issue with sanitized evidence. A legitimate host restriction is not itself sabotage.
