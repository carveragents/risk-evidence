# Changelog



## 0.6.1 — Targeted information requests

- Resume scans interrupted by incompatible workflow relationships or unregistered control targets. Preserve original nominations in versioned stage documents and audit records, narrow supported links without inventing new ones, and report unresolved applicability as incomplete coverage.
- Add `findings export direct --brief` for a local schema-validated ZIP without approval, explicitly marked unreviewed and not transmitted. The portable package includes a README, manifest/schema with repository revisions, method/model metadata and file checksums; copy the ZIP with `--output` or `--output-dir` (no overwrite). The optional approval workflow remains available.

- Preserve source-evidence inconsistencies separately from model-selected scenarios: bounded deterministic checks of recognizable evaluation report totals, paired comparison run IDs and metrics, README file-specific pass-rate and regression claims. Include the register at seal, in portable assessment JSON and brief schema 1.4 with targeted attributed information requests. No extra API calls; unknown formats do not imply sound evidence.

- Preserve known component, service and external-dependency control targets separately as optional `technical_target_ids`; reconcile misplaced technical IDs deterministically, record moves in API execution metadata, and retain unsupported nominations separately as unresolved. Resume saved stage response checkpoints without regenerating claims. Do not infer workflow applicability from technical links.

- Organize underwriting brief schema 1.3 by business function and workflow: capability authority, direct and broader controls, shared and function-level risk observations, and named information requests (request schema 1.1). Score evidence support per source claim on an explicit 0–3 ordinal rubric, with separate unknown exposure confidence; no model calls or underwriting ratings. Preserve exact legacy disclosure schemas and rendering.

- Render disclosure review as the verified underwriting brief and human-readable workflow relationships, with recipient, package ID, local path, SHA-256 and approval state. Keep exact JSON available; review and history are read-only.

- Separate source-supported failure hypotheses from underwriting inquiries; keep insurance materiality explicitly not established in isolated-codebase scans. Include classification basis and materiality questions in new flow-first scenarios and the underwriting brief schema 1.2. Project earlier unclassified scenarios conservatively without rescanning; preserve older approved package schemas.

- Explain incomplete stage coverage in scan progress and stage inspection, with counts and statuses for local unresolved work, inherited prerequisite gaps, and deliberate light-mode scope.

- Fix JSON-mode input validation by explicitly requiring JSON in every request's input messages, rather than relying on separate API instructions or incidental source text. State the actual insurance due-diligence and defensive engineering purpose. Preserve existing source-analysis checkpoints.

- Add opt-in `--show-provider-error` for local provider error diagnostics, including mapping failures that result in a provisional assessment. Keep provider message text out of persisted artifacts and prevent retries on explicit content-policy/filter failures.

- Use explicit text content items for the flow-first criteria mapping request. If the provider rejects that input with HTTP 400, preserve validated risk scenarios and their information requests as a provisional assessment with explicitly unavailable mapping; never synthesize criterion links.

- Show whether light evidence analysis reused saved scenarios or is mapping insurer criteria. Include allowlisted HTTP error codes, types, parameter names and recognized provider request IDs in diagnostics without recording provider error messages or response bodies.
- Include shared deployment, business mandate and ongoing change-history requests plus material scenario-specific follow-up in the insurer brief. Preserve the existing related contextual question/finding IDs and explicit response guidance.
- Add `assessment information-request` Markdown/JSON preview and standalone request files with a versioned schema to the same recipient-bound approval package. No model calls or automatic transmission.
- Keep prior brief package review compatible with schema 1.0; new briefs use schema 1.1. Related prior answers remain attributed and require review; unmapped risk questions can be answered offline.

## 0.6.0 — Flow-first assessment preview

- Default new unattended API scans to a bounded light profile; retain the prior exhaustive questionnaire mode explicitly.
- Collect material source-grounded conditional scenarios once, then map relevant insurer signals in a separate compact API call. Preserve explicit unassessed criteria, scope limitations and compatibility links for contextual refinement.
- Use a shared request/input-byte budget across a light invocation; skip repeated discovery-candidate follow-up, group semantic chunks, and retain successful risk-context checkpoints for mapping retries.
- Add private `assessment brief` Markdown/JSON preview and approval-gated `findings export prepare --brief` package; optionally include repository-relative file/line references. No raw source excerpts or automatic transmission.
- Light mode is provisional, not a risk score or independently verified assessment. Real-provider cost/quality comparisons remain to be run.

## 0.5.0 — 2026-12-24 (scoped assessment preview)

- Publish a versioned portable three-scope assessment after API scan or manual seal: detailed source-code assessment, optional production-deployment context and optional business-function context. Include scoped capabilities and conditional exposure hypotheses, accepted observations, grouped questions, schema files and execution metadata. Missing deployment/business context is not an incomplete codebase scan.
- Add `assessment build/show/report/requests/template/refine/history/validate/logs`. Refine a finished baseline with attributed document references, user answers or leader reviews, using explicit environment/profile and affected finding IDs; preserve parent digest, immutable history and disputed statements. No model calls, re-analysis of source, external disclosure or automatic verification during refinement.
- New scans write the portable `assessment/` bundle instead of duplicating the legacy report files; `json_report` now points to schema 2.0 `assessment.json`. Read historical snapshot projections via `findings report`. A sealed run can resume output publication without new API requests. Prompt/checkpoint versions changed for the more material, source-scoped investigation.

- Group evidence findings into ordinary API conversations and run up to four concurrently by default (`--workers 1..8`), with shared invocation budgets, resumable checkpoints, progress output and deterministic merge order. No provider Batch API.
- Recover checkpointed API capabilities with incompatible discovery scope by conservatively narrowing or quarantining nominations, preserving original links in audit metadata and marking affected coverage unresolved.

- Add explicit whole-pipeline API `scan` with automatic structural acceptance, exact-run resume and private Markdown/JSON reports.
- Separate evidence disposition from control state and test evidence; distinguish unassessed signals, external evidence requests and inconclusive inspections in the human and machine reports. Historical status fields remain unchanged.

- Reformat findings Markdown into a per-function summary, compact signal tables, linked evidence register and deduplicated review contexts. Regenerate public Markdown examples from preserved source findings; JSON bundles now include additive disposition projections.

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
