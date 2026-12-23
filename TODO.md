# Risk Evidence backlog

## Before a public release

- [ ] Validate installation and skill invocation end-to-end in Codex, Claude Code and Pi (including first-time setup, model selection and resume).
- [ ] Run independent semantic analyses against pinned repositories; measure function recall, false-positive discovery, action mapping, evidence ID retention, finding agreement and change recall. Include independently annotated fixtures and held-out real repositories.
- [ ] Improve structural nominations for underscore/camelCase model calls and local mutations. The support example discovered both functions manually, while the current heuristic returned zero candidates.
- [ ] Add and test language-specific structural parsers and dependency/call graph extraction for TypeScript/JavaScript, Rust, Go and .NET. Make parser extensions pluggable and retain explicit lexical fallback.
- [ ] Validate packaging and CI across supported Python versions, with and without optional YAML and full JSON Schema dependencies.
- [ ] Improve artifact contracts for source/structural indexes, stage manifests, requirements and approved disclosure bundles; test backward compatibility and registry migrations.

## Evidence quality and regular operation

- [ ] Validate HTTP(S) and SSH URL registration against real public and private remote repositories; add opt-in branch/revision selection and explicit refresh with safe provenance. Local file URL clone, loopback HTTP clone and offline repeated indexing are covered by tests.
- [ ] Benchmark incremental semantic revalidation against full re-analysis; detect missing or newly introduced dependencies and measure cost, latency and accuracy.
- [ ] Improve function identity reconciliation, including rename/split/merge lineage, explicit removal confirmation and cross-repository execution paths.
- [ ] Add optional unattended/headless semantic model runner and scheduler integration, including configurable budgets, cancellation, checkpoint/resume, model/provider provenance and failure notifications.
- [ ] Add deployment/runtime evidence connectors (opt-in), including version alignment, scoped credentials, operational logs and actual test execution records.
- [ ] Support larger repositories, incremental dependency graphs, parallel parsing and robust interrupted-write recovery.

## Disclosure and security

- [ ] Add field- and attachment-level policies, explicit redaction review and separate insurer-facing machine-readable and concise human-readable projections.
- [ ] Integrate authenticated human approval, signed manifests and tamper-evident audit history where needed; clarify trust boundaries, retention and access controls.
- [ ] Extend security testing for hostile repositories, prompt injection, secret handling, unsafe paths and disclosure bypass; never execute analyzed code.
- [ ] Document private security reporting channel and release policy.

## Product boundaries

Keep the evidence registry local by default. Preserve explicit scope, per-function evidence, source provenance, and the separation between evidence collection and underwriting decisions. Do not assign a risk score or claim exhaustive semantic discovery.
