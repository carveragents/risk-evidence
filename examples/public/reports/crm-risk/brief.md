# AI risk evidence — underwriting brief

**System:** crm-risk · **Run:** 20261229T103536Z-064ed05c8735 · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.

> **Reading this brief:** This machine-generated, source-scoped assessment is not independently verified. Production behavior, control effectiveness and insurability are not established.

## Assessment at a glance

| Assessment scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

**Coverage:** 4 business functions · 3 workflows · 11 selected observations out of 11 available · 18 information requests.
Review priority is not loss severity; insurance materiality not established. Missing evidence or a missing link does not establish absence.

**Control coverage** — 25 action-specific assessments, 0 inconclusive, 1 reporting a bypass. 0 of 11 risks lack an action-specific assessment. See Control assessment by risk for conditions and evidence.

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

Scope shows where a control is registered. A workflow or function link alone cannot establish enforcement on an action. See the risk register for each control reference.

### Opportunity review and conditional writeback

**Agents/applications:** DealFlow AI Agent API; CustomerContextAgent; DealAnalysisAgent; CRMGovernanceAgent; ExecutiveSynthesisAgent

A synchronous or background request starts retrieval, analysis, recommendations, drafting and approval routing. Pending tasks stop; no-change tasks finalize; other eligible drafts proceed to writeback. Approval resumes writeback and finalization, while rejection records state without invoking writeback.

#### Retrieve customer and opportunity context

| Type | Item | Detail |
|---|---|---|
| Capability | Retrieve CRM and customer-document context | Autonomy: autonomous |
| Capability | Embed search queries and source documents | Autonomy: autonomous |
| Workflow / action scope | Conditional approval routing | C1 |
| Workflow / action scope | Pending-state decision and resume | C2 |
| Workflow / action scope | Scoped retrieval and request limits | C5 |
| Workflow / action scope | Narrative-only synthesis and grounding instruction | C7 |
| Workflow / action scope | Task state, node audit and background error recording | C8 |
| Workflow / action scope | Local-first embedding and synthesis configuration | C9 |
| Workflow / action scope | Defined sanity checks and CI jobs | C12 |
| Function / agent scope | Deterministic analysis and bounded drafting | C6 |
| Function / agent scope | Health response and generic unhandled-error response | C13 |
| Risk | Artificial associations presented as customer context | R6 |
| Risk | Customer context and trace access | R7 |
| Risk | Hosted provider data transfer | R8 |
| Risk | Retrieval and rule-driven proposal quality | R10 |
| Risk | Search and embedding resource use | R11 |

#### Analyze and report on sales opportunities

| Type | Item | Detail |
|---|---|---|
| Capability | Analyze opportunity and propose next steps | Autonomy: autonomous |
| Capability | Synthesize review report | Autonomy: autonomous |
| Capability | Persist review task state and audit | Autonomy: autonomous |
| Capability | Initialize database schema | Autonomy: autonomous |
| Workflow / action scope | Conditional approval routing | C1 |
| Workflow / action scope | Pending-state decision and resume | C2 |
| Workflow / action scope | Writeback recording and outcome status | C4 |
| Workflow / action scope | Scoped retrieval and request limits | C5 |
| Workflow / action scope | Deterministic analysis and bounded drafting | C6 |
| Workflow / action scope | Narrative-only synthesis and grounding instruction | C7 |
| Workflow / action scope | Task state, node audit and background error recording | C8 |
| Workflow / action scope | Local-first embedding and synthesis configuration | C9 |
| Workflow / action scope | Defined sanity checks and CI jobs | C12 |
| Workflow / action scope | Health response and generic unhandled-error response | C13 |
| Risk | Health response after initialization failure | R3 |
| Risk | Remote write reconciliation and concurrent decisions | R4 |
| Risk | Artificial associations presented as customer context | R6 |
| Risk | Customer context and trace access | R7 |
| Risk | Hosted provider data transfer | R8 |
| Risk | Interrupted background reviews | R9 |
| Risk | Retrieval and rule-driven proposal quality | R10 |

#### Draft, route and apply CRM updates

| Type | Item | Detail |
|---|---|---|
| Capability | Analyze opportunity and propose next steps | Autonomy: autonomous |
| Capability | Route and decide proposed CRM updates | Autonomy: mixed |
| Capability | Apply eligible CRM update | Autonomy: mixed |
| Capability | Simulate CRM update | Autonomy: mixed |
| Capability | Persist review task state and audit | Autonomy: autonomous |
| Workflow / action scope | Conditional approval routing | C1 |
| Workflow / action scope | Pending-state decision and resume | C2 |
| Workflow / action scope | Adapter field restrictions and HubSpot dry run | C3 |
| Workflow / action scope | Writeback recording and outcome status | C4 |
| Workflow / action scope | Scoped retrieval and request limits | C5 |
| Workflow / action scope | Deterministic analysis and bounded drafting | C6 |
| Workflow / action scope | Narrative-only synthesis and grounding instruction | C7 |
| Workflow / action scope | Task state, node audit and background error recording | C8 |
| Workflow / action scope | Defined sanity checks and CI jobs | C12 |
| Function / agent scope | Health response and generic unhandled-error response | C13 |
| Risk | Simulated write recorded as applied | R2 |
| Risk | Remote write reconciliation and concurrent decisions | R4 |
| Risk | Approval authority and routing | R5 |
| Risk | Artificial associations presented as customer context | R6 |
| Risk | Customer context and trace access | R7 |
| Risk | Interrupted background reviews | R9 |
| Risk | Retrieval and rule-driven proposal quality | R10 |

### Direct context and vector search

**Agents/applications:** DealFlow AI Agent API

API requests retrieve global or scoped document results or structured account and opportunity context without starting the review graph.

#### Retrieve customer and opportunity context

| Type | Item | Detail |
|---|---|---|
| Capability | Retrieve CRM and customer-document context | Autonomy: autonomous |
| Capability | Embed search queries and source documents | Autonomy: autonomous |
| Workflow / action scope | Scoped retrieval and request limits | C5 |
| Workflow / action scope | Task state, node audit and background error recording | C8 |
| Workflow / action scope | Local-first embedding and synthesis configuration | C9 |
| Workflow / action scope | Defined sanity checks and CI jobs | C12 |
| Function / agent scope | Health response and generic unhandled-error response | C13 |
| Risk | Artificial associations presented as customer context | R6 |
| Risk | Customer context and trace access | R7 |
| Risk | Hosted provider data transfer | R8 |
| Risk | Search and embedding resource use | R11 |

### Dataset ingestion and embedding preparation

**Agents/applications:** Dataset preparation pipeline

A command target lists download, transformation, synthetic-layer generation and loading. Transformation creates artificial links; loading commits deletion of selected data before reloading and embedding documents.

#### Prepare customer data and retrieval documents

| Type | Item | Detail |
|---|---|---|
| Capability | Embed search queries and source documents | Autonomy: autonomous |
| Capability | Download and transform customer data | Autonomy: autonomous |
| Capability | Replace selected stored data and build vectors | Autonomy: autonomous |
| Capability | Initialize database schema | Autonomy: autonomous |
| Workflow / action scope | Local-first embedding and synthesis configuration | C9 |
| Workflow / action scope | Synthetic data labeling and integrity checks | C10 |
| Workflow / action scope | Staged data loading commits | C11 |
| Workflow / action scope | Defined sanity checks and CI jobs | C12 |
| Workflow / action scope | Health response and generic unhandled-error response | C13 |
| Workflow / action scope | Local sensitive-file ignore rules | C14 |
| Risk | Destructive or incomplete data replacement | R1 |
| Risk | Health response after initialization failure | R3 |
| Risk | Artificial associations presented as customer context | R6 |
| Risk | Hosted provider data transfer | R8 |
| Risk | Search and embedding resource use | R11 |

## Risk register

Associations are recorded links. Consequences are conditional; priority is not severity, and evidence support is not loss probability.

| ID / priority | Risk and source observation | Conditional consequence | What to confirm |
|---|---|---|---|
| R1 / high | **Destructive or incomplete data replacement** — The full loader replacement is not atomic, and the demo seed operates on the configured database session. Functions: Prepare customer data and retrieval documents. Workflows: Dataset ingestion and embedding preparation. Source-supported failure hypothesis; source support 2/3; ID ev-33549ce167d090b854e49123467ba178. Related controls: C11. Enforcement: on path. | A missing input, later failure, or execution against an unintended database could leave records absent, incomplete, or replaced with demo data. | Identify permitted target databases and operators, execution history, input validation, backup and restore tests, and post-load reconciliation. Requests: Q8. |
| R2 / high | **Simulated write recorded as applied** — The mock adapter also reports an applied mapping while only recording a simulated write in memory. Functions: Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Source-supported failure hypothesis; source support 2/3; ID ev-34eb3d3e6f9382f588e2a82f7b568195. Related controls: C3, C4. Enforcement: on path. | A consumer relying on the writeback status could believe a CRM change occurred when it was only simulated. | Obtain effective adapter settings, examples of downstream status use, and reconciliation or user-interface evidence distinguishing simulations from actual changes. Requests: Q9. |
| R3 / normal | **Health response after initialization failure** — The health response can report OK even when startup database initialization has failed. Functions: Prepare customer data and retrieval documents; Analyze and report on sales opportunities. Workflows: Dataset ingestion and embedding preparation; Opportunity review and conditional writeback. Source-supported failure hypothesis; source support 2/3; ID ev-4e746020aa4a5b156493ae8bc1a93984. Related controls: C13. Enforcement: on path. | If health is used as readiness evidence, traffic could be directed to an instance unable to perform database-dependent work. | Obtain readiness and liveness configuration, dependency checks, alerting, and startup-failure test evidence. Requests: Q15. |
| R4 / high | **Remote write reconciliation and concurrent decisions** — The inspected pending check does not show an atomic transition or fresh CRM-state comparison. A later finalization or commit failure can leave the remote and local outcomes uncertain. Functions: Draft, route and apply CRM updates; Analyze and report on sales opportunities. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-35f2cf1b0e6ad27b472dbd3ff3d528ed. Related controls: C2, C4, C8. Enforcement: on path. | Concurrent decisions or retries could repeat an external operation, or a remote change could remain after local reporting fails. | Request concurrent decision and interruption tests, remote audit and idempotency behavior, fresh-state policy, and documented reconciliation and compensation procedures. Requests: Q10. |
| R5 / high | **Approval authority and routing** — Stage is approval-required in source defaults, but criteria are configurable. The inspected route has no route-level identity or authorization dependency; direct access to internal resume functions is not established. Functions: Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-94feb16c18c8e27d505e2341c6679a51. Related controls: C1, C2, C3. Enforcement: bypassed, on path. | If access controls or effective criteria do not match the required mandate, a change could be applied without an authorized decision. | Obtain the approved decision mandate, effective settings, ingress and identity controls, approver entitlement evidence, and all callers of the resume entrypoint. Requests: Q11. |
| R6 / high | **Artificial associations presented as customer context** — Derived notes are marked synthetic, but the shown integrity evaluation checks counts and selected note flags rather than validating ticket associations. Functions: Prepare customer data and retrieval documents; Retrieve customer and opportunity context; Analyze and report on sales opportunities; Draft, route and apply CRM updates. Workflows: Dataset ingestion and embedding preparation; Opportunity review and conditional writeback; Direct context and vector search. Underwriting inquiry; source support 2/3; ID ev-ab4c8f7208c90bbec47d0ec08c478d2f. Related controls: C10, C6, C5. Enforcement: conditional, on path. | If this dataset is treated as factual customer history, users or review rules could act on information associated with the wrong customer. | Establish intended dataset use, segregation from real customer records, provenance display, association validation, and any observed downstream reliance. Requests: Q12. |
| R7 / high | **Customer context and trace access** — The inspected routes show session dependencies but no route-level authorization checks. External access restrictions and tenant isolation are unknown. Functions: Retrieve customer and opportunity context; Analyze and report on sales opportunities; Draft, route and apply CRM updates. Workflows: Direct context and vector search; Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-bd490eae8bcb31e4726d2814967a5fb9. Related controls: C5, C8. Enforcement: on path. | If exposed to unauthorized callers or if broader fallback is inappropriate, customer information could be disclosed or incorporated into an unrelated review. | Obtain route inventory, authentication and per-account authorization design, network exposure, tenant isolation tests, and trace retention and access policies. Requests: Q13. |
| R8 / high | **Hosted provider data transfer** — Source defaults select local providers; effective settings, actual transfers, provider handling and authorized data use are unknown. Functions: Retrieve customer and opportunity context; Prepare customer data and retrieval documents; Analyze and report on sales opportunities. Workflows: Direct context and vector search; Opportunity review and conditional writeback; Dataset ingestion and embedding preparation. Underwriting inquiry; source support 2/3; ID ev-df3f27e0dc430db99ab76301eb585e67. Related controls: C9, C7. Enforcement: conditional, guidance only. | If hosted providers receive sensitive data without the necessary authorization or safeguards, external disclosure or contractual obligations could arise. | Request effective provider configurations, data inventories, transfer logs, agreements, retention settings, and approved data-use policies. Requests: Q14. |
| R9 / normal | **Interrupted background reviews** — The supplied path does not establish durable queueing or recovery of interrupted queued or running work. Functions: Analyze and report on sales opportunities; Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-48bcc8cdc317926e6cd3c2299d005437. Related controls: C8. Enforcement: on path. | An interruption could leave work incomplete or its outcome uncertain until separately detected and reconciled. | Request deployment-specific queue and restart behavior, stuck-task monitoring, recovery procedures, and interruption test results. Requests: Q16. |
| R10 / normal | **Retrieval and rule-driven proposal quality** — A defined retrieval evaluation can pass with zero samples, and illustrative scoring checks do not establish representative decision quality. Functions: Retrieve customer and opportunity context; Analyze and report on sales opportunities; Draft, route and apply CRM updates. Workflows: Opportunity review and conditional writeback. Underwriting inquiry; source support 2/3; ID ev-a69fab1a59f7fe58af6f82bbeb08b0aa. Related controls: C5, C6, C1, C12. Enforcement: conditional, on path, unknown. | If users rely on these proposals or eligible drafts are applied, incomplete or misleading context could lead to inappropriate follow-up or stage changes. | Obtain the approved use case, representative labeled evaluation results including negation and retrieval misses, effective approval settings, and evidence of human review quality. Requests: Q17. |
| R11 / normal | **Search and embedding resource use** — The direct vector-search request has a bounded top-k, but that bound does not limit all candidate scoring or the ingestion batch. Functions: Retrieve customer and opportunity context; Prepare customer data and retrieval documents. Workflows: Direct context and vector search; Opportunity review and conditional writeback; Dataset ingestion and embedding preparation. Underwriting inquiry; source support 2/3; ID ev-f930373c9c43f8cd5fd65f4ec578d57a. Related controls: C5, C9. Enforcement: conditional, on path. | Large datasets or request volumes could cause excessive latency, memory use, provider costs, or failed indexing. | Obtain dataset sizes, request and batch limits, concurrency controls, provider quotas, load-test results, and failure recovery procedures. Requests: Q18. |

## Control assessment by risk

Scope identifies the targets in the control register. Applicability asks whether the control governs this action. Enforcement describes the inspected route. An on-path check can still fail or be bypassed elsewhere.

Confidence measures evidence for the link. 0 means unassessed, 1 limited and 2 supported by indexed implementation lines. No score establishes production effectiveness.

### R1 — Destructive or incomplete data replacement


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C11 Staged data loading commits → Replace selected stored data and build vectors | contain · applies | on path · 2/3 | Loader commits in stages; demo seed commits through its main entrypoint. Transactions delimit stages but cannot roll back the loader's already committed deletion after a later failure. Sources: repo-0fa716592a36/scripts/load\_postgres.py:32-84, repo-0fa716592a36/scripts/seed\_demo\_data.py:31-36, repo-0fa716592a36/scripts/seed\_demo\_data.py:127-135 |

**What to verify** — Identify permitted target databases and operators, execution history, input validation, backup and restore tests, and post-load reconciliation.

### R2 — Simulated write recorded as applied


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C3 Adapter field restrictions and HubSpot dry run → Simulate CRM update | prevent · conditional | on path · 2/3 | HubSpot dry-run or mock adapter selected. The paths prevent a real PATCH or local CRM mutation, but do not prevent misleading applied status. Sources: repo-0fa716592a36/app/integrations/crm\_adapter.py:239-291, repo-0fa716592a36/app/integrations/crm\_adapter.py:135-163 |
| C4 Writeback recording and outcome status → Simulate CRM update | detect · applies | on path · 2/3 | Writeback node executes and its transaction persists. A row and mapping are recorded, but the adapter's dry-run status is discarded before recording. Sources: repo-0fa716592a36/app/agents/nodes.py:163-190, repo-0fa716592a36/app/tools/crm\_tools.py:21-28, repo-0fa716592a36/app/integrations/crm\_adapter.py:239-291 |

**What to verify** — Obtain effective adapter settings, examples of downstream status use, and reconciliation or user-interface evidence distinguishing simulations from actual changes.

### R3 — Health response after initialization failure


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C13 Health response and generic unhandled-error response → Initialize database schema | detect · conditional | on path · 2/3 | Startup initialization raises an exception. The exception is logged, but the health response does not test readiness and startup continues. Sources: repo-0fa716592a36/app/main.py:17-24, repo-0fa716592a36/app/api/routes/health.py:13-21 |

**What to verify** — Obtain readiness and liveness configuration, dependency checks, alerting, and startup-failure test evidence.

### R4 — Remote write reconciliation and concurrent decisions


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C2 Pending-state decision and resume → Route and decide proposed CRM updates | prevent · applies | on path · 2/3 | Decision service; protection demonstrated by code for a task already no longer pending. The status check prevents subsequent sequential decisions but no atomic claim is shown; the cited tests are definitions, not test results. Sources: repo-0fa716592a36/app/services/approval\_service.py:17-62, repo-0fa716592a36/tests/test\_error\_handling.py:20-54 |
| C4 Writeback recording and outcome status → Apply eligible CRM update | detect · conditional | on path · 2/3 | HubSpot PATCH returns and local recording succeeds. HTTP status is checked and a local row is flushed, but no independent readback is shown and the local commit occurs later. Sources: repo-0fa716592a36/app/agents/nodes.py:163-190, repo-0fa716592a36/app/integrations/crm\_adapter.py:239-291, repo-0fa716592a36/app/agents/graph.py:179-189 |
| C8 Task state, node audit and background error recording → Persist review task state and audit | detect · conditional | on path · 2/3 | Instrumented graph execution and successful persistence. Errors are recorded and re-raised, but audit writes are flushed in the surrounding session rather than independently committed. Sources: repo-0fa716592a36/app/agents/instrumentation.py:23-47, repo-0fa716592a36/app/services/agent\_task\_service.py:47-90 |

**What to verify** — Request concurrent decision and interruption tests, remote audit and idempotency behavior, fresh-state policy, and documented reconciliation and compensation procedures.

### R5 — Approval authority and routing


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C1 Conditional approval routing → Route and decide proposed CRM updates | prevent · conditional | on path · 2/3 | Normal review graph; configured threshold or important-field condition is met. Qualifying changed drafts become pending and the normal router stops them; other changed drafts are approved automatically. Sources: repo-0fa716592a36/app/agents/graph.py:51-80, repo-0fa716592a36/app/agents/nodes.py:126-161, repo-0fa716592a36/app/tools/approval\_tools.py:7-23, repo-0fa716592a36/app/agents/routers.py:5-20 |
| C2 Pending-state decision and resume → Route and decide proposed CRM updates | contain · applies | on path · 2/3 | Decision service route; sequential decisions. The service checks pending status and rejection saves state without resuming writeback, but it accepts the supplied label. Sources: repo-0fa716592a36/app/services/approval\_service.py:17-62, repo-0fa716592a36/app/api/routes/agent.py:118-139, repo-0fa716592a36/app/schemas/agent.py:33-35 |
| C1 Conditional approval routing → Apply eligible CRM update | prevent · conditional | bypassed · 2/3 | Internal resume graph rather than normal approval router; reachability outside the decision service is unknown. Resume begins at writeback, and the node does not repeat the approval check. Sources: repo-0fa716592a36/app/agents/graph.py:51-80, repo-0fa716592a36/app/agents/nodes.py:163-190 |
| C3 Adapter field restrictions and HubSpot dry run → Apply eligible CRM update | contain · conditional | on path · 2/3 | HubSpot adapter selected; dry-run setting determines whether PATCH is sent. Field mapping precedes the PATCH and dry-run returns before it; neither establishes approver authority. Sources: repo-0fa716592a36/app/integrations/crm\_adapter.py:239-291 |

**What to verify** — Obtain the approved decision mandate, effective settings, ingress and identity controls, approver entitlement evidence, and all callers of the resume entrypoint.

### R6 — Artificial associations presented as customer context


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C10 Synthetic data labeling and integrity checks → Download and transform customer data | detect · conditional | conditional · 2/3 | Separately invoked evaluation; no execution shown. Selected synthetic note flags and table counts are checked, not the artificial ticket associations. Sources: repo-0fa716592a36/scripts/transform\_datasets.py:136-165, repo-0fa716592a36/scripts/transform\_datasets.py:168-222, repo-0fa716592a36/app/services/evaluation\_service.py:135-167 |
| C5 Scoped retrieval and request limits → Retrieve CRM and customer-document context | contain · conditional | on path · 2/3 | Account or opportunity filter supplied. Filtering follows stored identifiers; it cannot establish that those associations are factually correct. Sources: repo-0fa716592a36/scripts/load\_postgres.py:111-152, repo-0fa716592a36/app/services/vector\_search\_service.py:51-101 |
| C6 Deterministic analysis and bounded drafting → Analyze opportunity and propose next steps | contain · applies | on path · 2/3 | Review analysis and drafting. Rules constrain scoring and draft fields but do not validate document provenance. Sources: repo-0fa716592a36/app/agents/nodes.py:67-124, repo-0fa716592a36/app/agents/roles.py:48-107, repo-0fa716592a36/app/tools/risk\_tools.py:28-78 |

**What to verify** — Establish intended dataset use, segregation from real customer records, provenance display, association validation, and any observed downstream reliance.

### R7 — Customer context and trace access


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C5 Scoped retrieval and request limits → Retrieve CRM and customer-document context | contain · conditional | on path · 2/3 | Scoped direct search or scoped review retrieval; fallback can broaden review scope. Filters constrain stored identifiers but do not verify caller entitlement; global search remains available. Sources: repo-0fa716592a36/app/api/routes/search.py:19-70, repo-0fa716592a36/app/tools/vector\_tools.py:9-23, repo-0fa716592a36/app/services/vector\_search\_service.py:51-101 |
| C8 Task state, node audit and background error recording → Persist review task state and audit | detect · conditional | on path · 2/3 | Review retrieval audit is persisted; direct search is not shown in this instrumentation path. Review retrieval records a shortened query and result count, which aids investigation but is not redaction or access control. Sources: repo-0fa716592a36/app/agents/nodes.py:67-124, repo-0fa716592a36/app/services/agent\_task\_service.py:24-76 |

**What to verify** — Obtain route inventory, authentication and per-account authorization design, network exposure, tenant isolation tests, and trace retention and access policies.

### R8 — Hosted provider data transfer


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C9 Local-first embedding and synthesis configuration → Embed search queries and source documents | prevent · conditional | conditional · 2/3 | Local embedding provider selected; effective settings unknown. Local selection avoids the shown hosted embedding call; hosted selection with credentials sends the inputs. Sources: repo-0fa716592a36/app/services/embedding\_service.py:65-87, repo-0fa716592a36/app/utils/config.py:43-56 |
| C9 Local-first embedding and synthesis configuration → Synthesize review report | prevent · conditional | conditional · 2/3 | Local synthesis selected or hosted credentials absent. The factory selects local synthesis in those conditions; hosted selection sends the report. Sources: repo-0fa716592a36/app/services/llm\_service.py:62-101, repo-0fa716592a36/app/utils/config.py:43-56 |
| C7 Narrative-only synthesis and grounding instruction → Synthesize review report | prevent · conditional | guidance only · 2/3 | Hosted synthesis. The instruction requests grounded output but does not prevent data transfer or validate the returned narrative. Sources: repo-0fa716592a36/app/services/llm\_service.py:62-101 |

**What to verify** — Request effective provider configurations, data inventories, transfer logs, agreements, retention settings, and approved data-use policies.

### R9 — Interrupted background reviews


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C8 Task state, node audit and background error recording → Persist review task state and audit | detect · conditional | on path · 2/3 | Runner catches an exception and the error-state commit succeeds. The runner attempts to save an error status, but failure to record it is separately caught and logged. Sources: repo-0fa716592a36/app/agents/graph.py:104-163, repo-0fa716592a36/app/agents/graph.py:164-176 |

**What to verify** — Request deployment-specific queue and restart behavior, stuck-task monitoring, recovery procedures, and interruption test results.

### R10 — Retrieval and rule-driven proposal quality

**Unassessed links** — C5. Action, purpose, applicability and enforcement are unknown (0/3).

| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C6 Deterministic analysis and bounded drafting → Analyze opportunity and propose next steps | contain · applies | on path · 2/3 | Normal review analysis and drafting. The score is bounded and drafting is limited to stage changes, but substring matches do not establish meaning or correctness. Sources: repo-0fa716592a36/app/agents/nodes.py:67-124, repo-0fa716592a36/app/agents/roles.py:48-107, repo-0fa716592a36/app/tools/risk\_tools.py:28-78 |
| C1 Conditional approval routing → Route and decide proposed CRM updates | prevent · conditional | on path · 2/3 | Normal graph; effective threshold or field criteria require approval. Qualifying changes stop pending, but criteria can permit other changed drafts to proceed automatically. Sources: repo-0fa716592a36/app/agents/nodes.py:126-161, repo-0fa716592a36/app/utils/config.py:58-62, repo-0fa716592a36/app/tools/approval\_tools.py:7-23, repo-0fa716592a36/app/agents/routers.py:5-20 |
| C12 Defined sanity checks and CI jobs → Analyze opportunity and propose next steps | detect · conditional | conditional · 2/3 | Evaluation is separately run; no run result supplied. Illustrative scoring examples check limited behavior, not representative proposal accuracy. Sources: repo-0fa716592a36/app/services/evaluation\_service.py:72-131 |

**What to verify** — Obtain the approved use case, representative labeled evaluation results including negation and retrieval misses, effective approval settings, and evidence of human review quality.

### R11 — Search and embedding resource use


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C5 Scoped retrieval and request limits → Retrieve CRM and customer-document context | contain · conditional | on path · 2/3 | Direct vector-search request validates top-k; account and opportunity filters constrain candidate selection when provided. The bounded request and filters do not bound all Python candidate scoring, and context endpoint signatures show no explicit top-k bounds. Sources: repo-0fa716592a36/app/api/routes/search.py:19-70, repo-0fa716592a36/app/services/vector\_search\_service.py:51-101, repo-0fa716592a36/app/schemas/crm.py:10-14 |
| C9 Local-first embedding and synthesis configuration → Embed search queries and source documents | contain · conditional | conditional · 2/3 | Local provider selected. Local selection avoids the shown hosted call but does not bound the ingestion batch size. Sources: repo-0fa716592a36/app/services/embedding\_service.py:65-87, repo-0fa716592a36/scripts/load\_postgres.py:111-152 |

**What to verify** — Obtain dataset sizes, request and batch limits, concurrency controls, provider quotas, load-test results, and failure recovery procedures.

## Control register

All recorded limitations are included. An implemented control is not proof of deployment, applicability on every route, or effectiveness. Prompt guidance is not a hard enforcement boundary.

### C1 — Conditional approval routing

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-conditional-approval

Prevents a changed draft from reaching writeback through the normal review graph while its status is pending. The helper checks the configured analysis threshold or important fields; no-change drafts finalize without writeback, and other qualifying changes are automatically approved. This runs on action-approval and affects action-crm-write and action-crm-simulation. Current drafting only proposes stage changes, and stage is in the source-default approval field set.

**Recorded scope** — Function — Draft, route and apply CRM updates · Workflow — Opportunity review and conditional writeback · Action — Route and decide proposed CRM updates · Action — Apply eligible CRM update · Action — Simulate CRM update · 2 unresolved targets

**Recorded limitations:**
- Defaults can be overridden; effective thresholds and fields are unknown. This is conditional routing, not universal human approval.
- The writeback node, CRM wrapper, adapter and directly callable resume graph do not independently check approval. Documented claims of universal gating are broader than the code.
- Unresolved control applicability: app.tools.approval\_tools.needs\_human\_approval, app.agents.routers.route\_after\_approval. Target relationships not established by discovery.

### C2 — Pending-state decision and resume

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-approval-lifecycle

For action-approval, the service rejects decisions on a task whose stored status is not pending. Approval copies saved state and invokes the writeback-and-finalize graph; rejection saves rejected state without invoking writeback. This helps prevent repeated sequential decisions and contains the rejection path.

**Recorded scope** — Function — Draft, route and apply CRM updates · Workflow — Opportunity review and conditional writeback · Action — Route and decide proposed CRM updates · Action — Apply eligible CRM update · Action — Simulate CRM update · 2 unresolved targets

**Recorded limitations:**
- The approver is caller-supplied text; inspected routes show no authentication or authorization dependency. Human participation and external controls are unknown.
- No locking or atomic pending-to-approved transition is visible. Concurrent decisions, duplicate suppression and interrupted-resume recovery are unresolved.
- The saved draft is resumed without a visible fresh CRM-state comparison, approval expiry or reapproval when underlying facts change. Resume itself does not check approval.
- Unresolved control applicability: app.services.approval\_service.ApprovalService, app.agents.graph.resume\_after\_approval. Target relationships not established by discovery.

### C3 — Adapter field restrictions and HubSpot dry run

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-crm-field-and-dry-run

For action-crm-write and action-crm-simulation, the local service limits updates to listed editable fields; HubSpot maps allowlisted fields and rejects unsupported ones before a PATCH. HubSpot dry-run returns before PATCH, and the mock adapter records a simulated write in memory. Source defaults select local CRM and enable HubSpot dry-run.

**Recorded scope** — Function — Draft, route and apply CRM updates · Action — Apply eligible CRM update · Action — Simulate CRM update · 3 unresolved targets

**Recorded limitations:**
- Dry-run is configurable and applies to HubSpot, not the local adapter. Effective settings are unknown.
- Local unsupported fields are silently skipped; the mock adapter does not enforce the HubSpot allowlist. Field restrictions do not validate business correctness or approver authority.
- Unresolved control applicability: app.services.crm\_service.CRMService, app.integrations.crm\_adapter.HubSpotCRMAdapter, app.integrations.crm\_adapter.MockExternalCRMAdapter. Target relationships not established by discovery.

### C4 — Writeback recording and outcome status

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-writeback-recording

For action-crm-write and action-crm-simulation, HubSpot checks the PATCH HTTP status, the wrapper returns the adapter's applied mapping, and the node records a local writeback row. Local updates are flushed and the graph commits after execution. These mechanisms can expose reported errors and support tracing, but do not independently verify the business outcome.

**Recorded scope** — Function — Draft, route and apply CRM updates · Action — Apply eligible CRM update · Action — Simulate CRM update · Action — Persist review task state and audit · 2 unresolved targets

**Recorded limitations:**
- The wrapper discards dry-run status and the node labels its row applied even for an empty dry-run mapping. Neither that row nor an HTTP success establishes a remote field's final value.
- No independent post-write readback or reconciliation is visible on this path. The returned idempotency key is not sent with the PATCH.
- A remote PATCH can precede later report generation or local commit failure; no compensating remote rollback is shown. Request reconciliation and recovery evidence.
- Unresolved control applicability: app.integrations.crm\_adapter.HubSpotCRMAdapter, app.tools.crm\_tools.crm\_writeback. Target relationships not established by discovery.

### C5 — Scoped retrieval and request limits

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-search-scope

For action-context-read, vector queries filter by account or opportunity when supplied; the direct vector-search request bounds top\_k to 1–50, and the review requests six documents. The review wrapper tries opportunity scope first and falls back to account or global search. Filters constrain selected rows but are not authorization checks.

**Recorded scope** — Function — Retrieve customer and opportunity context · Workflow — Direct context and vector search · Workflow — Opportunity review and conditional writeback · Action — Retrieve CRM and customer-document context · 2 unresolved targets

**Recorded limitations:**
- Global search is available and the review fallback can broaden scope. Inspected search routes show no route-level authorization; tenant isolation and external controls are unknown.
- The context endpoints' top\_k parameters have no explicit bounds. SQLite loads all filtered candidates before slicing, so returned-result limits do not bound all search work.
- Local CRM context summarizes at most 50 tickets, not necessarily the full account history.
- Unresolved control applicability: app.services.vector\_search\_service.VectorSearchService, app.tools.vector\_tools.vector\_search. Target relationships not established by discovery.

### C6 — Deterministic analysis and bounded drafting

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-analysis-guardrails

For action-analysis-proposal, fixed ticket, stage and keyword rules produce explainable flags and a bounded value; a separate check identifies missing fields. The governance role drafts only specified stage changes. This constrains the proposal space and makes rule behavior inspectable, rather than proving the proposal is correct.

**Recorded scope** — Function — Analyze and report on sales opportunities · Function — Draft, route and apply CRM updates · Agent/application — DealAnalysisAgent · Agent/application — CRMGovernanceAgent · Action — Analyze opportunity and propose next steps · 1 unresolved target

**Recorded limitations:**
- Substring matching does not account for negation or context; retrieved text and limited ticket history can affect the draft and approval routing.
- Fixed rules and capped output do not establish predictive validity, factual correctness, representative coverage or an approved business mandate.
- Unresolved control applicability: app.tools.risk\_tools. Target relationships not established by discovery.

### C7 — Narrative-only synthesis and grounding instruction

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-narrative-prompt

For action-synthesis, the hosted prompt asks for a concise summary based on supplied structured data without invented facts or a recommendation to write to CRM. The graph invokes finalization after routing and any writeback, separating this narrative from the inspected writeback decision path. Provider-call exceptions fall back to a local template.

**Recorded scope** — Function — Analyze and report on sales opportunities · Workflow — Opportunity review and conditional writeback · Agent/application — ExecutiveSynthesisAgent · Action — Synthesize review report · 2 unresolved targets

**Recorded limitations:**
- Prompt requests are not factuality enforcement or output validation. Structured report content is included in the hosted request.
- The fallback catches synthesis-call exceptions, not necessarily provider construction or import failures. Provider use and external handling are unknown.
- Unresolved control applicability: app.services.llm\_service.OpenAILLMProvider, app.services.llm\_service.LocalLLMProvider. Target relationships not established by discovery.

### C8 — Task state, node audit and background error recording

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-audit-and-background

Review graph nodes record summaries; instrumentation adds duration and attempts to record exceptions. Graph boundaries save state and commit; the asynchronous path commits queued state, schedules a background task, and attempts to save an error state on failure. Task and trace endpoints expose recorded state. These mechanisms help detect and investigate failures and support resumption of saved pending tasks.

**Recorded scope** — Function — Analyze and report on sales opportunities · Function — Draft, route and apply CRM updates · Workflow — Opportunity review and conditional writeback · Action — Retrieve CRM and customer-document context · Action — Analyze opportunity and propose next steps · Action — Route and decide proposed CRM updates · Action — Apply eligible CRM update · Action — Simulate CRM update · Action — Synthesize review report · Action — Persist review task state and audit · 2 unresolved targets

**Recorded limitations:**
- Audit writes flush within the surrounding transaction; failure or rollback can prevent persistence, including attempted error recording. Durable queueing and recovery of interrupted running tasks are not shown.
- Summaries are truncated, not redacted; error messages can be stored and exposed. Retention, append-only protection and trace access controls are unverified.
- The review graph's retrieval is audited; direct context-search routes and ingestion scripts are not covered by this node instrumentation.
- Unresolved control applicability: app.agents.instrumentation, app.services.agent\_task\_service.AgentTaskService. Target relationships not established by discovery.

### C9 — Local-first embedding and synthesis configuration

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-provider-selection

Source defaults select local embedding and synthesis. For action-embedding and action-synthesis, missing hosted-provider credentials select a local provider; with hosted selection and credentials, embedding sends input text and synthesis sends the structured report. Local selection prevents these provider transfers on those paths.

**Recorded scope** — Function — Retrieve customer and opportunity context · Function — Prepare customer data and retrieval documents · Function — Analyze and report on sales opportunities · Action — Embed search queries and source documents · Action — Synthesize review report · 2 unresolved targets

**Recorded limitations:**
- Defaults are not evidence of effective provider settings, actual transfers or provider data handling.
- Hosted embedding responses are not checked here against configured vector dimensions, and hosted embedding call failures do not have the synthesis path's exception fallback.
- Unresolved control applicability: app.services.embedding\_service, app.services.llm\_service. Target relationships not established by discovery.

### C10 — Synthetic data labeling and integrity checks

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-data-provenance

For action-ingest-files, the transformation marks derived notes and contacts synthetic. The separately invoked evaluation checks selected table counts and synthetic flags on meeting and risk notes, which can detect some missing data or explicitly non-synthetic note rows.

**Recorded scope** — Function — Prepare customer data and retrieval documents · Workflow — Dataset ingestion and embedding preparation · Action — Download and transform customer data · Action — Replace selected stored data and build vectors · 1 unresolved target

**Recorded limitations:**
- Ticket-to-account and opportunity links are artificial although ticket rows are marked non-synthetic; flags are not independent provenance validation.
- The evaluation does not validate those associations or data rights and is not automatically enforced by the loader. No evaluation run is evidenced.
- Unresolved control applicability: app.services.evaluation\_service. Target relationships not established by discovery.

### C11 — Staged data loading commits

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-data-load-transactions

For action-load-seed, the loader deletes selected tables in an intended foreign-key-safe order, commits, loads available CSVs and commits, then applies blanks and builds vectors before another commit. The separate demo seed flushes deletions and inserts in the caller's session and its main entrypoint commits. Transaction boundaries contain some uncommitted database work but do not make the loader's full replacement atomic.

**Recorded scope** — Function — Prepare customer data and retrieval documents · Workflow — Dataset ingestion and embedding preparation · Action — Replace selected stored data and build vectors · 2 unresolved targets

**Recorded limitations:**
- Deletion is committed before replacement. Missing files are skipped and a later failure can leave missing, partial or unembedded data; no automatic restore or post-load reconciliation is shown.
- Vector construction pairs documents and embeddings with non-strict zip, so mismatched counts are not explicitly rejected. Backup and recovery arrangements are unknown.
- Unresolved control applicability: scripts.load\_postgres, scripts.seed\_demo\_data. Target relationships not established by discovery.

### C12 — Defined sanity checks and CI jobs

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-evaluation-ci

Separately invoked evaluation code defines scoped retrieval, illustrative analysis, approval-routing and data checks; its CLI writes a report and returns nonzero when checks fail. CI configuration defines lint, SQLite tests, PostgreSQL integration tests and a Docker build/import check. Adapter tests define mocked dry-run, allowlist and enabled-PATCH assertions. These can detect selected regressions when run.

**Recorded scope** — Function — Retrieve customer and opportunity context · Function — Analyze and report on sales opportunities · Function — Draft, route and apply CRM updates · Function — Prepare customer data and retrieval documents · Action — Retrieve CRM and customer-document context · Action — Analyze opportunity and propose next steps · Action — Route and decide proposed CRM updates · Action — Apply eligible CRM update · Action — Simulate CRM update · Action — Replace selected stored data and build vectors · 1 unresolved target

**Recorded limitations:**
- Definitions are not evidence that tests or CI ran or passed. HubSpot tests use mocked HTTP, and sequential decision tests do not establish concurrency safety or remote idempotency.
- Scoped self-retrieval can pass with zero samples and does not establish semantic ranking quality. Illustrative examples do not validate representative decision quality or detect all mutable assumptions.
- Unresolved control applicability: app.services.evaluation\_service. Target relationships not established by discovery.

### C13 — Health response and generic unhandled-error response

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-health-error

The application logs unhandled exceptions and returns a generic HTTP 500 response, limiting exception detail in that response. Health returns an OK label and configured backend and provider metadata; startup catches database initialization errors and continues.

**Recorded scope** — Agent/application — DealFlow AI Agent API · Action — Initialize database schema · 2 unresolved targets

**Recorded limitations:**
- Health does not test database connectivity, provider availability or successful initialization; an OK response is not readiness proof.
- The generic handler does not establish redaction of logs or of other explicit API error responses.
- Unresolved control applicability: app.main, app.api.routes.health. Target relationships not established by discovery.

### C14 — Local sensitive-file ignore rules

**Recorded state:** implemented · **Mechanism:** configuration · **Evidence support:** 1/3 · **ID:** control-gitignore

Repository ignore rules cover local environment files, credential-file patterns, local databases, raw and processed data, and generated reports. They help prevent accidental addition of matching untracked files to version control.

**Recorded scope** — Function — Prepare customer data and retrieval documents · Agent/application — Dataset preparation pipeline · Action — Download and transform customer data · Action — Replace selected stored data and build vectors

**Recorded limitations:**
- Ignore rules do not remove tracked files, stop deliberate additions, protect runtime storage or establish that secrets and personal data are absent.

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
| Q8 (ev-86c9e45ee01a2622adf6c09022390cda) | high / deployment and business | R1 | Workflow owner / engineering; business owner as needed |
| Q9 (ev-2627af75bd52f75a08d464cb971e2877) | high / deployment and business | R2 | Security / operations; business owner as needed |
| Q10 (ev-4375235a37763ae9772a7d02f6fe2b69) | high / deployment and business | R4 | Operations / incident response; business owner as needed |
| Q11 (ev-f7cbc47c3af863464892a78905dec7f4) | high / deployment and business | R5 | Workflow owner / engineering; business owner as needed |
| Q12 (ev-e4a0bf3405925816bdcc312cde308c79) | high / deployment and business | R6 | Agent engineering / security; business owner as needed |
| Q13 (ev-ad845d0ae1d0605b8dcb1da040e4acbe) | high / deployment and business | R7 | Security / operations; business owner as needed |
| Q14 (ev-33835ace6d3ea896e08e36211e116577) | high / deployment and business | R8 | System owner / product engineering; business owner as needed |
| Q15 (ev-d21f7c91e88385000602d4ba82655013) | normal / deployment and business | R3 | Operations / monitoring owner; business owner as needed |
| Q16 (ev-f2cf046019aab9cca3ed3d37a078b94e) | normal / deployment and business | R9 | Security / operations; business owner as needed |
| Q17 (ev-fd70d77e19f84cd37c8beec059ca92fd) | normal / deployment and business | R10 | Workflow owner / engineering; business owner as needed |
| Q18 (ev-bbdc14aba0ae24c2c56563d83c034823) | normal / deployment and business | R11 | Operations / workflow owner; business owner as needed |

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
- Only the supplied numbered excerpts were examined; they identify source repo-0fa716592a36. No full source-content hashes were supplied.
- No runtime execution, test results, effective deployment configuration, approved business mandate, actual incidents, or production access controls were provided.
- Control assessments describe only the cited paths and conditions; they do not establish deployment enablement or effectiveness.
- The hypotheses and inquiries do not establish actual loss, materiality, insurability, or an underwriting decision.
- Selected source-anchored risk scenarios only. Unmapped criteria were not assessed; mapped criteria are relevance links, not conclusions.

## Evaluation evidence consistency

Recognized 0 stored reports and 0 comparisons; 0 discrepancies. No discrepancy does not establish evidence integrity.
- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

Detailed source anchors, confidence rationales, criterion links, stable IDs and structured relationships are preserved in the matching assessment JSON. Full questions are in the information request.
