# crm-risk ontology

Version 3 · in review at scan time · 62 concepts · 87 relationships

Arrows show containment from domain to business function to workflow. A standalone node has no direct parent shown here.

```mermaid
flowchart TD
    n0["Domain · Sales operations"]
    n1["Business Function · Sales opportunity review"]
    n2["Workflow · Approval and resume workflow"]
    n3["Workflow · Customer data preparation workflow"]
    n4["Workflow · Opportunity review workflow"]
    n0 --> n1
    n1 --> n2
    n1 --> n4
```

Source commit 08d73b26bc71b33561c76451b7758c7ce1d3059f · [Full evidence and identifiers](ontology.json) · [Schema](ontology.schema.json)

## Review questions

### Ambiguities (11)

- The repository names four bounded role objects as agents, but the context and analysis roles are fixed wrappers; they are not separately promoted to AGENT concepts. The governance and synthesis roles select outputs using bounded rules, not free-form autonomy.
- The approved status does not by itself distinguish a caller-submitted decision from automatic approval. A supplied approver string does not establish authenticated identity or human review.
- HubSpot is an available integration, but synchronous and background review validate the opportunity against the local CRM first; coverage for external-only opportunities is unresolved.
- The applied label on a writeback record does not establish that a remote update occurred. The mock adapter and HubSpot dry-run are simulated effects.
- The identified business domain is sales operations. No insurance underwriting workflow or approved business mandate is established by the supplied code.
- The API consumer is an inferred external caller, not an authenticated or verified human role.
- The approved state covers both caller-submitted and automatic approval; it does not by itself establish human review.
- The customer-data preparation workflow is implemented by scripts, but the fixed inventory has no corresponding script application or business-function key.
- The fixed inventory has no action for creating a queued review or recording node audit entries, leaving review\_queued and some traceability paths without action-level parents.
- The fixed inventory has no background-failure action for review\_error, nor an event representing receipt of a decision.
- HubSpot context contains deal and best-effort company data; unlike local context, it does not supply the same contact and ticket summary fields.

### Contradictions (7)

- repo-0fa716592a36:app/integrations/crm\_adapter.py lines 17-18 and repo-0fa716592a36:app/tools/crm\_tools.py lines 3-7 claim human approval gates every graph writeback; repo-0fa716592a36:app/agents/nodes.py lines 154-160 implements an automatic approval path for qualifying changes, and repo-0fa716592a36:app/tools/crm\_tools.py lines 21-28 delegates writeback without checking approval.
- repo-0fa716592a36:README.md lines 113-116 says the synthetic dataset join is flagged, but repo-0fa716592a36:scripts/transform\_datasets.py lines 139-166 writes artificially associated support tickets with is\_synthetic set to false. The record flag does not identify the artificial association.
- repo-0fa716592a36:app/agents/nodes.py lines 162-174 labels each created writeback record applied, while repo-0fa716592a36:app/integrations/crm\_adapter.py lines 244-258 returns a dry-run result with no PATCH and no applied changes; repo-0fa716592a36:app/tools/crm\_tools.py lines 21-28 discards the adapter status.
- repo-0fa716592a36:scripts/generate\_synthetic\_layer.py lines 9-10 claims deterministic synthetic rows, while repo-0fa716592a36:scripts/generate\_synthetic\_layer.py lines 64-70 uses Python's built-in hash for missing-field selection, which can vary across processes.
- repo-0fa716592a36:app/integrations/crm\_adapter.py lines 17–18 and repo-0fa716592a36:app/tools/crm\_tools.py lines 3–7 claim every graph writeback is human-gated, while repo-0fa716592a36:app/agents/nodes.py lines 125–160 includes automatic approval for qualifying changes and repo-0fa716592a36:app/agents/routers.py lines 15–20 routes approved changes to writeback. The wrapper also delegates directly without an approval check.
- repo-0fa716592a36:app/agents/nodes.py lines 162–177 records writeback status as applied even when repo-0fa716592a36:app/integrations/crm\_adapter.py lines 244–258 returns a dry-run result with no applied changes. The mock adapter also labels its simulation applied without mutating the local database.
- repo-0fa716592a36:README.md lines 113–116 says the synthetic join is flagged, but repo-0fa716592a36:scripts/transform\_datasets.py lines 139–166 assigns artificial ticket associations while marking the ticket rows non-synthetic; the flag does not identify the artificial association.

### Limitations (23)

- This is a first-pass concept inventory; relationships and unmapped reference IDs are intentionally deferred. Some workflow-to-participant and action-to-integration links remain to be established in the relationship pass.
- Only static source and the supplied semantic inventory were inspected. No code, tests, CI jobs, integrations or deployments were executed or independently verified. Test definitions, including repo-0fa716592a36:tests/test\_human\_approval.py and repo-0fa716592a36:tests/test\_crm\_adapter.py, are not test results.
- The endpoint inventory inspected includes review, asynchronous review, task status, trace, approval, rejection, vector search, account context, opportunity context, health and root. No route-level authentication or authorization dependency is visible in the inspected business routes; external controls and effective deployment are unknown.
- Opportunity context uses at most 50 account tickets without explicit ordering in repo-0fa716592a36:app/services/crm\_service.py lines 33-40. Workflow document retrieval can broaden scope as shown in repo-0fa716592a36:app/tools/vector\_tools.py lines 15-22; identifier filtering is not an authorization control.
- Approval concurrency and atomicity are unresolved. The resume entrypoint does not itself validate approval, and the adapter-level writeback methods do not enforce it.
- The synthetic support-to-CRM associations are not evidence of real customer relationships. Actual data provenance, licensing, loaded records and downstream use require independent evidence.
- The data loader commits deletion before loading and skips missing files; partial or absent loaded data is possible if execution fails or inputs are incomplete. No execution is evidenced.
- Local and HubSpot editable-field policies differ: the local service silently skips disallowed fields, whereas HubSpot rejects them. Effective adapter and dry-run settings are not established.
- External provider configuration, data handling, network connectivity and successful external effects are unverified. OpenAI package availability and embedding dimensional compatibility also require confirmation.
- The health endpoint reports configuration-derived information and does not establish database or provider readiness. Startup can continue after database initialization failure.
- No complete migration history, permission model, retention policy, deployment configuration, production operations or actual human-review evidence was supplied. Request effective configuration, access-control design, deployment records, data provenance and independently recorded test results before relying on those matters.
- Other indexed documentation, scripts, tests and configuration were reviewed through the supplied semantic inventory rather than all being read in full; no claim of exhaustive source coverage is made.
- Analysis is static and limited to the supplied repository and inventory. No code or tests were executed; test definitions and documentation claims are not run evidence.
- Effective deployment, configuration, external access controls, business authorization and actual human review are not established. The supplied review and decision routes show no route-level authentication or authorization dependency.
- The synchronous review validates against the local CRM before adapter retrieval; the background runner also validates locally. Coverage for opportunities existing only in HubSpot is unresolved.
- Opportunity search may broaden to account or global scope after no opportunity hits. Identifier filtering is not authorization. The POST search bound does not establish a bound on context endpoint query parameters.
- Local ticket summaries use at most 50 account tickets without explicit ordering. Signal matching uses substrings and is not evidence of calibration or factual accuracy.
- The resume entrypoint itself does not validate approval. Decision handling checks pending status, but locking and concurrent decision behavior are unresolved; rejection does not record the supplied approver in the shown state or audit entry.
- The HubSpot idempotency key is returned but is not sent with the PATCH. External write success, provider availability and effective dry-run settings are unverified.
- Audit methods flush within the caller's transaction; durable, complete or tamper-resistant audit coverage is not established. Health reports settings rather than checking database or provider readiness.
- The loader commits deletion before loading available files, so a missing input or later failure can leave partial data. The synthetic associations are not proof of actual customer relationships.
- No approved business mandate, underwriting outcome, production use or successful CI run is established. Request effective configuration, access-control evidence, data provenance, representative validation and actual execution records to resolve these gaps.
- The health, task-status, account-context and opportunity-context endpoints were inspected; the fixed inventory does not provide separate actions for all of them. The preparation scripts likewise lack an evidenced application participant in the fixed keys.

### Hierarchy Gaps (5)

- customer\_data\_preparation — missing performer
- customer\_data\_preparation\_workflow — isolated workflow
- recommend\_sales\_next\_steps — missing target or effect
- review\_error — isolated state
- review\_queued — isolated state

Unmapped evidence references in the JSON file — 67.

## How the assessment uses these concepts

| Assessment node | Ontology concepts | Reason |
| --- | --- | --- |
| Retrieve customer and opportunity context | Opportunity context retrieval | The cited role and routes retrieve structured CRM context and documents, matching opportunity context retrieval; direct global search is additional scope. |
| Analyze and report on sales opportunities | Sales opportunity review, Deal signal analysis, Review report synthesis | The cited role and report node implement deal analysis, recommendations and narrative synthesis within opportunity review. |
| Draft, route and apply CRM updates | CRM change governance, Approval decision handling, CRM writeback | The cited nodes, decision service and adapter separately implement drafting and routing, decision handling, and writeback or simulation. |
| Prepare customer data and retrieval documents | Customer data preparation | The cited transformation and loader construct associations and prepare stored and embedded customer records. |
| DealFlow AI Agent API | DealFlow review application | The cited application mounts the review and search routers and exposes review execution. |
| CustomerContextAgent | Unmatched | The cited CustomerContextAgent is a bounded retrieval role; the supplied candidate vocabulary has no corresponding agent concept. Propose adding one. |
| DealAnalysisAgent | Unmatched | The cited DealAnalysisAgent delegates analysis and missing-field detection, but the candidate vocabulary has no corresponding agent concept. Propose adding one. |
| CRMGovernanceAgent | CRM governance agent | The cited role drafts changes and delegates approval determination, matching the proposed governance agent. |
| ExecutiveSynthesisAgent | Executive synthesis agent | The cited role recommends actions and delegates report synthesis, matching the proposed synthesis agent. |
| Dataset preparation pipeline | Unmatched | The cited command targets and loader identify a script collection; no candidate application concept represents it. Propose adding one without implying separate deployment. |
| Opportunity review and conditional writeback | Opportunity review workflow, Approval and resume workflow | The cited graph assembles the review and resume paths; the decision service invokes resume only for a pending approval. |
| Direct context and vector search | Unmatched | The cited direct search and context routes operate outside the review graph. The vocabulary has search capabilities but no matching workflow concept; propose adding one. |
| Dataset ingestion and embedding preparation | Customer data preparation workflow | The cited command targets, transformation and loader implement the proposed customer-data preparation workflow. |

## Domain

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Sales operations | Management and review of sales opportunities and related customer context. | inferred | README.md:10-18 |

## Business Function

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Sales opportunity review | Produce a review of a sales opportunity with customer context and recommended next steps. | implemented | app/agents/nodes.py:185-209 |

## Workflow

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Approval and resume workflow | Handle a pending decision and, on approval, resume writeback and report finalization. | implemented | app/services/approval\_service.py:17-62, app/agents/graph.py:71-81 |
| Customer data preparation workflow | Download, transform, link and load CRM and support data for retrieval. | implemented | scripts/download\_datasets.py:33-54, scripts/load\_postgres.py:43-83, scripts/transform\_datasets.py:55-90 |
| Opportunity review workflow | Retrieve context, analyze a deal, draft changes, route approval and finalize a report. | implemented | app/agents/graph.py:33-68, app/api/routes/agent.py:47-69 |

## Agent

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| CRM governance agent | Bounded role that selects a proposed CRM change and determines whether approval criteria apply. | implemented | app/agents/roles.py:59-81 |
| Executive synthesis agent | Bounded role that selects recommended next steps and synthesizes a review narrative. | implemented | app/agents/roles.py:95-126 |

## Application

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| DealFlow review application | FastAPI application exposing review, context, search and operational endpoints. | implemented | app/main.py:26-37 |

## Actor

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| API consumer | External principal that submits reviews, retrieves results or sends approval decisions. | declared only | README.md:23-27, app/api/routes/agent.py:47-78 |

## Capability

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Approval decision handling | Accept approval or rejection for a pending review task. | implemented | app/services/approval\_service.py:17-62 |
| CRM change governance | Draft opportunity changes and route qualifying drafts for a decision. | conflicting | app/integrations/crm\_adapter.py:10-18, app/agents/nodes.py:125-160 |
| CRM writeback | Apply or simulate opportunity field changes through the selected CRM adapter. | implemented | app/integrations/crm\_adapter.py:86-98, app/integrations/crm\_adapter.py:239-272 |
| Customer data preparation | Transform source data, construct synthetic associations and prepare searchable documents. | implemented | scripts/load\_postgres.py:112-153, scripts/transform\_datasets.py:122-166 |
| Deal signal analysis | Derive heuristic deal signals and identify missing opportunity fields. | implemented | app/tools/risk\_tools.py:27-78 |
| Opportunity context retrieval | Retrieve structured CRM context and related customer documents. | implemented | app/agents/nodes.py:50-77 |
| Review report synthesis | Produce recommendations and a narrative from review findings. | implemented | app/agents/roles.py:104-126 |
| Review traceability | Record task state and node audit entries and expose a task trace. | implemented | app/api/routes/agent.py:80-116, app/services/agent\_task\_service.py:44-74 |

## Sub Capability

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Customer document search | Search embedded customer documents globally or by opportunity or account. | implemented | app/services/vector\_search\_service.py:44-96 |
| Missing opportunity field detection | Identify configured-in-code opportunity fields treated as missing. | implemented | app/tools/risk\_tools.py:68-78 |
| Structured CRM context retrieval | Assemble opportunity, account, contact and ticket-summary data. | implemented | app/services/crm\_service.py:42-61 |

## Action

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Analyze deal signals | Compute heuristic findings from ticket counts, deal stage and retrieved text. | implemented | app/tools/risk\_tools.py:27-65 |
| Apply local opportunity update | Change permitted fields on a locally stored opportunity. | implemented | app/services/crm\_service.py:63-78 |
| Approve pending review | Record a caller-supplied approval label and resume an eligible task. | implemented | app/services/approval\_service.py:17-35 |
| Detect missing opportunity fields | List opportunity fields whose values meet the implementation's missing-value rule. | implemented | app/tools/risk\_tools.py:68-78 |
| Download source datasets | Fetch the configured CRM and support datasets from Kaggle. | implemented | scripts/download\_datasets.py:33-54 |
| Draft CRM update | Propose opportunity field changes without applying them. | implemented | app/agents/roles.py:69-81 |
| Link support records to opportunities | Construct artificial account and opportunity associations for support records. | implemented | scripts/transform\_datasets.py:139-166 |
| Load customer data | Replace selected stored data with available processed records and embedded documents. | implemented | scripts/load\_postgres.py:43-83 |
| Patch HubSpot deal | Send a permitted deal-property update to HubSpot when dry-run is disabled. | implemented | app/integrations/crm\_adapter.py:239-272 |
| Recommend sales next steps | Select suggested follow-up actions from review findings. | implemented | app/agents/roles.py:104-122 |
| Reject pending review | Mark an eligible task rejected without invoking writeback. | implemented | app/services/approval\_service.py:37-62 |
| Retrieve opportunity context | Read a structured snapshot of an opportunity and related customer information. | implemented | app/agents/nodes.py:50-63 |
| Retrieve task trace | Return ordered audit entries for a review task. | implemented | app/api/routes/agent.py:80-116 |
| Route approval | Determine whether a draft pauses, proceeds automatically or skips writeback. | implemented | app/agents/nodes.py:125-160 |
| Search customer documents | Retrieve ranked documents using a query and optional business-object scope. | implemented | app/api/routes/search.py:18-28, app/tools/vector\_tools.py:8-22 |
| Simulate CRM update | Return a simulated or dry-run update without applying the corresponding external change. | implemented | app/integrations/crm\_adapter.py:244-258, app/integrations/crm\_adapter.py:136-150 |
| Synthesize review report | Generate a narrative from an assembled structured review. | implemented | app/agents/nodes.py:185-209 |

## Constraint

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Conditional approval rule | Approval is required for a draft when its heuristic result meets the configured threshold or it changes a configured important field. | implemented | app/tools/approval\_tools.py:7-23 |
| HubSpot dry-run control | When enabled, HubSpot writeback returns a proposal without sending PATCH. | implemented | app/utils/config.py:64-72, app/integrations/crm\_adapter.py:239-263 |
| HubSpot field allowlist | HubSpot writeback rejects fields outside its mapped property allowlist. | implemented | app/integrations/crm\_adapter.py:155-163, app/integrations/crm\_adapter.py:275-294 |
| Pending decision precondition | Approval and rejection services accept decisions only for tasks currently marked pending. | implemented | app/services/approval\_service.py:21-48 |
| Vector search request limit | The vector-search request schema bounds the number of requested results. | implemented | app/schemas/crm.py:9-13 |

## Entity

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| CRM update draft | Proposed field changes and rationale for an opportunity. | implemented | app/agents/roles.py:69-81 |
| CRM writeback record | Task-linked record of an attempted or reported opportunity writeback. | conflicting | app/integrations/crm\_adapter.py:244-258, app/agents/nodes.py:162-183 |
| Customer account | CRM account associated with opportunities and contacts. | implemented | app/db/models.py:53-67 |
| Customer contact | Person-related CRM contact record associated with an account. | implemented | app/db/models.py:70-81 |
| Customer note | Client, risk or meeting note associated with customer context. | implemented | app/db/models.py:125-165 |
| Opportunity review report | Review output containing findings, recommendations, CRM proposal and narrative. | implemented | app/agents/nodes.py:185-209 |
| Review audit entry | Stored node-level status, summaries, timing and error information. | implemented | app/db/models.py:212-225 |
| Review task | Identified review request with execution state, approval state and serialized workflow data. | implemented | app/db/models.py:189-209 |
| Sales opportunity | CRM deal record with an identifier, account, stage and commercial fields. | implemented | app/db/models.py:84-99 |
| Searchable customer document | Stored document content and embedding with source and business-object identifiers. | implemented | app/db/models.py:171-183 |
| Support ticket | Customer support record with status, priority and descriptive content. | implemented | app/db/models.py:105-122 |

## State

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Approved | Approval status set by a decision request or automatically by routing. | implemented | app/agents/nodes.py:154-160, app/services/approval\_service.py:30-34 |
| Pending approval | A draft requiring a decision has paused the review workflow. | implemented | app/agents/nodes.py:141-153 |
| Rejected | A pending task has been marked rejected. | implemented | app/services/approval\_service.py:49-62 |
| Review completed | A review has reached report finalization. | implemented | app/agents/nodes.py:204-209 |
| Review error | Background review state indicating failure or an unknown opportunity. | implemented | app/agents/graph.py:147-175 |
| Review queued | A background review task has been created for later execution. | implemented | app/agents/graph.py:105-123 |

## Integration

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| HubSpot CRM API | External CRM boundary for deal and company reads and optional deal updates. | implemented | app/integrations/crm\_adapter.py:260-272, app/integrations/crm\_adapter.py:201-225 |
| Kaggle dataset service | External source for CRM and support datasets used by the preparation scripts. | implemented | scripts/download\_datasets.py:33-46 |
| OpenAI API | Optional external boundary for report synthesis and text embeddings. | implemented | app/services/llm\_service.py:71-89, app/services/embedding\_service.py:76-78 |

## Relationships

| From | Relationship | To | Sources |
| --- | --- | --- | --- |
| Analyze deal signals | acts on | Sales opportunity | app/tools/risk\_tools.py:45-50 |
| Analyze deal signals | acts on | Searchable customer document | app/tools/risk\_tools.py:52-62 |
| API consumer | performs | Approve pending review | app/api/routes/agent.py:119-127 |
| API consumer | performs | Reject pending review | app/api/routes/agent.py:130-139 |
| API consumer | performs | Retrieve task trace | app/api/routes/agent.py:80-116 |
| API consumer | triggers | Opportunity review workflow | app/api/routes/agent.py:47-69 |
| Apply local opportunity update | acts on | Sales opportunity | app/services/crm\_service.py:63-78 |
| Apply local opportunity update | produces | CRM writeback record | app/agents/nodes.py:162-177, app/integrations/crm\_adapter.py:86-98 |
| Approval decision handling | contains | Approve pending review | app/services/approval\_service.py:17-35 |
| Approval decision handling | contains | Reject pending review | app/services/approval\_service.py:37-62 |
| Approval and resume workflow | contains | DealFlow review application | app/api/routes/agent.py:119-139 |
| Approve pending review | acts on | Review task | app/services/approval\_service.py:17-35 |
| Approve pending review | transitions to | Approved | app/services/approval\_service.py:30-35 |
| Approve pending review | triggers | Approval and resume workflow | app/services/approval\_service.py:30-35, app/agents/graph.py:71-81 |
| Conditional approval rule | constrains | Route approval | app/tools/approval\_tools.py:7-23, app/agents/nodes.py:125-153 |
| Customer contact | part of | Customer account | app/db/models.py:70-81 |
| CRM change governance | contains | Draft CRM update | app/agents/roles.py:69-81 |
| CRM change governance | contains | Route approval | app/agents/nodes.py:125-160 |
| CRM governance agent | performs | CRM change governance | app/agents/roles.py:69-84 |
| CRM writeback | contains | Apply local opportunity update | app/integrations/crm\_adapter.py:86-98 |
| CRM writeback | contains | Patch HubSpot deal | app/integrations/crm\_adapter.py:239-272 |
| CRM writeback | contains | Simulate CRM update | app/integrations/crm\_adapter.py:239-258, app/integrations/crm\_adapter.py:136-150 |
| CRM writeback record | part of | Review task | app/db/models.py:230-246 |
| Customer data preparation | contains | Download source datasets | Makefile:32-48 |
| Customer data preparation | contains | Link support records to opportunities | scripts/transform\_datasets.py:139-166 |
| Customer data preparation | contains | Load customer data | scripts/load\_postgres.py:43-83 |
| Customer document search | contains | Search customer documents | app/services/vector\_search\_service.py:51-60 |
| Deal signal analysis | contains | Analyze deal signals | app/agents/nodes.py:79-88 |
| Deal signal analysis | contains | Missing opportunity field detection | app/agents/roles.py:47-56 |
| DealFlow review application | performs | Approval decision handling | app/api/routes/agent.py:119-139 |
| DealFlow review application | performs | CRM writeback | app/agents/graph.py:60-81, app/agents/nodes.py:162-165 |
| DealFlow review application | performs | Deal signal analysis | app/api/routes/agent.py:47-52, app/agents/graph.py:52-57 |
| DealFlow review application | performs | Opportunity context retrieval | app/api/routes/search.py:32-70 |
| DealFlow review application | performs | Review traceability | app/api/routes/agent.py:80-116 |
| Detect missing opportunity fields | acts on | Sales opportunity | app/tools/risk\_tools.py:68-78 |
| Download source datasets | integrates with | Kaggle dataset service | scripts/download\_datasets.py:33-46 |
| Draft CRM update | acts on | Sales opportunity | app/agents/roles.py:69-81 |
| Draft CRM update | produces | CRM update draft | app/agents/roles.py:69-81 |
| Executive synthesis agent | performs | Review report synthesis | app/agents/roles.py:104-126 |
| HubSpot dry-run control | constrains | Patch HubSpot deal | app/integrations/crm\_adapter.py:239-263 |
| HubSpot field allowlist | constrains | Patch HubSpot deal | app/integrations/crm\_adapter.py:275-294, app/integrations/crm\_adapter.py:239-243 |
| HubSpot field allowlist | constrains | Simulate CRM update | app/integrations/crm\_adapter.py:239-258 |
| Link support records to opportunities | acts on | Sales opportunity | scripts/transform\_datasets.py:142-145 |
| Link support records to opportunities | acts on | Support ticket | scripts/transform\_datasets.py:139-166 |
| Link support records to opportunities | produces | Customer note | scripts/transform\_datasets.py:169-201 |
| Load customer data | integrates with | OpenAI API | scripts/load\_postgres.py:147-151, scripts/load\_postgres.py:112-114, app/services/embedding\_service.py:64-86 |
| Load customer data | produces | Searchable customer document | scripts/load\_postgres.py:112-153 |
| Missing opportunity field detection | contains | Detect missing opportunity fields | app/tools/risk\_tools.py:68-78 |
| Sales opportunity | part of | Customer account | app/db/models.py:84-101 |
| Opportunity context retrieval | contains | Customer document search | app/agents/nodes.py:65-77 |
| Opportunity context retrieval | contains | Structured CRM context retrieval | app/agents/nodes.py:50-63 |
| Opportunity review workflow | contains | CRM governance agent | app/agents/nodes.py:112-129, app/agents/nodes.py:34-39 |
| Opportunity review workflow | contains | DealFlow review application | app/api/routes/agent.py:47-69 |
| Opportunity review workflow | contains | Executive synthesis agent | app/agents/nodes.py:185-202, app/agents/nodes.py:100-110 |
| Patch HubSpot deal | acts on | Sales opportunity | app/integrations/crm\_adapter.py:260-263 |
| Patch HubSpot deal | integrates with | HubSpot CRM API | app/integrations/crm\_adapter.py:260-272 |
| Patch HubSpot deal | produces | CRM writeback record | app/integrations/crm\_adapter.py:260-272, app/agents/nodes.py:162-177 |
| Pending decision precondition | constrains | Approve pending review | app/services/approval\_service.py:21-30 |
| Pending decision precondition | constrains | Reject pending review | app/services/approval\_service.py:38-48 |
| Reject pending review | acts on | Review task | app/services/approval\_service.py:37-62 |
| Reject pending review | produces | Review audit entry | app/services/approval\_service.py:52-61 |
| Reject pending review | transitions to | Rejected | app/services/approval\_service.py:49-62 |
| Retrieve opportunity context | acts on | Customer account | app/services/crm\_service.py:47-52 |
| Retrieve opportunity context | acts on | Customer contact | app/services/crm\_service.py:47-53 |
| Retrieve opportunity context | acts on | Sales opportunity | app/services/crm\_service.py:42-50 |
| Retrieve opportunity context | acts on | Support ticket | app/services/crm\_service.py:33-61 |
| Retrieve opportunity context | integrates with | HubSpot CRM API | app/integrations/crm\_adapter.py:201-236, app/agents/roles.py:35-36, app/tools/crm\_tools.py:16-18 |
| Retrieve task trace | acts on | Review audit entry | app/api/routes/agent.py:87-106 |
| Review audit entry | part of | Review task | app/db/models.py:212-227 |
| Review report synthesis | contains | Recommend sales next steps | app/agents/roles.py:104-122 |
| Review report synthesis | contains | Synthesize review report | app/agents/nodes.py:185-209 |
| Review traceability | contains | Retrieve task trace | app/api/routes/agent.py:80-116 |
| Route approval | acts on | CRM update draft | app/agents/nodes.py:125-135 |
| Route approval | transitions to | Approved | app/agents/nodes.py:154-160 |
| Route approval | transitions to | Pending approval | app/agents/nodes.py:141-153 |
| Sales operations | contains | Sales opportunity review | README.md:10-18 |
| Sales opportunity review | contains | Approval and resume workflow | app/services/approval\_service.py:17-62 |
| Sales opportunity review | contains | Opportunity review workflow | app/agents/graph.py:33-68 |
| Search customer documents | acts on | Searchable customer document | app/services/vector\_search\_service.py:74-99 |
| Search customer documents | integrates with | OpenAI API | app/services/vector\_search\_service.py:45-48, app/services/embedding\_service.py:64-86, app/services/vector\_search\_service.py:63-72 |
| Simulate CRM update | acts on | CRM update draft | app/integrations/crm\_adapter.py:239-258, app/integrations/crm\_adapter.py:136-150, app/agents/nodes.py:162-165 |
| Simulate CRM update | produces | CRM writeback record | app/integrations/crm\_adapter.py:239-258, app/agents/nodes.py:162-177 |
| Structured CRM context retrieval | contains | Retrieve opportunity context | app/services/crm\_service.py:42-61 |
| Synthesize review report | integrates with | OpenAI API | app/services/llm\_service.py:71-89 |
| Synthesize review report | produces | Opportunity review report | app/agents/nodes.py:185-209 |
| Synthesize review report | transitions to | Review completed | app/agents/nodes.py:203-209 |
| Vector search request limit | constrains | Search customer documents | app/schemas/crm.py:9-13, app/api/routes/search.py:19-28 |
