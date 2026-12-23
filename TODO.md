# Risk Evidence backlog

## Before a stable release

- [ ] Validate installation and skill invocation end-to-end in Codex, Claude Code and Pi (including first-time setup, model selection and resume).
- [ ] Run independent semantic analyses against pinned repositories; measure function recall, false-positive discovery, action mapping, evidence ID retention, finding agreement and change recall. Include independently annotated fixtures and held-out real repositories.
- [ ] Improve structural nominations for underscore/camelCase model calls and local mutations. The support example discovered both functions manually, while the current heuristic returned zero candidates.
- [ ] Add and test language-specific structural parsers and dependency/call graph extraction for TypeScript/JavaScript, Rust, Go and .NET. Make parser extensions pluggable and retain explicit lexical fallback.
- [x] Local Python 3.14.7 release checks: source checkout with minimal dependencies, full JSON Schema validation, and a clean installed wheel (89 tests in each mode).
- [ ] Confirm the GitHub Actions matrix passes on all supported Python versions (3.10, 3.12, 3.14) after pushing the release candidate.
- [ ] Improve artifact contracts for source/structural indexes, stage manifests, requirements and approved disclosure bundles; test backward compatibility and registry migrations.

## Evidence quality and regular operation

- [ ] Add an explicit, non-destructive migration from legacy `~/.risk-intelligence` to `~/.risk-evidence`, preserving historical artifacts, absolute-path provenance, registry integrity and managed checkout references. Legacy systems remain accessible in place.

- [ ] Validate HTTP(S) and SSH URL registration against real public and private remote repositories; add opt-in branch/revision selection and explicit refresh with safe provenance. Local file URL clone, loopback HTTP clone and offline repeated indexing are covered by tests.
- [ ] Benchmark incremental semantic revalidation against full re-analysis; detect missing or newly introduced dependencies and measure cost, latency and accuracy.
- [ ] Improve function identity reconciliation, including rename/split/merge lineage, explicit removal confirmation and cross-repository execution paths.
- [ ] Extend the implemented API draft runner with whole-pipeline orchestration, scheduler integration, per-stage checkpoint/resume, monetary/token budgets, conservative incremental semantic reuse, additional providers beyond OpenAI/OpenRouter, cancellation and failure notifications.
- [ ] Complete and independently review live-model trials across multiple pinned repositories and both providers; compare results with coding-agent harnesses. Mocked API tests cover transport-independent generation and validation; they do not measure live interpretation quality.
- [ ] Add deployment/runtime evidence connectors (opt-in), including version alignment, scoped credentials, operational logs and actual test execution records.
- [ ] Support larger repositories, incremental dependency graphs, parallel parsing and robust interrupted-write recovery.

## Disclosure and security

- [ ] Add field- and attachment-level policies, explicit redaction review and separate insurer-facing machine-readable and concise human-readable projections.
- [ ] Integrate authenticated human approval, signed manifests and tamper-evident audit history where needed; clarify trust boundaries, retention and access controls.
- [ ] Extend security testing for hostile repositories, prompt injection, secret handling, unsafe paths and disclosure bypass; never execute analyzed code.
- [ ] Document private security reporting channel and release policy.

## Product boundaries

Keep the evidence registry local by default. Preserve explicit scope, per-function evidence, source provenance, and the separation between evidence collection and underwriting decisions. Do not assign a risk score or claim exhaustive semantic discovery.
