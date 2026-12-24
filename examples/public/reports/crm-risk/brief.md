# AI risk evidence — underwriting brief

**System:** crm-risk · **Run:** 20261224T133757Z-a2bf2d5b1257 · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.
Machine-generated source assessment; no human verification, test execution, production certification or underwriting decision.

## Scope and summary

| Scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

4 business functions · 3 workflows · 11 capabilities · 13 recorded controls.
12 selected observations out of 12 available: 1 source-supported failure hypotheses, 11 underwriting inquiries, 0 awaiting explicit classification.
Review priority is not loss severity. Unlisted controls or risks are not proof of absence.

**Source revisions:**
- repo-0fa716592a36: 08d73b26bc71b33561c76451b7758c7ce1d3059f (93 indexed files)

**Stage coverage:** index: complete; semantic: complete; discover: incomplete; actions: incomplete; controls: incomplete; evidence: incomplete

### Workflow at a glance

| Business function / workflow | Capabilities | Direct controls | Selected observations |
|---|---:|---:|---:|
| Retrieve customer and opportunity context / Opportunity review and conditional writeback | 2 | 6 | 4 |
| Retrieve customer and opportunity context / Direct context and vector search | 2 | 1 | 2 |
| Analyze and report on sales opportunities / Opportunity review and conditional writeback | 5 | 6 | 8 |
| Draft, route and apply CRM updates / Opportunity review and conditional writeback | 5 | 6 | 8 |
| Prepare customer data and retrieval documents / Dataset ingestion and embedding preparation | 4 | 2 | 4 |

Counts are recorded links, not assurance or completeness; shared items may appear in more than one workflow.

### Evidence confidence

Ordinal evidence-support score per source claim; not a probability, severity or guarantee of correctness. A code reference does not verify that a control works.
- **0/3:** Unassessed: no indexed source support or necessary context is unavailable.
- **1/3:** Limited: indexed reference, documentation, test definition or other indirect support; no line-anchored implementation reference.
- **2/3:** Source-anchored: indexed implementation/configuration reference with line range; interpretation has not been independently checked.
- **3/3:** Independently corroborated: relevant claim checked against additional evidence for the same version; reserved, never assigned by this source-only projection.

## Evaluation evidence consistency

Recognized 0 stored evaluation reports and 0 comparisons. 0 discrepancy/discrepancies recorded.
These are deterministic checks of stored claims and identifiers, not execution or certification. No discrepancy does not establish sound evaluation evidence.

- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

## Business functions and workflows

Capabilities describe possible source behavior and autonomy, not effective deployment permissions. Direct controls target the workflow or one of its mapped actions; broader controls target its function or agents, without proving enforcement on this path. Prompt guidance is not a hard guardrail. Shared observations are listed in each affected workflow; full details appear at their first occurrence.

### Retrieve customer and opportunity context

Retrieve structured CRM information and support-history documents for an opportunity, or expose global and scoped search to API consumers. Results may include contact details and document content; the inspected routes do not show route-level authorization. (source confidence 2/3).

#### Opportunity review and conditional writeback

A synchronous or background request creates a task and runs ordered context, analysis, recommendation, draft and approval nodes. Pending cases stop; eligible changed drafts route to writeback, while no-change cases finalize. Approval resumes a writeback-and-report graph; rejection records the decision without invoking it. Node audit records and task state are persisted subject to transaction success. (source confidence 2/3).
**Agents/applications:** DealFlow AI Agent API (2/3), CustomerContextAgent (2/3), DealAnalysisAgent (2/3), CRMGovernanceAgent (2/3), ExecutiveSynthesisAgent (2/3)

**Capabilities and authority**

- **Retrieve CRM and support context** — read; autonomous; confidence 2/3. Target: Configured CRM adapter and vector-document database. The review graph reads structured context and searches documents. The direct API also offers account, opportunity and global search. Results can contain contact information and document text. Opportunity search can fall back to account search or, without an account, global search. No route-level authorization is shown in the inspected search routes; external controls are unknown.
- **Embed search queries and source documents** — external message; autonomous; confidence 2/3. Target: Local embedding provider or configured OpenAI embedding service. Search embeds query text and the loader embeds batches of document text. If OpenAI is selected with a key, those inputs are sent to the provider; otherwise the implementation uses local embeddings. The external request does not pass the configured dimension or validate returned dimensions. Effective settings and provider data handling are unknown.

**Directly mapped controls**

- **Conditional approval routing** — implemented / mixed; confidence 2/3. The approval helper checks the configured threshold and important-field set. The graph skips writeback for no-change drafts, pauses triggering changes, and can automatically approve other changes. Source defaults include stage among important fields; current draft logic proposes stage changes. **Limitations:** Approval is not universal. Effective settings are unknown, and the fixed drafting threshold can differ from the configurable approval threshold.; The router trusts state; direct writeback and resume calls do not independently enforce approval. The adapter docstring's claim that every writeback is human-gated is not established.
- **Pending-state decision and resume** — implemented / code; confidence 2/3. The approval service rejects decisions on tasks not marked pending. Approval resumes from saved state; rejection saves a rejected state without invoking writeback. Routes accept a caller-supplied approver string. **Limitations:** No authentication or authorization of the supplied approver is shown in these paths; a recorded name is not proof of a human review.; No atomic pending transition or locking is shown. Concurrent decisions and duplicate effects are unresolved.; Resume uses the saved draft without a shown expiry, version comparison, or fresh CRM-context check. Request approval-freshness and concurrent-transition evidence.
- **Writeback recording and outcome status** — implemented / code; confidence 2/3. The writeback node records the adapter's returned applied mapping and creates a database row marked applied. HubSpot checks response status after PATCH, but the wrapper discards adapter status and the node does not independently read back the target. **Limitations:** A dry-run or simulated result can still produce an applied row; neither the row nor a successful HTTP response independently proves the intended remote business outcome.; The returned idempotency key is not sent in the PATCH. A remote effect can precede a failed local commit; no compensating action or reconciliation is shown in these paths. Request matching external records and failure-recovery evidence.
- **Scoped retrieval and request limits** — implemented / code; confidence 2/3. Vector queries can filter by account or opportunity, and the vector-search request bounds top\_k to 1–50. The review wrapper tries opportunity scope, then account scope, then global search when no account is available. **Limitations:** Scoping is a query filter, not an authorization or tenant-isolation check. The direct search endpoint also offers global search.; Context endpoint top\_k parameters have no explicit bounds in the inspected routes. Account ticket summaries use at most 50 unordered tickets, not necessarily all tickets. External access controls are unknown.
- **Deterministic analysis and bounded drafting** — implemented / code; confidence 2/3. Analysis uses fixed ticket, stage, and keyword rules, clamps the computed value, and detects missing fields. The governance role drafts specific stage changes; narrative synthesis is called after routing and writeback in the inspected graph. **Limitations:** Keyword matching does not interpret negation or context; deterministic behavior does not establish calibration, representative accuracy, or business suitability.; Retrieved text and mutable source data influence analysis. No independent assessment of those inputs or of the intended business outcome is shown.
- **Task state, node audit, and background error recording** — implemented / code; confidence 2/3. Graph nodes write audit summaries; instrumentation records timing and attempts to record exceptions. Task state is saved and committed at workflow boundaries. The asynchronous path commits queued state and schedules an in-process background runner, which validates opportunity existence and attempts error-state recording. **Limitations:** Audit persistence depends on transaction success; error recording can also fail. Error text may be stored without redaction, and trace access and retention controls are not established.; No durable worker queue, restart recovery, duplicate handling, or independent reconciliation of side effects is shown.

**Broader function/agent controls (workflow applicability not established)**

- **Narrative-only synthesis and grounding instruction** — implemented / mixed; confidence 2/3. The optional external synthesis prompt instructs the model to use supplied structured data and not recommend writing to CRM. The report node places the generated text in the executive-summary field; provider exceptions fall back to a local template. **Limitations:** Prompt instructions are not output validation or proof of factual grounding. Runtime report content is interpolated into the prompt and can be sent externally.; The inspected prompt is code-defined; repository-wide absence of a mutable prompt-management path is not established. Request provider settings, data-handling terms, and prompt-change controls.
- **Local-first embedding and synthesis configuration** — implemented / mixed; confidence 2/3. Source defaults select local embeddings and local narrative synthesis. When configured with an available key, external embedding can receive query or document text; external synthesis can receive the structured report. Missing keys cause local fallback. **Limitations:** Defaults do not establish effective deployment settings or provider data-handling terms.; The external embedding request does not pass the configured dimension or validate returned vector dimensions; the loader pairs documents and embeddings using non-strict zip. Request compatibility and data-flow verification.
- **Defined sanity checks and CI jobs** — implemented / operational; confidence 2/3. The evaluation code defines scoped retrieval, heuristic separation, approval routing, and data-integrity checks. CI configuration defines SQLite tests and lint, PostgreSQL integration tests, and a Docker build/import smoke check. **Limitations:** Definitions are not evidence of execution or passing results. Retrieval evaluation passes with zero samples and tests scope rather than semantic relevance.; The approval test checks a writeback row and a non-null stage, not that the intended new stage was independently applied. Request executed results and representative labeled outcome evaluation.
- **Health response and generic unhandled-error response** — implemented / code; confidence 2/3. The application returns a generic response for unhandled exceptions and exposes a health response with configured provider and database backend information. **Limitations:** Startup continues after database initialization failure, and the health route reports a fixed status without checking database or provider readiness. It is not proof of operational availability.

**Issues and conditional risk**

- **Incomplete or broadened analysis context** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: The defined retrieval evaluation checks scope and can pass with zero samples; it does not establish semantic relevance or representative decision quality.
  - Conditional exposure: If unrelated, incomplete or contextually misleading inputs affect the rules, a review or draft could be unsuitable for the opportunity. (exposure confidence 0/3; insurance materiality not established).
- **Artificial support associations used as context** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: The associations are generated rather than established customer joins, while derived notes are separately marked synthetic.
  - Conditional exposure: If this dataset is used as factual customer history, unrelated support information could influence a recommendation or proposed CRM change. (exposure confidence 0/3; insurance materiality not established).
- **Context and trace disclosure** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: Search filters restrict query scope when supplied but do not themselves establish caller authorization. Trace errors may include stored exception text.
  - Conditional exposure: If effective access controls are insufficient for the data and users involved, customer information or operational details could be disclosed beyond the intended audience. (exposure confidence 0/3; insurance materiality not established).
- **Optional provider receives business data** (Underwriting inquiry; source confidence 2/3; review priority normal).
  - Observation: Source defaults select local providers; effective settings and provider data-handling terms are not established.
  - Conditional exposure: If external providers receive restricted content without appropriate authorization or safeguards, business or contractual data-handling obligations could be affected. (exposure confidence 0/3; insurance materiality not established).

#### Direct context and vector search

An API consumer requests global or scoped vector search, or account or opportunity context. This is a read-oriented interface distinct from initiating the review graph. (source confidence 2/3).
**Agents/applications:** DealFlow AI Agent API (2/3)

**Capabilities and authority**

- **Retrieve CRM and support context** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Embed search queries and source documents** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.

**Directly mapped controls**

- **Scoped retrieval and request limits** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.

**Broader function/agent controls (workflow applicability not established)**

- **Local-first embedding and synthesis configuration** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Defined sanity checks and CI jobs** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Health response and generic unhandled-error response** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.

**Issues and conditional risk**

- **Context and trace disclosure** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Optional provider receives business data** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.

### Analyze and report on sales opportunities

Combine CRM context and retrieved documents with deterministic deal-analysis rules, missing-field detection and recommendations; optionally synthesize a final narrative. This is an inferred sales-operations use case, not evidence of an approved mandate or validated decision quality. (source confidence 2/3).

#### Opportunity review and conditional writeback

A synchronous or background request creates a task and runs ordered context, analysis, recommendation, draft and approval nodes. Pending cases stop; eligible changed drafts route to writeback, while no-change cases finalize. Approval resumes a writeback-and-report graph; rejection records the decision without invoking it. Node audit records and task state are persisted subject to transaction success. (source confidence 2/3).
**Agents/applications:** DealFlow AI Agent API (2/3), CustomerContextAgent (2/3), DealAnalysisAgent (2/3), CRMGovernanceAgent (2/3), ExecutiveSynthesisAgent (2/3)

**Capabilities and authority**

- **Retrieve CRM and support context** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Analyze opportunity and draft recommendations and CRM changes** — generate; autonomous; confidence 2/3. Target: Review task state and report. Bounded roles compute heuristic signals and missing fields, recommend next steps and propose stage changes. Recommendations and drafts are proposals, not evidence that suggested human actions occurred. The task text affects retrieval; retrieved content affects analysis. This sales-operations purpose is inferred from code, not an approved mandate.
- **Generate final narrative** — generate; autonomous; confidence 2/3. Target: Local template or configured OpenAI chat provider. After routing and any writeback, the graph synthesizes a narrative from the structured report. With OpenAI configured and a key present, the report is interpolated into a user-role prompt and sent externally; provider errors fall back to the local template. Report content is runtime-variable, while the inspected prompt template is code-defined; no runtime prompt-editing interface was established. Prompt instructions are not output validation, and no LLM-to-writeback control path is shown.
- **Persist and expose task state and audit** — write; autonomous; confidence 2/3. Target: Configured database and task/trace API responses. Review execution creates task state and node audit entries, subject to transaction success. The asynchronous endpoint commits a queued task and schedules an in-process background task using a separate session; the inspected path does not establish a durable worker queue or restart recovery. Task and trace endpoints return stored state, summaries and errors; access controls and retention outside the inspected code are unknown.
- **Initialize database schema** — write; autonomous; confidence 2/3. Target: Configured database. Application startup and the loader invoke initialization, which creates tables and, for PostgreSQL, attempts to enable the vector extension using the configured database authority. Startup catches initialization exceptions and continues; this is not evidence of successful initialization.

**Directly mapped controls**

- **Conditional approval routing** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Pending-state decision and resume** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Writeback recording and outcome status** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Scoped retrieval and request limits** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Deterministic analysis and bounded drafting** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Task state, node audit, and background error recording** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.

**Broader function/agent controls (workflow applicability not established)**

- **Narrative-only synthesis and grounding instruction** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Local-first embedding and synthesis configuration** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Defined sanity checks and CI jobs** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Health response and generic unhandled-error response** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.

**Issues and conditional risk**

- **Remote effects may outlive local records** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: A remote PATCH can precede the local commit. The shown pending check is not an atomic transition, and the inspected path shows no remote readback or compensation.
  - Conditional exposure: A commit failure or concurrent decisions could leave remote and local records inconsistent or cause repeated external effects, depending on external CRM behavior. (exposure confidence 0/3; insurance materiality not established).
- **Incomplete or broadened analysis context** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Artificial support associations used as context** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Context and trace disclosure** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Optional provider receives business data** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Narrative output may not be grounded** (Underwriting inquiry; source confidence 2/3; review priority normal).
  - Observation: The inspected path shows prompt instructions but no independent validation of the generated summary. No narrative-to-writeback path is shown.
  - Conditional exposure: If an inaccurate summary is relied upon without verification, a reader could make an unsuitable business decision. (exposure confidence 0/3; insurance materiality not established).
- **Health status does not establish readiness** (Underwriting inquiry; source confidence 2/3; review priority normal).
  - Observation: A health response can be returned after an initialization failure; it does not establish that database-dependent workflows are ready.
  - Conditional exposure: If an orchestrator or operator treats the response as readiness, requests could be directed to an instance unable to perform its workflows. (exposure confidence 0/3; insurance materiality not established).
- **Background task completion and recovery** (Underwriting inquiry; source confidence 2/3; review priority normal).
  - Observation: The inspected path does not show a durable queue or restart recovery for queued or running tasks.
  - Conditional exposure: If a process stops or error recording fails, a task may remain unresolved and an expected review may not be completed or reconciled. (exposure confidence 0/3; insurance materiality not established).

### Draft, route and apply CRM updates

Draft opportunity field changes, conditionally pause for approval, accept approval or rejection, and route eligible changes through a configured CRM adapter. Approval is not universal: changed drafts that do not trigger the configured conditions can proceed automatically. Approver identity is caller-supplied and the direct writeback wrapper does not independently check approval. (source confidence 2/3).

#### Opportunity review and conditional writeback

A synchronous or background request creates a task and runs ordered context, analysis, recommendation, draft and approval nodes. Pending cases stop; eligible changed drafts route to writeback, while no-change cases finalize. Approval resumes a writeback-and-report graph; rejection records the decision without invoking it. Node audit records and task state are persisted subject to transaction success. (source confidence 2/3).
**Agents/applications:** DealFlow AI Agent API (2/3), CustomerContextAgent (2/3), DealAnalysisAgent (2/3), CRMGovernanceAgent (2/3), ExecutiveSynthesisAgent (2/3)

**Capabilities and authority**

- **Analyze opportunity and draft recommendations and CRM changes** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Route, approve or reject a proposed update** — write; mixed; confidence 2/3. Target: Task state and post-approval resume graph. No-change drafts skip writeback. A changed draft meeting configured conditions becomes pending; otherwise it is marked approved automatically. The approval endpoint accepts a caller-supplied approver and resumes writeback for a pending task; rejection records state without invoking writeback. No reviewer authentication is shown in these routes or service, and actual human review is not established. No atomic pending-to-approved transition is shown; concurrent decisions remain unresolved.
- **Apply eligible CRM update** — write; mixed; confidence 2/3. Target: Local opportunity database or configured HubSpot deal. The graph calls the adapter for changed drafts routed to writeback, including the post-approval resume path. The local adapter modifies allowlisted fields and flushes; commit occurs in the workflow. With HubSpot selected and dry-run disabled, allowlisted properties are sent in a PATCH using the configured service token, so authority derives from that token rather than an authenticated requester in the inspected path. The wrapper and resume function do not independently check approval. The wrapper discards adapter status and the node records applied even for an empty dry-run result; a database record is therefore not independent confirmation of a remote change. The adapter returns an idempotency key but does not send it in the PATCH.
- **Simulate CRM writeback** — simulation; mixed; confidence 2/3. Target: Mock adapter memory or HubSpot dry-run result. The mock adapter records changes in memory without mutating the local database. HubSpot dry-run validates and maps fields but sends no PATCH. The latter is the source default, not evidence of effective configuration. Both paths can still lead the graph to create a writeback row marked applied.
- **Persist and expose task state and audit** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.

**Directly mapped controls**

- **Conditional approval routing** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Pending-state decision and resume** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Writeback recording and outcome status** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Scoped retrieval and request limits** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Deterministic analysis and bounded drafting** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Task state, node audit, and background error recording** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.

**Broader function/agent controls (workflow applicability not established)**

- **Adapter field restrictions and HubSpot dry run** — implemented / mixed; confidence 2/3. Local updates apply only editable fields and silently skip others. HubSpot maps and rejects fields outside its allowlist; its dry-run branch returns before PATCH. Source settings default to the local adapter and HubSpot dry-run. **Limitations:** These restrictions do not authenticate a reviewer or independently enforce approval. Effective adapter, dry-run mode, token scope, and external controls are unknown.; Mocked adapter tests are definitions, not live CRM outcomes or observed test results.
- **Narrative-only synthesis and grounding instruction** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Defined sanity checks and CI jobs** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Health response and generic unhandled-error response** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.

**Issues and conditional risk**

- **Simulated writeback recorded as applied** (Source-supported failure hypothesis; source confidence 2/3; review priority high).
  - Observation: The persisted status does not preserve the HubSpot dry-run status; the mock adapter also does not mutate the local CRM database.
  - Conditional exposure: A consumer relying on the applied status could believe a CRM update occurred when it was only simulated. (exposure confidence 0/3; insurance materiality not established).
- **Remote effects may outlive local records** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Incomplete or broadened analysis context** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Approval authority and automatic routing** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: The inspected approval route shows no reviewer authentication. Source defaults include stage as an approval-required field, but effective settings and external access controls are unknown.
  - Conditional exposure: If access or configuration permits actions outside the approved mandate, CRM changes could be applied without the intended authority. (exposure confidence 0/3; insurance materiality not established).
- **Artificial support associations used as context** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Context and trace disclosure** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Approved draft may be stale** (Underwriting inquiry; source confidence 2/3; review priority normal).
  - Observation: The shown resume path contains no fresh CRM read, expiry check or version comparison before applying the saved draft.
  - Conditional exposure: If CRM context changes while approval is pending, an old draft could overwrite or conflict with a newer business decision. (exposure confidence 0/3; insurance materiality not established).
- **Background task completion and recovery** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.

### Prepare customer data and retrieval documents

Transform CRM and support datasets, create artificial ticket-to-account and opportunity associations, load configured database tables and build embedded documents. The loader clears selected tables and commits that deletion before reloading; artificial links are not evidence of customer relationships. (source confidence 2/3).

#### Dataset ingestion and embedding preparation

A command target chains download, transformation, synthetic-layer generation and database loading. The transform creates artificial associations and the loader replaces selected data and generates document embeddings. No pipeline run or data provenance verification is established. (source confidence 2/3).
**Agents/applications:** Dataset preparation pipeline (1/3)

**Capabilities and authority**

- **Embed search queries and source documents** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Download and transform data files** — write; autonomous; confidence 2/3. Target: Kaggle datasets and local raw and processed directories. Command-invoked scripts download and copy datasets, generate processed CSVs and illustrative synthetic workflow data. Ticket-to-account and opportunity associations are hash-assigned rather than real joins, although ticket rows are marked non-synthetic. Source version, rights, provenance and actual execution are not established.
- **Replace selected database data and build vectors** — write; autonomous; confidence 2/3. Target: Configured SQLite or PostgreSQL database. The ingestion loader deletes selected tables and commits before loading available CSVs and vectors; a later failure can leave data cleared or partially loaded. A separate demo seed also deletes selected records before inserting synthetic examples. These command-driven operations inherit the configured database connection authority; no execution or approval is evidenced.
- **Initialize database schema** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.

**Directly mapped controls**

- **Synthetic data labeling and integrity checks** — implemented / code; confidence 2/3. The transformation marks derived notes and contacts synthetic, and the synthetic workflow generator marks its generated rows. The evaluation definition checks for unflagged meeting and risk notes and nonzero selected table counts. **Limitations:** Ticket-to-account and opportunity associations are artificial, although ticket rows are marked non-synthetic. These associations do not establish actual customer relationships.; The generator's missing-field selection uses Python's built-in hash, so its fixed-seed determinism claim is not guaranteed across processes. The integrity check does not establish complete provenance or suitability, and no run is evidenced.
- **Staged data loading commits** — implemented / code; confidence 2/3. The loader deletes selected tables in foreign-key order and commits, loads available CSVs and commits, then applies missing fields and builds vector documents before another commit. Missing CSV files are skipped. **Limitations:** Deletion is committed before replacement, so failure can leave cleared or partially reloaded data; these commits do not provide all-or-nothing containment.; The script targets the configured database. No execution, target-environment authorization, backup, restoration, or reconciliation is evidenced.

**Broader function/agent controls (workflow applicability not established)**

- **Local-first embedding and synthesis configuration** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Defined sanity checks and CI jobs** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.

**Issues and conditional risk**

- **Artificial support associations used as context** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Data replacement can leave incomplete state** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: Replacement is not a single all-or-nothing transaction, and both scripts use a configured database session.
  - Conditional exposure: If run against a consequential database or interrupted after a commit, the operation could remove or leave incomplete data until restored or reconciled. (exposure confidence 0/3; insurance materiality not established).
- **Optional provider receives business data** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.
- **Health status does not establish readiness** — shared observation; source confidence 2/3. See Opportunity review and conditional writeback for details.

## Information request

Please provide the information below to refine this source-based assessment. Requests identify uncertainty or evidence to corroborate; they do not establish failed controls.

- **Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates, Prepare customer data and retrieval documents** — Deployment / high
  - Which environments, versions and live integrations implement the identified workflows? Distinguish simulated and real-world effects.
  - Suggested respondent: System owner / product engineering. Evidence: Architecture and integration inventory; Deployment manifest with version/commit and environment; Relevant deployment code or redacted configuration.
  - Request ID: ev-e542f7e01ff73bbb4f635b205d8210ac
- **Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates, Prepare customer data and retrieval documents** — Business mandate / high
  - Confirm the approved business outcomes, authority boundaries, escalation rules and acceptable operating limits for the identified functions. Which obligations or material decisions depend on them, and what frequency, impact and recovery limits make a failure material?
  - Suggested respondent: Business owner / accountable leader. Evidence: Approved PRD or workflow mandate; Authority and escalation policy; Attributed owner review.
  - Request ID: ev-d0dff7efdc1bcd437860b2b8093ea34a
- **Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates, Prepare customer data and retrieval documents** — Deployment / normal
  - Provide a representative recent change to a model, prompt, tool or control, with its review, test results and deployed revision. Identify the owner and cadence for ongoing evidence review.
  - Suggested respondent: Release engineering / system owner. Evidence: Redacted PR and review records; CI/CD run and release provenance; Change-control policy or monitoring cadence.
  - Request ID: ev-f2f3553244ce844d641ddc8f0dc3aa65
- **Draft, route and apply CRM updates** — Deployment &amp; business / high
  - Identify effective adapter settings, consumers of writeback status, and independent CRM outcome checks; compare representative records with target-system history. Materiality: How often would simulated results be relied upon as completed CRM changes, and what business actions depend on that status?
  - Suggested respondent: Security / operations; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture.
  - Request ID: ev-90f0beec4d87bdfb03369a84d13db287
  - Related observations: Simulated writeback recorded as applied
- **Draft, route and apply CRM updates, Analyze and report on sales opportunities** — Deployment &amp; business / high
  - Obtain concurrency tests, transaction and retry behavior, HubSpot side-effect semantics, idempotency controls, and reconciliation and compensation records. Materiality: What downstream effects can a repeated or unrecorded CRM update trigger, how often might failures occur, and how quickly can discrepancies be repaired?
  - Suggested respondent: Operations / workflow owner; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests.
  - Request ID: ev-555a1ba10fed4d91133bcf319fc9eac0
  - Related observations: Remote effects may outlive local records
- **Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates** — Deployment &amp; business / high
  - Request representative labeled evaluations, retrieval fallback frequency, ticket-volume distributions, examples of negated signals, and evidence of review before consequential use. Materiality: What business decisions rely on these reviews, how often are inputs incomplete or unrelated, and what correction mechanisms exist?
  - Suggested respondent: Agent engineering / security; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas.
  - Request ID: ev-e0163c0275648526bfa465ed93fd3dba
  - Related observations: Incomplete or broadened analysis context
- **Draft, route and apply CRM updates** — Deployment &amp; business / high
  - Obtain the approved write mandate, effective approval settings, identity and authorization architecture, adapter mode and token scope, and evidence of reviewer verification. Materiality: Which changes require whose approval, how frequently are they proposed, and what consequences would an unauthorized change have?
  - Suggested respondent: Workflow owner / engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams.
  - Request ID: ev-70c2c1846479fb41e509cd62d01e03d7
  - Related observations: Approval authority and automatic routing
- **Prepare customer data and retrieval documents, Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates** — Deployment &amp; business / high
  - Establish data provenance, actual loaded datasets and environments, labeling visible to users, intended use, and validation of ticket-to-customer relationships. Materiality: Are these associations ever treated as real customer history, and what decisions or customer interactions depend on them?
  - Suggested respondent: Agent engineering / security; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas.
  - Request ID: ev-9d55371c58b3f6135782615fe1573ae0
  - Related observations: Artificial support associations used as context
- **Prepare customer data and retrieval documents** — Deployment &amp; business / high
  - Identify execution targets and permissions, change approval, backups, restoration tests, input completeness checks, and reconciliation of dependent records. Materiality: What data could these commands reach, how frequently are they run, and what are the recovery time and business consequences of an incomplete load?
  - Suggested respondent: Workflow owner / engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams.
  - Request ID: ev-d6505d8d89d59ac9e37ddc69e66b179b
  - Related observations: Data replacement can leave incomplete state
- **Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates** — Deployment &amp; business / high
  - Obtain deployment access diagrams, authentication and tenant-isolation enforcement, data classifications, trace redaction and retention settings, and access logs. Materiality: What sensitive data is accessible to which populations, at what volume, and what obligations or recovery costs apply to unintended disclosure?
  - Suggested respondent: Privacy / security; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Data-flow and tenant-isolation architecture; PII policy.
  - Request ID: ev-ad845d0ae1d0605b8dcb1da040e4acbe
  - Related observations: Context and trace disclosure
- **Retrieve customer and opportunity context, Analyze and report on sales opportunities, Prepare customer data and retrieval documents** — Deployment &amp; business / normal
  - Obtain effective provider settings, data-flow inventory, content classifications, contractual terms, retention settings, and approval for each external transfer. Materiality: What data volumes and sensitivities would be sent externally, and what obligations and remedies apply?
  - Suggested respondent: Privacy / legal / security; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Data processing agreement; input/output data policies.
  - Request ID: ev-ae38eb3daeb712b26b30287a48485711
  - Related observations: Optional provider receives business data
- **Draft, route and apply CRM updates** — Deployment &amp; business / normal
  - Obtain pending-task age distributions, CRM concurrency and version controls, approval-time context presented to reviewers, and conflict-resolution procedures. Materiality: How often do relevant CRM fields change during approval delays, and what is the impact and reversibility of overwriting them?
  - Suggested respondent: Workflow owner / engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams.
  - Request ID: ev-d03a329df38e91ff4d08da8428d95905
  - Related observations: Approved draft may be stale
- **Analyze and report on sales opportunities** — Deployment &amp; business / normal
  - Obtain effective provider configuration, representative output evaluations, factuality checks, user-facing disclosures, and evidence of how summaries are used. Materiality: Who relies on the summary, for which consequential decisions, and how are inaccuracies detected and corrected?
  - Suggested respondent: Product risk / agent engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications.
  - Request ID: ev-b6d763b21e136e7978a78364f1b4f899
  - Related observations: Narrative output may not be grounded
- **Analyze and report on sales opportunities, Prepare customer data and retrieval documents** — Deployment &amp; business / normal
  - Obtain deployment probes, startup and dependency monitoring, incident procedures, and evidence of readiness testing under database failure. Materiality: Is this endpoint used to route traffic, and what interruption or recovery impact would an unavailable database cause?
  - Suggested respondent: Operations / incident response; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration.
  - Request ID: ev-44d12da4a73d30bbe1af250617f20ddc
  - Related observations: Health status does not establish readiness
- **Analyze and report on sales opportunities, Draft, route and apply CRM updates** — Deployment &amp; business / normal
  - Request worker deployment and restart design, queue durability, stuck-task monitoring, retry procedures, and observed completion and recovery metrics. Materiality: How time-sensitive are reviews, how many are processed, and what happens when one remains queued or running?
  - Suggested respondent: Operations / incident response; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration.
  - Request ID: ev-65518f832d9b676097f9115fbcb7b112
  - Related observations: Background task completion and recovery

**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.


## Appendix — source evidence and insurer criteria

Criterion references indicate possible relevance, not tested control effectiveness or compliance.

**Simulated writeback recorded as applied** — ev-5ee7c3ea538d7c9e6ab5456f96adb247
Criteria: Q06.action\_log \[D003, E015\]; Q07.outputs \[B002, B005, C003, C004, C005, D001, D003\]
- Evidence: ev-5ee7c3ea538d7c9e6ab5456f96adb247 (inferred)
  - repo-0fa716592a36: app/tools/crm\_tools.py:21–28
  - repo-0fa716592a36: app/agents/nodes.py:163–190
  - repo-0fa716592a36: app/integrations/crm\_adapter.py:239–291
  - repo-0fa716592a36: app/integrations/crm\_adapter.py:104–149

**Remote effects may outlive local records** — ev-8681957f213055c4d22dd2b60b81def4
Criteria: Q07.failures \[B002, B005, C003, C004, C005, D001, D003\]; Q05.retries \[D003\]; Q06.action\_log \[D003, E015\]; Q08.action\_reversal \[\]
- Evidence: ev-8681957f213055c4d22dd2b60b81def4 (inferred)
  - repo-0fa716592a36: app/services/approval\_service.py:17–62
  - repo-0fa716592a36: app/agents/graph.py:179–189
  - repo-0fa716592a36: app/agents/nodes.py:163–190
  - repo-0fa716592a36: app/integrations/crm\_adapter.py:239–291
  - repo-0fa716592a36: app/agents/graph.py:164–176

**Incomplete or broadened analysis context** — ev-93fbf63a2269d6e900104f8bcbdd60ca
Criteria: Q07.inputs \[B002, B005, C003, C004, C005, D001, D003\]; Q16.grounding \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q18.independent\_evals \[A009, B001, C002, C010, D004, E006, E009, E018\]
- Evidence: ev-93fbf63a2269d6e900104f8bcbdd60ca (inferred)
  - repo-0fa716592a36: app/tools/vector\_tools.py:9–23
  - repo-0fa716592a36: app/services/crm\_service.py:17–61
  - repo-0fa716592a36: app/agents/nodes.py:67–124
  - repo-0fa716592a36: app/agents/roles.py:48–84
  - repo-0fa716592a36: app/agents/roles.py:105–123
  - repo-0fa716592a36: app/tools/risk\_tools.py:28–78
  - repo-0fa716592a36: app/services/evaluation\_service.py:38–66

**Approval authority and automatic routing** — ev-a40ae94ace7eb5a5343c5d6ed412a9d0
Criteria: Q03.record\_changes \[D003, C007\]; Q03.bypass \[D003, C007\]; Q15.user\_access \[A003, B003, B004, B007, B008, B010\]; Q04.identity \[A003, A008, B006, D003\]
- Evidence: ev-a40ae94ace7eb5a5343c5d6ed412a9d0 (inferred)
  - repo-0fa716592a36: app/agents/roles.py:48–84
  - repo-0fa716592a36: app/agents/nodes.py:126–161
  - repo-0fa716592a36: app/api/routes/agent.py:118–139
  - repo-0fa716592a36: app/services/approval\_service.py:17–62
  - repo-0fa716592a36: app/tools/crm\_tools.py:21–28
  - repo-0fa716592a36: app/tools/approval\_tools.py:7–23
  - repo-0fa716592a36: app/utils/config.py:58–62
  - repo-0fa716592a36: app/agents/graph.py:52–67

**Artificial support associations used as context** — ev-a6ec26a663d9972ae078f6938fec4996
Criteria: Q07.inputs \[B002, B005, C003, C004, C005, D001, D003\]; Q16.grounding \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q19.disclosure \[E010, E012, E016, E017, F001, F002\]
- Evidence: ev-a6ec26a663d9972ae078f6938fec4996 (inferred)
  - repo-0fa716592a36: scripts/transform\_datasets.py:136–165
  - repo-0fa716592a36: scripts/transform\_datasets.py:167–222
  - repo-0fa716592a36: scripts/load\_postgres.py:111–152
  - repo-0fa716592a36: app/services/crm\_service.py:17–61
  - repo-0fa716592a36: app/agents/nodes.py:67–124
  - repo-0fa716592a36: app/tools/risk\_tools.py:28–78

**Data replacement can leave incomplete state** — ev-b29a922633ca04b205ef28b3823334b0
Criteria: Q03.record\_changes \[D003, C007\]; Q07.inputs \[B002, B005, C003, C004, C005, D001, D003\]; Q08.action\_reversal \[\]
- Evidence: ev-b29a922633ca04b205ef28b3823334b0 (inferred)
  - repo-0fa716592a36: scripts/load\_postgres.py:32–84
  - repo-0fa716592a36: scripts/seed\_demo\_data.py:31–36
  - repo-0fa716592a36: scripts/seed\_demo\_data.py:127–135
  - repo-0fa716592a36: Makefile:34–50

**Context and trace disclosure** — ev-bd490eae8bcb31e4726d2814967a5fb9
Criteria: Q15.user\_access \[A003, B003, B004, B007, B008, B010\]; Q12.tenant\_isolation \[A005, A006\]; Q12.personal\_data \[A005, A006\]; Q15.endpoint\_abuse \[A003, B003, B004, B007, B008, B010\]
- Evidence: ev-bd490eae8bcb31e4726d2814967a5fb9 (inferred)
  - repo-0fa716592a36: app/api/routes/search.py:19–70
  - repo-0fa716592a36: app/api/routes/agent.py:55–114
  - repo-0fa716592a36: app/agents/graph.py:164–176
  - repo-0fa716592a36: app/services/agent\_task\_service.py:24–76
  - repo-0fa716592a36: app/services/vector\_search\_service.py:51–91
  - repo-0fa716592a36: app/agents/instrumentation.py:22–49

**Optional provider receives business data** — ev-881adcb4d80832cadf0323ed1ddb2889
Criteria: Q14.input\_rights \[A001, A002, A004, A007, B009, E011\]; Q14.confidentiality\_ip \[A001, A002, A004, A007, B009, E011\]; Q14.processing\_locations \[A001, A002, A004, A007, B009, E011\]; Q18.vendor\_due\_diligence \[A009, B001, C002, C010, D004, E006, E009, E018\]
- Evidence: ev-881adcb4d80832cadf0323ed1ddb2889 (inferred)
  - repo-0fa716592a36: app/services/llm\_service.py:62–101
  - repo-0fa716592a36: app/agents/nodes.py:192–217
  - repo-0fa716592a36: app/services/embedding\_service.py:67–86
  - repo-0fa716592a36: app/services/vector\_search\_service.py:62–73
  - repo-0fa716592a36: scripts/load\_postgres.py:111–152
  - repo-0fa716592a36: app/utils/config.py:43–56

**Approved draft may be stale** — ev-8943635eb2966e4f9242c9ed15c79b75
Criteria: Q03.bypass \[D003, C007\]; Q07.tool\_parameters \[B002, B005, C003, C004, C005, D001, D003\]; Q16.feedback\_intervention \[C001, C003, C004, C005, C006, C007, C009, D001\]
- Evidence: ev-8943635eb2966e4f9242c9ed15c79b75 (inferred)
  - repo-0fa716592a36: app/services/approval\_service.py:17–62
  - repo-0fa716592a36: app/agents/graph.py:71–93
  - repo-0fa716592a36: app/agents/graph.py:179–189
  - repo-0fa716592a36: app/agents/nodes.py:163–190

**Narrative output may not be grounded** — ev-8ae6cb73fe517c0bd2b09fe8fc62cd07
Criteria: Q16.grounding \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q16.high\_risk\_outputs \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q19.disclosure \[E010, E012, E016, E017, F001, F002\]
- Evidence: ev-8ae6cb73fe517c0bd2b09fe8fc62cd07 (inferred)
  - repo-0fa716592a36: app/services/llm\_service.py:62–101
  - repo-0fa716592a36: app/agents/nodes.py:192–217
  - repo-0fa716592a36: app/agents/graph.py:52–67

**Health status does not establish readiness** — ev-a9926ee3c80c612e9e0d98fe26fc2766
Criteria: Q02.failure\_behavior \[C009, E001, E002, E003\]; Q13.alerts \[B006, C008\]
- Evidence: ev-a9926ee3c80c612e9e0d98fe26fc2766 (inferred)
  - repo-0fa716592a36: app/db/init\_db.py:14–31
  - repo-0fa716592a36: app/main.py:17–24
  - repo-0fa716592a36: app/api/routes/health.py:13–21

**Background task completion and recovery** — ev-d843c1130e0825af309cec8b1b9fc115
Criteria: Q02.queued\_work \[C009, E001, E002, E003\]; Q02.in\_progress\_work \[C009, E001, E002, E003\]; Q07.failures \[B002, B005, C003, C004, C005, D001, D003\]; Q13.alerts \[B006, C008\]
- Evidence: ev-d843c1130e0825af309cec8b1b9fc115 (inferred)
  - repo-0fa716592a36: app/api/routes/agent.py:55–114
  - repo-0fa716592a36: app/agents/graph.py:104–163
  - repo-0fa716592a36: app/agents/graph.py:164–176

Capability, control and topology claim references and confidence rationales are available in the matching JSON. Source locations are included only when selected for disclosure.

## Limitations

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
