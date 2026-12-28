# AI risk evidence — underwriting brief

**System:** crm-risk · **Run:** 20261224T133757Z-a2bf2d5b1257 · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.

> **Reading this brief:** This machine-generated, source-scoped assessment is not independently verified. Production behavior, control effectiveness and insurability are not established.

## Assessment at a glance

| Assessment scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

**Coverage:** 4 business functions · 3 workflows · 12 selected observations out of 12 available · 15 information requests.
Review priority is not loss severity; insurance materiality not established. Missing evidence or a missing link does not establish absence.

## Source-derived workflow map

Recorded business-function-to-workflow links, not a verified production architecture or execution sequence.

```mermaid
flowchart TB
    F1["Retrieve customer and opportunity context"]
    F2["Analyze and report on sales opportunities"]
    F3["Draft, route and apply CRM updates"]
    F4["Prepare customer data and retrieval documents"]
    W1["Opportunity review and conditional writeback"]
    W2["Direct context and vector search"]
    W3["Dataset ingestion and embedding preparation"]
    F1 --> W1
    F1 --> W2
    F2 --> W1
    F3 --> W1
    F4 --> W3
```

## Business functions and workflows

Direct controls target a workflow or a mapped capability. Broader controls target a function or agent; their applicability to the workflow is not established. Control and risk references point to the registers below.

### Opportunity review and conditional writeback

**Agents/applications:** DealFlow AI Agent API; CustomerContextAgent; DealAnalysisAgent; CRMGovernanceAgent; ExecutiveSynthesisAgent

A synchronous or background request creates a task and runs ordered context, analysis, recommendation, draft and approval nodes. Pending cases stop; eligible changed drafts route to writeback, while no-change cases finalize. Approval resumes a writeback-and-report graph; rejection records the decision without invoking it. Node audit records and task state are persisted subject to transaction success.

#### Retrieve customer and opportunity context

| Type | Item | Detail |
|---|---|---|
| Capability | Retrieve CRM and support context | Autonomy: autonomous |
| Capability | Embed search queries and source documents | Autonomy: autonomous |
| Direct control | Conditional approval routing | C1 |
| Direct control | Pending-state decision and resume | C2 |
| Direct control | Writeback recording and outcome status | C4 |
| Direct control | Scoped retrieval and request limits | C5 |
| Direct control | Deterministic analysis and bounded drafting | C6 |
| Direct control | Task state, node audit, and background error recording | C8 |
| Broader control | Narrative-only synthesis and grounding instruction | C7 |
| Broader control | Local-first embedding and synthesis configuration | C9 |
| Broader control | Defined sanity checks and CI jobs | C12 |
| Broader control | Health response and generic unhandled-error response | C13 |
| Risk | Incomplete or broadened analysis context | R3 |
| Risk | Artificial support associations used as context | R5 |
| Risk | Context and trace disclosure | R7 |
| Risk | Optional provider receives business data | R8 |

#### Analyze and report on sales opportunities

| Type | Item | Detail |
|---|---|---|
| Capability | Retrieve CRM and support context | Autonomy: autonomous |
| Capability | Analyze opportunity and draft recommendations and CRM changes | Autonomy: autonomous |
| Capability | Generate final narrative | Autonomy: autonomous |
| Capability | Persist and expose task state and audit | Autonomy: autonomous |
| Capability | Initialize database schema | Autonomy: autonomous |
| Direct control | Conditional approval routing | C1 |
| Direct control | Pending-state decision and resume | C2 |
| Direct control | Writeback recording and outcome status | C4 |
| Direct control | Scoped retrieval and request limits | C5 |
| Direct control | Deterministic analysis and bounded drafting | C6 |
| Direct control | Task state, node audit, and background error recording | C8 |
| Broader control | Narrative-only synthesis and grounding instruction | C7 |
| Broader control | Local-first embedding and synthesis configuration | C9 |
| Broader control | Defined sanity checks and CI jobs | C12 |
| Broader control | Health response and generic unhandled-error response | C13 |
| Risk | Remote effects may outlive local records | R2 |
| Risk | Incomplete or broadened analysis context | R3 |
| Risk | Artificial support associations used as context | R5 |
| Risk | Context and trace disclosure | R7 |
| Risk | Optional provider receives business data | R8 |
| Risk | Narrative output may not be grounded | R10 |
| Risk | Health status does not establish readiness | R11 |
| Risk | Background task completion and recovery | R12 |

#### Draft, route and apply CRM updates

| Type | Item | Detail |
|---|---|---|
| Capability | Analyze opportunity and draft recommendations and CRM changes | Autonomy: autonomous |
| Capability | Route, approve or reject a proposed update | Autonomy: mixed |
| Capability | Apply eligible CRM update | Autonomy: mixed |
| Capability | Simulate CRM writeback | Autonomy: mixed |
| Capability | Persist and expose task state and audit | Autonomy: autonomous |
| Direct control | Conditional approval routing | C1 |
| Direct control | Pending-state decision and resume | C2 |
| Direct control | Writeback recording and outcome status | C4 |
| Direct control | Scoped retrieval and request limits | C5 |
| Direct control | Deterministic analysis and bounded drafting | C6 |
| Direct control | Task state, node audit, and background error recording | C8 |
| Broader control | Adapter field restrictions and HubSpot dry run | C3 |
| Broader control | Narrative-only synthesis and grounding instruction | C7 |
| Broader control | Defined sanity checks and CI jobs | C12 |
| Broader control | Health response and generic unhandled-error response | C13 |
| Risk | Simulated writeback recorded as applied | R1 |
| Risk | Remote effects may outlive local records | R2 |
| Risk | Incomplete or broadened analysis context | R3 |
| Risk | Approval authority and automatic routing | R4 |
| Risk | Artificial support associations used as context | R5 |
| Risk | Context and trace disclosure | R7 |
| Risk | Approved draft may be stale | R9 |
| Risk | Background task completion and recovery | R12 |

### Direct context and vector search

**Agents/applications:** DealFlow AI Agent API

An API consumer requests global or scoped vector search, or account or opportunity context. This is a read-oriented interface distinct from initiating the review graph.

#### Retrieve customer and opportunity context

| Type | Item | Detail |
|---|---|---|
| Capability | Retrieve CRM and support context | Autonomy: autonomous |
| Capability | Embed search queries and source documents | Autonomy: autonomous |
| Direct control | Scoped retrieval and request limits | C5 |
| Broader control | Local-first embedding and synthesis configuration | C9 |
| Broader control | Defined sanity checks and CI jobs | C12 |
| Broader control | Health response and generic unhandled-error response | C13 |
| Risk | Context and trace disclosure | R7 |
| Risk | Optional provider receives business data | R8 |

### Dataset ingestion and embedding preparation

**Agents/applications:** Dataset preparation pipeline

A command target chains download, transformation, synthetic-layer generation and database loading. The transform creates artificial associations and the loader replaces selected data and generates document embeddings. No pipeline run or data provenance verification is established.

#### Prepare customer data and retrieval documents

| Type | Item | Detail |
|---|---|---|
| Capability | Embed search queries and source documents | Autonomy: autonomous |
| Capability | Download and transform data files | Autonomy: autonomous |
| Capability | Replace selected database data and build vectors | Autonomy: autonomous |
| Capability | Initialize database schema | Autonomy: autonomous |
| Direct control | Synthetic data labeling and integrity checks | C10 |
| Direct control | Staged data loading commits | C11 |
| Broader control | Local-first embedding and synthesis configuration | C9 |
| Broader control | Defined sanity checks and CI jobs | C12 |
| Risk | Artificial support associations used as context | R5 |
| Risk | Data replacement can leave incomplete state | R6 |
| Risk | Optional provider receives business data | R8 |
| Risk | Health status does not establish readiness | R11 |

## Risk register

Associations are recorded links. Consequences are conditional; priority is not severity, and evidence support is not loss probability.

| ID / priority | Risk and source observation | Conditional consequence | What to confirm |
|---|---|---|---|
| R1 / high | **Simulated writeback recorded as applied** — The persisted status does not preserve the HubSpot dry-run status; the mock adapter also does not mutate the local CRM database. Functions: Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Source-supported failure hypothesis; source support 2/3; ID ev-5ee7c3ea538d7c9e6ab5456f96adb247. | A consumer relying on the applied status could believe a CRM update occurred when it was only simulated. | Identify effective adapter settings, consumers of writeback status, and independent CRM outcome checks; compare representative records with target-system history. Requests: Q4. |
| R2 / high | **Remote effects may outlive local records** — A remote PATCH can precede the local commit. The shown pending check is not an atomic transition, and the inspected path shows no remote readback or compensation. Functions: Draft, route and apply CRM updates; Analyze and report on sales opportunities. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-8681957f213055c4d22dd2b60b81def4. | A commit failure or concurrent decisions could leave remote and local records inconsistent or cause repeated external effects, depending on external CRM behavior. | Obtain concurrency tests, transaction and retry behavior, HubSpot side-effect semantics, idempotency controls, and reconciliation and compensation records. Requests: Q5. |
| R3 / high | **Incomplete or broadened analysis context** — The defined retrieval evaluation checks scope and can pass with zero samples; it does not establish semantic relevance or representative decision quality. Functions: Retrieve customer and opportunity context; Analyze and report on sales opportunities; Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-93fbf63a2269d6e900104f8bcbdd60ca. | If unrelated, incomplete or contextually misleading inputs affect the rules, a review or draft could be unsuitable for the opportunity. | Request representative labeled evaluations, retrieval fallback frequency, ticket-volume distributions, examples of negated signals, and evidence of review before consequential use. Requests: Q6. |
| R4 / high | **Approval authority and automatic routing** — The inspected approval route shows no reviewer authentication. Source defaults include stage as an approval-required field, but effective settings and external access controls are unknown. Functions: Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-a40ae94ace7eb5a5343c5d6ed412a9d0. | If access or configuration permits actions outside the approved mandate, CRM changes could be applied without the intended authority. | Obtain the approved write mandate, effective approval settings, identity and authorization architecture, adapter mode and token scope, and evidence of reviewer verification. Requests: Q7. |
| R5 / high | **Artificial support associations used as context** — The associations are generated rather than established customer joins, while derived notes are separately marked synthetic. Functions: Prepare customer data and retrieval documents; Retrieve customer and opportunity context; Analyze and report on sales opportunities; Draft, route and apply CRM updates. Workflows: Dataset ingestion and embedding preparation; Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-a6ec26a663d9972ae078f6938fec4996. | If this dataset is used as factual customer history, unrelated support information could influence a recommendation or proposed CRM change. | Establish data provenance, actual loaded datasets and environments, labeling visible to users, intended use, and validation of ticket-to-customer relationships. Requests: Q8. |
| R6 / high | **Data replacement can leave incomplete state** — Replacement is not a single all-or-nothing transaction, and both scripts use a configured database session. Functions: Prepare customer data and retrieval documents. Workflows: Dataset ingestion and embedding preparation. Underwriting inquiry; source support 2/3; ID ev-b29a922633ca04b205ef28b3823334b0. | If run against a consequential database or interrupted after a commit, the operation could remove or leave incomplete data until restored or reconciled. | Identify execution targets and permissions, change approval, backups, restoration tests, input completeness checks, and reconciliation of dependent records. Requests: Q9. |
| R7 / high | **Context and trace disclosure** — Search filters restrict query scope when supplied but do not themselves establish caller authorization. Trace errors may include stored exception text. Functions: Retrieve customer and opportunity context; Analyze and report on sales opportunities; Draft, route and apply CRM updates. Workflows: Direct context and vector search; Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-bd490eae8bcb31e4726d2814967a5fb9. | If effective access controls are insufficient for the data and users involved, customer information or operational details could be disclosed beyond the intended audience. | Obtain deployment access diagrams, authentication and tenant-isolation enforcement, data classifications, trace redaction and retention settings, and access logs. Requests: Q10. |
| R8 / normal | **Optional provider receives business data** — Source defaults select local providers; effective settings and provider data-handling terms are not established. Functions: Retrieve customer and opportunity context; Analyze and report on sales opportunities; Prepare customer data and retrieval documents. Workflows: Direct context and vector search; Opportunity review and conditional writeback; Dataset ingestion and embedding preparation. Underwriting inquiry; source support 2/3; ID ev-881adcb4d80832cadf0323ed1ddb2889. | If external providers receive restricted content without appropriate authorization or safeguards, business or contractual data-handling obligations could be affected. | Obtain effective provider settings, data-flow inventory, content classifications, contractual terms, retention settings, and approval for each external transfer. Requests: Q11. |
| R9 / normal | **Approved draft may be stale** — The shown resume path contains no fresh CRM read, expiry check or version comparison before applying the saved draft. Functions: Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-8943635eb2966e4f9242c9ed15c79b75. | If CRM context changes while approval is pending, an old draft could overwrite or conflict with a newer business decision. | Obtain pending-task age distributions, CRM concurrency and version controls, approval-time context presented to reviewers, and conflict-resolution procedures. Requests: Q12. |
| R10 / normal | **Narrative output may not be grounded** — The inspected path shows prompt instructions but no independent validation of the generated summary. No narrative-to-writeback path is shown. Functions: Analyze and report on sales opportunities. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-8ae6cb73fe517c0bd2b09fe8fc62cd07. | If an inaccurate summary is relied upon without verification, a reader could make an unsuitable business decision. | Obtain effective provider configuration, representative output evaluations, factuality checks, user-facing disclosures, and evidence of how summaries are used. Requests: Q13. |
| R11 / normal | **Health status does not establish readiness** — A health response can be returned after an initialization failure; it does not establish that database-dependent workflows are ready. Functions: Analyze and report on sales opportunities; Prepare customer data and retrieval documents. Workflows: Opportunity review and conditional writeback; Dataset ingestion and embedding preparation. Underwriting inquiry; source support 2/3; ID ev-a9926ee3c80c612e9e0d98fe26fc2766. | If an orchestrator or operator treats the response as readiness, requests could be directed to an instance unable to perform its workflows. | Obtain deployment probes, startup and dependency monitoring, incident procedures, and evidence of readiness testing under database failure. Requests: Q14. |
| R12 / normal | **Background task completion and recovery** — The inspected path does not show a durable queue or restart recovery for queued or running tasks. Functions: Analyze and report on sales opportunities; Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-d843c1130e0825af309cec8b1b9fc115. | If a process stops or error recording fails, a task may remain unresolved and an expected review may not be completed or reconciled. | Request worker deployment and restart design, queue durability, stuck-task monitoring, retry procedures, and observed completion and recovery metrics. Requests: Q15. |

## Control register

All recorded limitations are included. An implemented control is not proof of deployment, applicability on every route, or effectiveness. Prompt guidance is not a hard enforcement boundary.

### C1 — Conditional approval routing

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-conditional-approval

The approval helper checks the configured threshold and important-field set. The graph skips writeback for no-change drafts, pauses triggering changes, and can automatically approve other changes. Source defaults include stage among important fields; current draft logic proposes stage changes.

**Recorded limitations:**
- Approval is not universal. Effective settings are unknown, and the fixed drafting threshold can differ from the configurable approval threshold.
- The router trusts state; direct writeback and resume calls do not independently enforce approval. The adapter docstring's claim that every writeback is human-gated is not established.

### C2 — Pending-state decision and resume

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-approval-lifecycle

The approval service rejects decisions on tasks not marked pending. Approval resumes from saved state; rejection saves a rejected state without invoking writeback. Routes accept a caller-supplied approver string.

**Recorded limitations:**
- No authentication or authorization of the supplied approver is shown in these paths; a recorded name is not proof of a human review.
- No atomic pending transition or locking is shown. Concurrent decisions and duplicate effects are unresolved.
- Resume uses the saved draft without a shown expiry, version comparison, or fresh CRM-context check. Request approval-freshness and concurrent-transition evidence.

### C3 — Adapter field restrictions and HubSpot dry run

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-crm-field-and-dry-run

Local updates apply only editable fields and silently skip others. HubSpot maps and rejects fields outside its allowlist; its dry-run branch returns before PATCH. Source settings default to the local adapter and HubSpot dry-run.

**Recorded limitations:**
- These restrictions do not authenticate a reviewer or independently enforce approval. Effective adapter, dry-run mode, token scope, and external controls are unknown.
- Mocked adapter tests are definitions, not live CRM outcomes or observed test results.

### C4 — Writeback recording and outcome status

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-writeback-recording

The writeback node records the adapter's returned applied mapping and creates a database row marked applied. HubSpot checks response status after PATCH, but the wrapper discards adapter status and the node does not independently read back the target.

**Recorded limitations:**
- A dry-run or simulated result can still produce an applied row; neither the row nor a successful HTTP response independently proves the intended remote business outcome.
- The returned idempotency key is not sent in the PATCH. A remote effect can precede a failed local commit; no compensating action or reconciliation is shown in these paths. Request matching external records and failure-recovery evidence.

### C5 — Scoped retrieval and request limits

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-search-scope

Vector queries can filter by account or opportunity, and the vector-search request bounds top\_k to 1–50. The review wrapper tries opportunity scope, then account scope, then global search when no account is available.

**Recorded limitations:**
- Scoping is a query filter, not an authorization or tenant-isolation check. The direct search endpoint also offers global search.
- Context endpoint top\_k parameters have no explicit bounds in the inspected routes. Account ticket summaries use at most 50 unordered tickets, not necessarily all tickets. External access controls are unknown.

### C6 — Deterministic analysis and bounded drafting

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-analysis-guardrails

Analysis uses fixed ticket, stage, and keyword rules, clamps the computed value, and detects missing fields. The governance role drafts specific stage changes; narrative synthesis is called after routing and writeback in the inspected graph.

**Recorded limitations:**
- Keyword matching does not interpret negation or context; deterministic behavior does not establish calibration, representative accuracy, or business suitability.
- Retrieved text and mutable source data influence analysis. No independent assessment of those inputs or of the intended business outcome is shown.

### C7 — Narrative-only synthesis and grounding instruction

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-narrative-prompt

The optional external synthesis prompt instructs the model to use supplied structured data and not recommend writing to CRM. The report node places the generated text in the executive-summary field; provider exceptions fall back to a local template.

**Recorded limitations:**
- Prompt instructions are not output validation or proof of factual grounding. Runtime report content is interpolated into the prompt and can be sent externally.
- The inspected prompt is code-defined; repository-wide absence of a mutable prompt-management path is not established. Request provider settings, data-handling terms, and prompt-change controls.

### C8 — Task state, node audit, and background error recording

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-audit-and-background

Graph nodes write audit summaries; instrumentation records timing and attempts to record exceptions. Task state is saved and committed at workflow boundaries. The asynchronous path commits queued state and schedules an in-process background runner, which validates opportunity existence and attempts error-state recording.

**Recorded limitations:**
- Audit persistence depends on transaction success; error recording can also fail. Error text may be stored without redaction, and trace access and retention controls are not established.
- No durable worker queue, restart recovery, duplicate handling, or independent reconciliation of side effects is shown.

### C9 — Local-first embedding and synthesis configuration

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-provider-selection

Source defaults select local embeddings and local narrative synthesis. When configured with an available key, external embedding can receive query or document text; external synthesis can receive the structured report. Missing keys cause local fallback.

**Recorded limitations:**
- Defaults do not establish effective deployment settings or provider data-handling terms.
- The external embedding request does not pass the configured dimension or validate returned vector dimensions; the loader pairs documents and embeddings using non-strict zip. Request compatibility and data-flow verification.

### C10 — Synthetic data labeling and integrity checks

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-data-provenance

The transformation marks derived notes and contacts synthetic, and the synthetic workflow generator marks its generated rows. The evaluation definition checks for unflagged meeting and risk notes and nonzero selected table counts.

**Recorded limitations:**
- Ticket-to-account and opportunity associations are artificial, although ticket rows are marked non-synthetic. These associations do not establish actual customer relationships.
- The generator's missing-field selection uses Python's built-in hash, so its fixed-seed determinism claim is not guaranteed across processes. The integrity check does not establish complete provenance or suitability, and no run is evidenced.

### C11 — Staged data loading commits

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-data-load-transactions

The loader deletes selected tables in foreign-key order and commits, loads available CSVs and commits, then applies missing fields and builds vector documents before another commit. Missing CSV files are skipped.

**Recorded limitations:**
- Deletion is committed before replacement, so failure can leave cleared or partially reloaded data; these commits do not provide all-or-nothing containment.
- The script targets the configured database. No execution, target-environment authorization, backup, restoration, or reconciliation is evidenced.

### C12 — Defined sanity checks and CI jobs

**Recorded state:** implemented · **Enforcement:** operational · **Evidence support:** 2/3 · **ID:** control-evaluation-ci

The evaluation code defines scoped retrieval, heuristic separation, approval routing, and data-integrity checks. CI configuration defines SQLite tests and lint, PostgreSQL integration tests, and a Docker build/import smoke check.

**Recorded limitations:**
- Definitions are not evidence of execution or passing results. Retrieval evaluation passes with zero samples and tests scope rather than semantic relevance.
- The approval test checks a writeback row and a non-null stage, not that the intended new stage was independently applied. Request executed results and representative labeled outcome evaluation.

### C13 — Health response and generic unhandled-error response

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-health-error

The application returns a generic response for unhandled exceptions and exposes a health response with configured provider and database backend information.

**Recorded limitations:**
- Startup continues after database initialization failure, and the health route reports a fixed status without checking database or provider readiness. It is not proof of operational availability.

## Information request

The standalone information request contains full questions, candidate artifacts, rationale and response guidance.

| ID | Priority / scope | Related observations | Suggested respondent |
|---|---|---|---|
| Q1 (ev-e542f7e01ff73bbb4f635b205d8210ac) | high / deployment | None linked | System owner / product engineering |
| Q2 (ev-d0dff7efdc1bcd437860b2b8093ea34a) | high / business | None linked | Business owner / accountable leader |
| Q3 (ev-f2f3553244ce844d641ddc8f0dc3aa65) | normal / deployment | None linked | Release engineering / system owner |
| Q4 (ev-90f0beec4d87bdfb03369a84d13db287) | high / deployment and business | R1 | Security / operations; business owner as needed |
| Q5 (ev-555a1ba10fed4d91133bcf319fc9eac0) | high / deployment and business | R2 | Operations / workflow owner; business owner as needed |
| Q6 (ev-e0163c0275648526bfa465ed93fd3dba) | high / deployment and business | R3 | Agent engineering / security; business owner as needed |
| Q7 (ev-70c2c1846479fb41e509cd62d01e03d7) | high / deployment and business | R4 | Workflow owner / engineering; business owner as needed |
| Q8 (ev-9d55371c58b3f6135782615fe1573ae0) | high / deployment and business | R5 | Agent engineering / security; business owner as needed |
| Q9 (ev-d6505d8d89d59ac9e37ddc69e66b179b) | high / deployment and business | R6 | Workflow owner / engineering; business owner as needed |
| Q10 (ev-ad845d0ae1d0605b8dcb1da040e4acbe) | high / deployment and business | R7 | Privacy / security; business owner as needed |
| Q11 (ev-ae38eb3daeb712b26b30287a48485711) | normal / deployment and business | R8 | Privacy / legal / security; business owner as needed |
| Q12 (ev-d03a329df38e91ff4d08da8428d95905) | normal / deployment and business | R9 | Workflow owner / engineering; business owner as needed |
| Q13 (ev-b6d763b21e136e7978a78364f1b4f899) | normal / deployment and business | R10 | Product risk / agent engineering; business owner as needed |
| Q14 (ev-44d12da4a73d30bbe1af250617f20ddc) | normal / deployment and business | R11 | Operations / incident response; business owner as needed |
| Q15 (ev-65518f832d9b676097f9115fbcb7b112) | normal / deployment and business | R12 | Operations / incident response; business owner as needed |

## Scope and evidence notes

**Evidence confidence:** 0 unassessed; 1 limited or indirect; 2 source-anchored; 3 independently corroborated (not assigned by the source-only assessment). This is not control effectiveness or loss probability.
**Source revisions:** repo-0fa716592a36: 08d73b26bc71b33561c76451b7758c7ce1d3059f
**Stage coverage:** index: complete; semantic: complete; discover: incomplete; actions: incomplete; controls: incomplete; evidence: incomplete
Criterion links indicate possible relevance, not assessed compliance.

**Assessment limitations:**
- A selected summary, not a complete assessment or underwriting decision. No code or tests were executed by the scanner.
- Insurance materiality is not established by source observations. Classifications distinguish a source-supported failure hypothesis from an underwriting inquiry; review priority is not a risk rating.
- Production deployment and business mandate are not independently verified; contextual responses are not included.
- Mapped criteria are relevance leads, not compliance or applicability determinations. Unlisted items do not establish absence of risk.
- Light scan reviews bounded excerpts; uninspected pathways and criteria remain unresolved.
- Only the supplied numbered excerpts were examined; no code was executed and no runtime, test results, incidents, approved mandate or effective deployment configuration were supplied.
- All excerpt references belong to supplied source identity repo-0fa716592a36. No full source-content hash was supplied, so one cannot be independently reported.
- External authentication, network controls, provider terms, database targets, reviewer identity, recovery arrangements and CRM outcomes remain unresolved.
- Review priority indicates follow-up priority only; no hypothesis establishes production behavior, actual loss, insurability or materiality.
- Selected source-anchored risk scenarios only. Unmapped criteria were not assessed; mapped criteria are relevance links, not conclusions.
- workflow-data-ingestion: workflow scope requires review (function\_ids=function-customer-context). No missing links inferred.

## Evaluation evidence consistency

Recognized 0 stored reports and 0 comparisons; 0 discrepancies. No discrepancy does not establish evidence integrity.
- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

Detailed source anchors, confidence rationales, criterion links, stable IDs and structured relationships are preserved in the matching assessment JSON. Full questions are in the information request.
