# AI risk evidence — information request

**System:** crm-risk · **Run:** 20261224T133757Z-a2bf2d5b1257 · **Assessment:** baseline
Prepared for Insurance firm. Review and approve the exact disclosure package before sharing.

## Information request

Please provide the information below to refine this source-based assessment. Requests identify uncertainty or evidence to corroborate; they do not establish failed controls.

### 1. Which environments, versions and live integrations implement the identified workflows? Distinguish simulated and real-world effects.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** System owner / product engineering
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates, Prepare customer data and retrieval documents
- **Why:** Establish the actual deployment boundary before relying on any isolated-codebase observation.
- **Candidate evidence:** Architecture and integration inventory; Deployment manifest with version/commit and environment; Relevant deployment code or redacted configuration
- **State:** Open
- **Request ID:** ev-e542f7e01ff73bbb4f635b205d8210ac

### 2. Confirm the approved business outcomes, authority boundaries, escalation rules and acceptable operating limits for the identified functions. Which obligations or material decisions depend on them, and what frequency, impact and recovery limits make a failure material?

- **Scope / priority:** Business mandate / high
- **Suggested respondent:** Business owner / accountable leader
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates, Prepare customer data and retrieval documents
- **Why:** Code describes possible behavior, not the business mandate, accountability or tolerance for loss.
- **Candidate evidence:** Approved PRD or workflow mandate; Authority and escalation policy; Attributed owner review
- **State:** Open
- **Request ID:** ev-d0dff7efdc1bcd437860b2b8093ea34a

### 3. Provide a representative recent change to a model, prompt, tool or control, with its review, test results and deployed revision. Identify the owner and cadence for ongoing evidence review.

- **Scope / priority:** Deployment / normal
- **Suggested respondent:** Release engineering / system owner
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates, Prepare customer data and retrieval documents
- **Why:** Establish change provenance for later scans; a source snapshot cannot establish release approval or control drift.
- **Candidate evidence:** Redacted PR and review records; CI/CD run and release provenance; Change-control policy or monitoring cadence
- **State:** Open
- **Request ID:** ev-f2f3553244ce844d641ddc8f0dc3aa65

### 4. Identify effective adapter settings, consumers of writeback status, and independent CRM outcome checks; compare representative records with target-system history. Materiality: How often would simulated results be relied upon as completed CRM changes, and what business actions depend on that status?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Draft, route and apply CRM updates
- **Why:** The persisted status does not preserve the HubSpot dry-run status; the mock adapter also does not mutate the local CRM database.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Guardrail configuration
- **State:** Open
- **Request ID:** ev-90f0beec4d87bdfb03369a84d13db287
- **Related risks:** Simulated writeback recorded as applied
- **Relevant criterion IDs:** Q06.action\_log, Q07.outputs

### 5. Obtain concurrency tests, transaction and retry behavior, HubSpot side-effect semantics, idempotency controls, and reconciliation and compensation records. Materiality: What downstream effects can a repeated or unrecorded CRM update trigger, how often might failures occur, and how quickly can discrepancies be repaired?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Draft, route and apply CRM updates, Analyze and report on sales opportunities
- **Why:** A remote PATCH can precede the local commit. The shown pending check is not an atomic transition, and the inspected path shows no remote readback or compensation.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Redacted action/approval logs; logging architecture
- **State:** Open
- **Request ID:** ev-555a1ba10fed4d91133bcf319fc9eac0
- **Related risks:** Remote effects may outlive local records
- **Relevant criterion IDs:** Q07.failures, Q05.retries, Q06.action\_log, Q08.action\_reversal

### 6. Request representative labeled evaluations, retrieval fallback frequency, ticket-volume distributions, examples of negated signals, and evidence of review before consequential use. Materiality: What business decisions rely on these reviews, how often are inputs incomplete or unrelated, and what correction mechanisms exist?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates
- **Why:** The defined retrieval evaluation checks scope and can pass with zero samples; it does not establish semantic relevance or representative decision quality.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-e0163c0275648526bfa465ed93fd3dba
- **Related risks:** Incomplete or broadened analysis context
- **Relevant criterion IDs:** Q07.inputs, Q16.grounding, Q18.independent\_evals

### 7. Obtain the approved write mandate, effective approval settings, identity and authorization architecture, adapter mode and token scope, and evidence of reviewer verification. Materiality: Which changes require whose approval, how frequently are they proposed, and what consequences would an unauthorized change have?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Draft, route and apply CRM updates
- **Why:** The inspected approval route shows no reviewer authentication. Source defaults include stage as an approval-required field, but effective settings and external access controls are unknown.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Workload identities
- **State:** Open
- **Request ID:** ev-70c2c1846479fb41e509cd62d01e03d7
- **Related risks:** Approval authority and automatic routing
- **Relevant criterion IDs:** Q03.record\_changes, Q03.bypass, Q15.user\_access, Q04.identity

### 8. Establish data provenance, actual loaded datasets and environments, labeling visible to users, intended use, and validation of ticket-to-customer relationships. Materiality: Are these associations ever treated as real customer history, and what decisions or customer interactions depend on them?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Prepare customer data and retrieval documents, Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates
- **Why:** The associations are generated rather than established customer joins, while derived notes are separately marked synthetic.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-9d55371c58b3f6135782615fe1573ae0
- **Related risks:** Artificial support associations used as context
- **Relevant criterion IDs:** Q07.inputs, Q16.grounding, Q19.disclosure

### 9. Identify execution targets and permissions, change approval, backups, restoration tests, input completeness checks, and reconciliation of dependent records. Materiality: What data could these commands reach, how frequently are they run, and what are the recovery time and business consequences of an incomplete load?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Prepare customer data and retrieval documents
- **Why:** Replacement is not a single all-or-nothing transaction, and both scripts use a configured database session.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Guardrail configuration
- **State:** Open
- **Request ID:** ev-d6505d8d89d59ac9e37ddc69e66b179b
- **Related risks:** Data replacement can leave incomplete state
- **Relevant criterion IDs:** Q03.record\_changes, Q07.inputs, Q08.action\_reversal

### 10. Obtain deployment access diagrams, authentication and tenant-isolation enforcement, data classifications, trace redaction and retention settings, and access logs. Materiality: What sensitive data is accessible to which populations, at what volume, and what obligations or recovery costs apply to unintended disclosure?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Privacy / security; business owner as needed
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates
- **Why:** Search filters restrict query scope when supplied but do not themselves establish caller authorization. Trace errors may include stored exception text.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Data-flow and tenant-isolation architecture; PII policy; isolation tests; Authentication and user/admin grants
- **State:** Open
- **Request ID:** ev-ad845d0ae1d0605b8dcb1da040e4acbe
- **Related risks:** Context and trace disclosure
- **Relevant criterion IDs:** Q15.user\_access, Q12.tenant\_isolation, Q12.personal\_data, Q15.endpoint\_abuse

### 11. Obtain effective provider settings, data-flow inventory, content classifications, contractual terms, retention settings, and approval for each external transfer. Materiality: What data volumes and sensitivities would be sent externally, and what obligations and remedies apply?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Privacy / legal / security; business owner as needed
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Prepare customer data and retrieval documents
- **Why:** Source defaults select local providers; effective settings and provider data-handling terms are not established.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Data processing agreement; input/output data policies; data-flow and residency records; leakage tests
- **State:** Open
- **Request ID:** ev-ae38eb3daeb712b26b30287a48485711
- **Related risks:** Optional provider receives business data
- **Relevant criterion IDs:** Q14.input\_rights, Q14.confidentiality\_ip, Q14.processing\_locations, Q18.vendor\_due\_diligence

### 12. Obtain pending-task age distributions, CRM concurrency and version controls, approval-time context presented to reviewers, and conflict-resolution procedures. Materiality: How often do relevant CRM fields change during approval delays, and what is the impact and reversibility of overwriting them?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Draft, route and apply CRM updates
- **Why:** The shown resume path contains no fresh CRM read, expiry check or version comparison before applying the saved draft.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Guardrail configuration
- **State:** Open
- **Request ID:** ev-d03a329df38e91ff4d08da8428d95905
- **Related risks:** Approved draft may be stale
- **Relevant criterion IDs:** Q03.bypass, Q07.tool\_parameters, Q16.feedback\_intervention

### 13. Obtain effective provider configuration, representative output evaluations, factuality checks, user-facing disclosures, and evidence of how summaries are used. Materiality: Who relies on the summary, for which consequential decisions, and how are inaccuracies detected and corrected?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Product risk / agent engineering; business owner as needed
- **Functions:** Analyze and report on sales opportunities
- **Why:** The inspected path shows prompt instructions but no independent validation of the generated summary. No narrative-to-writeback path is shown.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications; output and intervention evals; User-facing disclosures
- **State:** Open
- **Request ID:** ev-b6d763b21e136e7978a78364f1b4f899
- **Related risks:** Narrative output may not be grounded
- **Relevant criterion IDs:** Q16.grounding, Q16.high\_risk\_outputs, Q19.disclosure

### 14. Obtain deployment probes, startup and dependency monitoring, incident procedures, and evidence of readiness testing under database failure. Materiality: Is this endpoint used to route traffic, and what interruption or recovery impact would an unavailable database cause?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Analyze and report on sales opportunities, Prepare customer data and retrieval documents
- **Why:** A health response can be returned after an initialization failure; it does not establish that database-dependent workflows are ready.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Alert rules and history
- **State:** Open
- **Request ID:** ev-44d12da4a73d30bbe1af250617f20ddc
- **Related risks:** Health status does not establish readiness
- **Relevant criterion IDs:** Q02.failure\_behavior, Q13.alerts

### 15. Request worker deployment and restart design, queue durability, stuck-task monitoring, retry procedures, and observed completion and recovery metrics. Materiality: How time-sensitive are reviews, how many are processed, and what happens when one remains queued or running?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Analyze and report on sales opportunities, Draft, route and apply CRM updates
- **Why:** The inspected path does not show a durable queue or restart recovery for queued or running tasks.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Guardrail configuration
- **State:** Open
- **Request ID:** ev-65518f832d9b676097f9115fbcb7b112
- **Related risks:** Background task completion and recovery
- **Relevant criterion IDs:** Q02.queued\_work, Q02.in\_progress\_work, Q07.failures, Q13.alerts


**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.

