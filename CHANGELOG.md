# Changelog

## Unreleased

- Reformat findings Markdown into a per-function summary, compact signal tables, linked evidence register and deduplicated review contexts. Regenerate public Markdown examples from unchanged JSON.

## 0.4.0 — 2026-12-23 (early public release)

Changes since the previously published 0.2.0 release:

- Grouped public CLI under systems, stage, status, seal and findings; latest-run defaults for stages/status and latest sealed/provisional snapshot defaults for findings, per-stage history and status explanations. Legacy commands remain callable.
- Unified stage commands: first-stage incremental indexing, model-assisted run/begin, read-only show/validate, explicit commit, then seal.
- Protocol 2 analysis separates business functions, agents/applications, workflows, capabilities and scoped controls. Historical protocol-1 artifacts retain their original contracts.
- Optional OpenAI and OpenRouter API runners, configurable per-stage model/provider selection, local/global dotenv loading, bounded requests and private response checkpoints.
- Deterministic reconciliation of structural candidates and action sinks, exact source-anchor validation and explicit unresolved coverage.
- Bounded per-function insurer evidence batches, deterministic proof-context linkage and resumable batch checkpoints.
- System-name selection, block YAML configuration, multiple repository registration and managed checkouts for explicit Git URLs.
- Machine-readable artifacts with schema/tool versions and producer fingerprints; readable table/Markdown output, glossary definitions and artifact paths.
- External storage under `~/.risk-evidence` by default, with legacy registrations accessible in place.
- Documented end-to-end CLI walkthroughs, public-repository pilot reports in Markdown and JSON, and a separate curated insurer-facing demonstration brief.
- Expanded offline regression tests and CI coverage for source and installed-package execution (89 tests passed locally in all three release-check modes).

**Compatibility:** continue using existing system registries and historical runs. New runs use protocol 2; cross-protocol comparisons are refused. Index aliases remain available. Scripts consuming structured CLI output should pass `--format json`. No automatic migration of older storage or historical evidence takes place.

**Limitations:** static and model-assisted evidence collection is not proof of production behavior, exhaustive function discovery, control effectiveness or insurability. API transmission requires operator authorization; export requires explicit human approval. See [TODO.md](TODO.md) for the remaining work.

## 0.2.0

Initial release of the local deterministic evidence backend, run registry, staged discovery/validation, historical queries and approval-gated export.
