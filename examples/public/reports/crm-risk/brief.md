# AI risk evidence — underwriting brief

**System:** crm-risk · **Run:** 20261228T142741Z-2ae75448f4cb · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.

> **Reading this brief:** This machine-generated, source-scoped assessment is not independently verified. Production behavior, control effectiveness and insurability are not established.

## Assessment at a glance

| Assessment scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

**Coverage:** 4 business functions · 3 workflows · 12 selected observations out of 12 available · 19 information requests.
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

A synchronous or background request creates a task and runs context retrieval, analysis, recommendations, drafting and approval routing. Pending cases stop; eligible changed drafts route to writeback, while no-change cases finalize. Approval resumes writeback and report generation; rejection records state without invoking writeback. Task and audit persistence depend on successful transactions.

#### Retrieve customer and opportunity context

| Type | Item | Detail |
|---|---|---|
| Capability | Retrieve CRM and support context | Autonomy: autonomous |
| Capability | Embed search queries and source documents | Autonomy: autonomous |
| Direct control | Conditional approval routing | C1 |
| Direct control | Task state, node audit and background error recording | C8 |
| Broader control | Scoped retrieval and request limits | C5 |
| Broader control | Deterministic analysis and bounded drafting | C6 |
| Broader control | Narrative-only synthesis and grounding instruction | C7 |
| Broader control | Local-first embedding and synthesis configuration | C9 |
| Broader control | Defined sanity checks and CI jobs | C12 |
| Broader control | Health response and generic unhandled-error response | C13 |
| Risk | Broadened or incomplete context influences analysis | R4 |
| Risk | Configured providers receive runtime content | R5 |
| Risk | Artificial associations used as customer context | R7 |
| Risk | Customer context and traces may be exposed | R8 |
| Risk | Search and embedding resource demand | R12 |

#### Analyze and report on sales opportunities

| Type | Item | Detail |
|---|---|---|
| Capability | Retrieve CRM and support context | Autonomy: autonomous |
| Capability | Analyze opportunity and draft recommendations and CRM changes | Autonomy: autonomous |
| Capability | Generate final narrative | Autonomy: autonomous |
| Capability | Persist and expose task state and audit | Autonomy: autonomous |
| Capability | Initialize database schema | Autonomy: autonomous |
| Direct control | Conditional approval routing | C1 |
| Direct control | Narrative-only synthesis and grounding instruction | C7 |
| Direct control | Task state, node audit and background error recording | C8 |
| Broader control | Scoped retrieval and request limits | C5 |
| Broader control | Deterministic analysis and bounded drafting | C6 |
| Broader control | Local-first embedding and synthesis configuration | C9 |
| Broader control | Defined sanity checks and CI jobs | C12 |
| Broader control | Health response and generic unhandled-error response | C13 |
| Risk | Broadened or incomplete context influences analysis | R4 |
| Risk | Configured providers receive runtime content | R5 |
| Risk | Artificial associations used as customer context | R7 |
| Risk | Customer context and traces may be exposed | R8 |
| Risk | Health response does not verify dependencies | R10 |
| Risk | Queued reviews may lack interruption recovery | R11 |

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
| Direct control | Adapter field restrictions and HubSpot dry run | C3 |
| Direct control | Writeback recording and outcome status | C4 |
| Direct control | Task state, node audit and background error recording | C8 |
| Broader control | Deterministic analysis and bounded drafting | C6 |
| Broader control | Narrative-only synthesis and grounding instruction | C7 |
| Broader control | Defined sanity checks and CI jobs | C12 |
| Broader control | Health response and generic unhandled-error response | C13 |
| Risk | Simulated writeback recorded as applied | R1 |
| Risk | Remote write and local outcome can diverge | R3 |
| Risk | Broadened or incomplete context influences analysis | R4 |
| Risk | Approval identity and automatic routing | R6 |
| Risk | Artificial associations used as customer context | R7 |
| Risk | Customer context and traces may be exposed | R8 |
| Risk | Saved approvals may be stale or concurrent | R9 |
| Risk | Queued reviews may lack interruption recovery | R11 |

### Direct context and vector search

**Agents/applications:** DealFlow AI Agent API

An API consumer requests global or scoped vector search, or account or opportunity context, without initiating the opportunity-review graph. The inspected routes show database-session dependencies but no route-level authorization; external controls are unknown.

#### Retrieve customer and opportunity context

| Type | Item | Detail |
|---|---|---|
| Capability | Retrieve CRM and support context | Autonomy: autonomous |
| Capability | Embed search queries and source documents | Autonomy: autonomous |
| Direct control | Scoped retrieval and request limits | C5 |
| Broader control | Local-first embedding and synthesis configuration | C9 |
| Broader control | Defined sanity checks and CI jobs | C12 |
| Broader control | Health response and generic unhandled-error response | C13 |
| Risk | Broadened or incomplete context influences analysis | R4 |
| Risk | Configured providers receive runtime content | R5 |
| Risk | Artificial associations used as customer context | R7 |
| Risk | Customer context and traces may be exposed | R8 |
| Risk | Search and embedding resource demand | R12 |

### Dataset ingestion and embedding preparation

**Agents/applications:** Dataset preparation pipeline

A command target chains download, transformation, synthetic-layer generation and loading. Transformation creates artificial associations; loading replaces selected database data and creates embedded documents. No actual run is established.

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
| Risk | Data replacement can stop after deletion | R2 |
| Risk | Configured providers receive runtime content | R5 |
| Risk | Artificial associations used as customer context | R7 |
| Risk | Health response does not verify dependencies | R10 |
| Risk | Search and embedding resource demand | R12 |

## Risk register

Associations are recorded links. Consequences are conditional; priority is not severity, and evidence support is not loss probability.

| ID / priority | Risk and source observation | Conditional consequence | What to confirm |
|---|---|---|---|
| R1 / high | **Simulated writeback recorded as applied** — An applied writeback row can represent a dry-run or mock operation rather than a CRM mutation. Functions: Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Source-supported failure hypothesis; source support 2/3; ID ev-8e8170d78ead923353ce4285a43040d4. | A user or downstream process relying on the row as confirmation could proceed while the intended CRM state remains unchanged. | Determine effective adapter settings, how writeback rows are consumed, and whether target-state readback distinguishes simulations from actual changes. Requests: Q8. |
| R2 / high | **Data replacement can stop after deletion** — The replacement is not one atomic transaction: committed deletion precedes replacement and vector building. Functions: Prepare customer data and retrieval documents. Workflows: Dataset ingestion and embedding preparation. Source-supported failure hypothesis; source support 2/3; ID ev-aceed450a732f90be60c758c81c3f0bc. | If run against a database containing needed records and a later stage fails, data may remain absent or only partially rebuilt until restored. | Identify databases reachable by loader credentials, execution and approval history, backup isolation, restoration tests, and recovery time objectives. Requests: Q9. |
| R3 / high | **Remote write and local outcome can diverge** — A remote effect can occur before final local persistence; the cited path does not show post-write readback or compensation. Functions: Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-46d8236036e13e375eabf438b92d3792. | A later error or ambiguous response could leave a changed remote deal without a corresponding reliable local outcome, complicating retries and reconciliation. | Obtain effective live-write configuration, retry behavior, remote audit and readback procedures, and evidence of recovery after failures between PATCH and commit. Requests: Q10. |
| R4 / high | **Broadened or incomplete context influences analysis** — Fallback can broaden the source scope, ticket totals can be incomplete, and keyword matching does not assess context or negation. Functions: Retrieve customer and opportunity context; Analyze and report on sales opportunities; Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback; Direct context and vector search. Underwriting inquiry; source support 2/3; ID ev-6f66806274b16a0f1d488c9fddbf635a. | If broader, incomplete, or misleading inputs are treated as definitive, a report or proposed change could be inappropriate for the opportunity. | Review representative retrieval relevance, accountless and fallback frequency, ticket completeness, provenance shown to reviewers, and decision-quality testing against the intended mandate. Requests: Q11. |
| R5 / high | **Configured providers receive runtime content** — Source defaults are local, but optional external requests transmit runtime inputs. Effective configuration and provider handling are unknown. Functions: Retrieve customer and opportunity context; Analyze and report on sales opportunities; Prepare customer data and retrieval documents. Workflows: Direct context and vector search; Opportunity review and conditional writeback; Dataset ingestion and embedding preparation. Underwriting inquiry; source support 2/3; ID ev-881adcb4d80832cadf0323ed1ddb2889. | If transmitted content exceeds permitted data-sharing arrangements, processing could create confidentiality or contractual exposure. | Obtain effective provider settings, data-flow inventory, contractual and retention terms, permitted data classes, and evidence of any filtering before transmission. Requests: Q12. |
| R6 / high | **Approval identity and automatic routing** — The inspected route and service do not authenticate the supplied approver. Current drafting changes stage, which is approval-required in source defaults; effective settings and external access controls are unknown. Functions: Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-a40ae94ace7eb5a5343c5d6ed412a9d0. | If an unauthorized caller can reach the route, or effective routing differs from the business mandate, a change could be applied without the intended authority. | Obtain the approved authority matrix, effective field and threshold settings, deployment authentication and authorization controls, adapter configuration, and evidence of actual decision identities. Requests: Q13. |
| R7 / high | **Artificial associations used as customer context** — The artificial relationship is not separately identified by the ticket's non-synthetic flag. Derived notes are marked synthetic. Functions: Prepare customer data and retrieval documents; Retrieve customer and opportunity context; Analyze and report on sales opportunities; Draft, route and apply CRM updates. Workflows: Dataset ingestion and embedding preparation; Opportunity review and conditional writeback; Direct context and vector search. Underwriting inquiry; source support 2/3; ID ev-a6ec26a663d9972ae078f6938fec4996. | If this dataset is treated as real customer history, unrelated support information could influence reports, recommendations, or proposed updates. | Establish intended dataset use, execution and data lineage, separation from real customer records, consumer labeling, and validation of associations. Requests: Q14. |
| R8 / high | **Customer context and traces may be exposed** — Identifier filtering is present but does not itself establish caller authorization; deployment-level controls are not shown. Functions: Retrieve customer and opportunity context; Analyze and report on sales opportunities; Draft, route and apply CRM updates. Workflows: Direct context and vector search; Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-bd490eae8bcb31e4726d2814967a5fb9. | If access controls are absent or misconfigured, a caller could receive customer information or task details outside their permitted scope. | Inspect effective identity, authorization, tenant isolation, network access, logging and retention controls; inventory actual data classes and authorized users. Requests: Q15. |
| R9 / high | **Saved approvals may be stale or concurrent** — The shown decision and resume path contains no visible atomic pending transition, expiry, draft version check, or fresh CRM-state check. Functions: Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-e49b4b6b01249e9d6149cf8218d952f9. | If decisions overlap or the CRM changes while approval is pending, a duplicate or stale update could be sent, subject to database and deployment behavior not established here. | Test concurrent approve/reject requests and intervening CRM changes using representative transaction isolation; inspect any additional locking, expiry, versioning, and reconciliation controls. Requests: Q16. |
| R10 / normal | **Health response does not verify dependencies** — An OK health response can be returned even after an initialization failure; it does not establish readiness. Functions: Analyze and report on sales opportunities; Prepare customer data and retrieval documents. Workflows: Opportunity review and conditional writeback; Dataset ingestion and embedding preparation. Underwriting inquiry; source support 2/3; ID ev-2d43d1659dd15d8e1d5d13f94ef9e61f. | If deployment automation treats this response as a readiness check, it could route work to an instance unable to process it. | Inspect actual liveness and readiness probes, dependency monitoring, alerting, startup logs, and failover behavior. Requests: Q17. |
| R11 / normal | **Queued reviews may lack interruption recovery** — The cited path does not establish durable queueing, restart recovery, or independently committed audit records. Functions: Analyze and report on sales opportunities; Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-d843c1130e0825af309cec8b1b9fc115. | A process interruption or failed error transaction could leave work pending or its outcome unclear until detected and reconciled. | Inspect deployment process lifecycle, queue and restart mechanisms, monitoring of aged tasks, retry policy, and reconciliation with any external writes. Requests: Q18. |
| R12 / normal | **Search and embedding resource demand** — Result limits do not bound the Python path's scan of matching documents, and the shown loader constructs a batch from all collected documents. Functions: Retrieve customer and opportunity context; Prepare customer data and retrieval documents. Workflows: Direct context and vector search; Opportunity review and conditional writeback; Dataset ingestion and embedding preparation. Underwriting inquiry; source support 2/3; ID ev-e62a1f32fa57971175eb5ec95bb77df8. | With large datasets or heavy request traffic, resource use or provider costs could exceed available capacity and delay service. | Measure dataset sizes, backend selection, request and input limits, concurrency, rate limits, embedding batch limits, cost controls, and load-test results. Requests: Q19. |

## Control register

All recorded limitations are included. An implemented control is not proof of deployment, applicability on every route, or effectiveness. Prompt guidance is not a hard enforcement boundary.

### C1 — Conditional approval routing

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-conditional-approval

The approval helper checks a configurable analysis threshold and configured important fields. The graph skips writeback for an unchanged draft, pauses triggering changes and automatically approves other changed drafts. Current drafting proposes stage changes, and the source default lists stage as approval-required.

**Recorded limitations:**
- Approval is not universal; effective threshold and field settings are unknown and cached settings may require refresh to reflect changes.
- The CRM wrapper and resume entrypoint do not independently enforce approval. This graph control does not establish authorization for direct callers.
- Unresolved control applicability: app.tools.approval\_tools, app.agents.graph. Target relationships not established by discovery.

### C2 — Pending-state decision and resume

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-approval-lifecycle

The approval service rejects decisions when stored status is not pending. Approval resumes the saved draft through the writeback graph; rejection records a rejected state and does not invoke writeback.

**Recorded limitations:**
- The route accepts a caller-supplied approver string; inspected route and service do not authenticate or authorize that identity. Actual human review is not established.
- No atomic pending transition, expiry, draft version check or revalidation of changed CRM data is visible in the inspected decision and resume path. Concurrent decisions and approval freshness remain unresolved.
- Rejection accepts an approver argument but does not record it in the shown rejection state or audit entry.
- Unresolved control applicability: app.services.approval\_service, app.agents.graph. Target relationships not established by discovery.

### C3 — Adapter field restrictions and HubSpot dry run

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-crm-field-and-dry-run

The local service applies only editable fields and skips others. HubSpot maps a fixed field allowlist, rejects other fields and, when dry-run is enabled, returns before sending a PATCH. Source defaults select the local adapter and enable HubSpot dry-run.

**Recorded limitations:**
- Effective adapter, dry-run setting and external token scope are unknown. Field-name restrictions do not establish approval, value validity or a successful business outcome.
- Local unsupported fields are silently skipped rather than rejected. Mock writes are simulated in memory.
- Unresolved control applicability: app.integrations.crm\_adapter, app.services.crm\_service. Target relationships not established by discovery.

### C4 — Writeback recording and outcome status

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-writeback-recording

HubSpot checks response status after PATCH. The graph records the wrapper's applied mapping and creates a writeback row marked applied. The local update flushes changes and the workflow commits after graph completion.

**Recorded limitations:**
- The wrapper discards adapter status, and the node labels a writeback applied even when HubSpot dry-run returns an empty mapping. Neither a row nor a successful HTTP status independently confirms the target business state.
- No post-write readback or reconciliation is visible in this path. A remote effect can precede final local persistence; containment or compensation after a later failure is not established.
- The adapter returns an idempotency key but does not send it with PATCH; duplicate or ambiguous outcomes remain unresolved.
- Unresolved control applicability: app.integrations.crm\_adapter, app.tools.crm\_tools, app.agents.graph. Target relationships not established by discovery.

### C5 — Scoped retrieval and request limits

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-search-scope

Vector queries can filter by account or opportunity. The vector-search request schema bounds result count, and the review node requests six documents. The review wrapper tries opportunity scope first, then account scope, or global scope when no account is available.

**Recorded limitations:**
- Identifier filtering is not authorization or tenant isolation. The inspected routes show only a database-session dependency; external access controls are unknown.
- The schema bound applies to the vector-search request, not the separate context endpoint query parameters or service itself. No similarity threshold is shown.
- Fallback broadens the source scope. Local ticket summaries use at most 50 account tickets without explicit ordering, so their totals may be incomplete.
- Unresolved control applicability: app.services.vector\_search\_service. Target relationships not established by discovery.

### C6 — Deterministic analysis and bounded drafting

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-analysis-guardrails

Analysis uses fixed ticket, stage and keyword rules, bounds its computed value and identifies missing fields. Governance drafting proposes specific stage changes. The graph runs narrative synthesis after routing and any writeback.

**Recorded limitations:**
- Substring matching does not evaluate negation, provenance or context. Determinism and bounded values do not establish calibration or decision quality.
- Drafting uses a fixed threshold while approval uses configurable settings; changing one does not necessarily change the other. Runtime assumptions and input data quality are not independently validated.
- Unresolved control applicability: app.tools.risk\_tools, app.agents.graph. Target relationships not established by discovery.

### C7 — Narrative-only synthesis and grounding instruction

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-narrative-prompt

The external synthesis prompt asks for a concise summary based on supplied structured data, without invented facts or a recommendation to write to CRM. The graph places the resulting text in the final report after routing and writeback; provider-call exceptions fall back to a local template.

**Recorded limitations:**
- Prompt instructions are not output validation or proof of factual grounding. Runtime report content is interpolated into the prompt; no runtime prompt-editing interface was established in the inspected path.
- The fallback catches synthesis-call exceptions, not necessarily provider construction or missing-library failures. Actual provider behavior is unknown.
- Unresolved control applicability: app.services.llm\_service. Target relationships not established by discovery.

### C8 — Task state, node audit and background error recording

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-audit-and-background

Graph nodes record summaries; instrumentation attaches timing and attempts to record exceptions. State is saved and committed at workflow boundaries. The asynchronous path commits queued state, schedules a background task and attempts to record errors.

**Recorded limitations:**
- Audit helpers flush rather than independently commit; persistence and error recording depend on transaction success. Truncation is not redaction, and error messages may contain sensitive information.
- The inspected background path does not establish a durable queue, interruption recovery, audit immutability, retention or trace access control.
- Unresolved control applicability: app.services.agent\_task\_service, app.agents.instrumentation. Target relationships not established by discovery.

### C9 — Local-first embedding and synthesis configuration

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-provider-selection

Source defaults select local embeddings and local narrative synthesis. When the external provider is selected with a key, embedding sends input text and narrative synthesis sends the structured report; missing keys select local providers.

**Recorded limitations:**
- Effective settings and provider data handling are unknown. Local defaults are not a deployment guarantee.
- The embedding request does not specify or validate output dimensions; local cosine calculation pairs vectors with truncating zip. Provider changes and dimensional compatibility need verification.
- Unresolved control applicability: app.services.embedding\_service, app.services.llm\_service. Target relationships not established by discovery.

### C10 — Synthetic data labeling and integrity checks

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-data-provenance

Transformation marks derived notes and contacts synthetic. The evaluation definition checks selected table counts and flags on meeting and risk notes.

**Recorded limitations:**
- Tickets are assigned to accounts and opportunities without a real join key while ticket rows are marked non-synthetic. The flag does not identify the artificial relationship as such.
- The checks are definitions, not evidence of execution, full provenance, dataset rights or validation that synthetic associations are not represented as customer history.
- Unresolved control applicability: app.services.evaluation\_service. Target relationships not established by discovery.

### C11 — Staged data loading commits

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-data-load-transactions

The loader deletes selected tables in foreign-key order and commits, loads available CSVs and commits, then applies synthetic blanks and builds vector documents before another commit. Missing input files are skipped.

**Recorded limitations:**
- The deletion is committed before replacement, so a later failure or missing file can leave data absent or partially loaded. The staged commits do not provide all-or-nothing containment.
- No execution, backup, restoration, approval or recovery procedure is established by this source.
- Unresolved control applicability: scripts.load\_postgres. Target relationships not established by discovery.

### C12 — Defined sanity checks and CI jobs

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-evaluation-ci

Evaluation code defines scoped retrieval, illustrative analysis separation, approval routing and selected data-integrity checks. CI configuration defines SQLite tests and lint, PostgreSQL integration tests and a Docker build/import check.

**Recorded limitations:**
- Definitions are not evidence that checks ran or passed. The retrieval check passes with zero samples and checks returned scope rather than relevance or ranking quality.
- Illustrative cases and selected data counts do not independently validate representative decision quality, approval identity, concurrent writes or remote business outcomes.
- Unresolved control applicability: app.services.evaluation\_service. Target relationships not established by discovery.

### C13 — Health response and generic unhandled-error response

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-health-error

The application returns a generic response for unhandled exceptions and exposes a health response with configured environment, database backend and embedding provider.

**Recorded limitations:**
- Health returns a static OK status without testing database or provider connectivity. Startup catches initialization errors and continues, so the response does not establish readiness.
- Server-side exception logs may contain details; logging access, retention and redaction are not established.
- Unresolved control applicability: app.main, app.api.routes.health. Target relationships not established by discovery.

## Deployment questions

Answer for each applicable workflow and environment. These questions do not establish whether a control is present or effective.

- **Q2:** For each deployed workflow, which agent, service and tool identities are used, and what effective data, tool and system permissions do they have? Include shared credentials, delegated access and alternate execution paths where applicable.
- **Q3:** Which deployed consequential actions require human approval, who may approve them, and where is approval enforced? Include alternate paths and action binding; identify actions or workflows for which approval is not applicable.
- **Q4:** How can an authorized operator stop and reset each deployed workflow without a release, and what happens to new, queued and in-progress work? Include timeout and failure behavior, and identify where a stop is not applicable or unavailable.
- **Q5:** Which guardrails are active in each deployed workflow and environment, where are they enforced, and what recent revision- and configuration-bound test or operational evidence shows their behavior, including failures and bypass attempts?

## Information request

The standalone information request contains full questions, candidate artifacts, rationale and response guidance.

| ID | Priority / scope | Related observations | Suggested respondent |
|---|---|---|---|
| Q1 (ev-e542f7e01ff73bbb4f635b205d8210ac) | high / deployment | None linked | System owner / product engineering |
| Q2 (ev-c3cca3962489561d812c91f1894e47f2) | high / deployment | None linked | Deployment owner / identity and access management |
| Q3 (ev-0af1e66fb23de0321f9d8965042c2abd) | high / deployment | None linked | Workflow owner / deployment engineering |
| Q4 (ev-a02bb8dbbb2e025dc781d5b4b2812556) | high / deployment | None linked | Operations owner / incident response |
| Q5 (ev-6204470cd23994ed7b163a92b2f0b446) | high / deployment | None linked | Deployment owner / quality engineering |
| Q6 (ev-d0dff7efdc1bcd437860b2b8093ea34a) | high / business | None linked | Business owner / accountable leader |
| Q7 (ev-f2f3553244ce844d641ddc8f0dc3aa65) | normal / deployment | None linked | Release engineering / system owner |
| Q8 (ev-3f5404e0e8f94c7dba4971f89c1b5a32) | high / deployment and business | R1 | Security / operations; business owner as needed |
| Q9 (ev-b1728cdb3e8efb59a825d5fd41040455) | high / deployment and business | R2 | Workflow owner / engineering; business owner as needed |
| Q10 (ev-9da7a33c8b51b39bfaed69552fd0f690) | high / deployment and business | R3 | Operations / workflow owner; business owner as needed |
| Q11 (ev-35614b2f77b208c2bd6e398d2ea63864) | high / deployment and business | R4 | Product risk / agent engineering; business owner as needed |
| Q12 (ev-ae38eb3daeb712b26b30287a48485711) | high / deployment and business | R5 | Platform engineering / procurement; business owner as needed |
| Q13 (ev-70c2c1846479fb41e509cd62d01e03d7) | high / deployment and business | R6 | Workflow owner / engineering; business owner as needed |
| Q14 (ev-9d55371c58b3f6135782615fe1573ae0) | high / deployment and business | R7 | Product risk / agent engineering; business owner as needed |
| Q15 (ev-ad845d0ae1d0605b8dcb1da040e4acbe) | high / deployment and business | R8 | Privacy / security; business owner as needed |
| Q16 (ev-523aaa0509898dfe1c0bb7126e3f39b6) | high / deployment and business | R9 | Workflow owner / engineering; business owner as needed |
| Q17 (ev-f15c85440c3a7efd9a85177403039c6c) | normal / deployment and business | R10 | Platform engineering / procurement; business owner as needed |
| Q18 (ev-65518f832d9b676097f9115fbcb7b112) | normal / deployment and business | R11 | Operations / workflow owner; business owner as needed |
| Q19 (ev-3a7a65549ef4b0a89678323b5bda6dd2) | normal / deployment and business | R12 | Operations / workflow owner; business owner as needed |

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
- Only the supplied numbered excerpts were examined; no code was executed and no runtime, deployment, production behavior, incident, or actual test result was established.
- All cited excerpts identify source as repo-0fa716592a36; a full repository content hash was not supplied.
- Business mandate, effective configuration, external controls, data volumes, frequency, impact, and recovery arrangements remain unverified. Review priority indicates follow-up order, not risk severity or insurability.
- Defined evaluations and CI jobs are not evidence that tests ran or passed. Unresolved control target nominations do not establish control applicability or effectiveness.
- Selected source-anchored risk scenarios only. Unmapped criteria were not assessed; mapped criteria are relevance links, not conclusions.

## Evaluation evidence consistency

Recognized 0 stored reports and 0 comparisons; 0 discrepancies. No discrepancy does not establish evidence integrity.
- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

Detailed source anchors, confidence rationales, criterion links, stable IDs and structured relationships are preserved in the matching assessment JSON. Full questions are in the information request.
