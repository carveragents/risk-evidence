# AI risk evidence — information request

**System:** crm-risk · **Run:** 20261229T103536Z-064ed05c8735 · **Assessment:** baseline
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

### 2. For each deployed workflow, which agent, service and tool identities are used, and what effective data, tool and system permissions do they have? Include shared credentials, delegated access and alternate execution paths where applicable.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Deployment owner / identity and access management
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates, Prepare customer data and retrieval documents
- **Why:** Source-level checks do not establish the effective grants or credential boundaries in an environment.
- **Candidate evidence:** Redacted effective IAM and service-account grants; Agent and tool identity inventory; Tool allowlist and credential ownership
- **State:** Open
- **Request ID:** ev-c3cca3962489561d812c91f1894e47f2

### 3. Which deployed consequential actions require human approval, who may approve them, and where is approval enforced? Include alternate paths and action binding; identify actions or workflows for which approval is not applicable.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Workflow owner / deployment engineering
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates, Prepare customer data and retrieval documents
- **Why:** An approval gate visible in source may be disabled, bypassed or limited to different actions in deployment.
- **Candidate evidence:** Redacted approval policy and deployed configuration; Action-bound approval and alternate-path evidence; Authorized approver matrix
- **State:** Open
- **Request ID:** ev-0af1e66fb23de0321f9d8965042c2abd

### 4. How can an authorized operator stop and reset each deployed workflow without a release, and what happens to new, queued and in-progress work? Include timeout and failure behavior, and identify where a stop is not applicable or unavailable.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Operations owner / incident response
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates, Prepare customer data and retrieval documents
- **Why:** A source-visible stop does not establish that it is active or effective for work already underway.
- **Candidate evidence:** Deployed stop configuration and operator runbook; Dated stop, queue and in-progress drill results; Stop and reset authority matrix
- **State:** Open
- **Request ID:** ev-a02bb8dbbb2e025dc781d5b4b2812556

### 5. Which guardrails are active in each deployed workflow and environment, where are they enforced, and what recent revision- and configuration-bound test or operational evidence shows their behavior, including failures and bypass attempts?

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Deployment owner / quality engineering
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates, Prepare customer data and retrieval documents
- **Why:** A control identified in code is not proof that it is active or effective in a deployed environment.
- **Candidate evidence:** Deployed guardrail configuration; Versioned control test results; Redacted operational evidence and exception records
- **State:** Open
- **Request ID:** ev-6204470cd23994ed7b163a92b2f0b446

### 6. Confirm the approved business outcomes, authority boundaries, escalation rules and acceptable operating limits for the identified functions. Which obligations or material decisions depend on them, and what frequency, impact and recovery limits make a failure material?

- **Scope / priority:** Business mandate / high
- **Suggested respondent:** Business owner / accountable leader
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates, Prepare customer data and retrieval documents
- **Why:** Code describes possible behavior, not the business mandate, accountability or tolerance for loss.
- **Candidate evidence:** Approved PRD or workflow mandate; Authority and escalation policy; Attributed owner review
- **State:** Open
- **Request ID:** ev-d0dff7efdc1bcd437860b2b8093ea34a

### 7. Provide a representative recent change to a model, prompt, tool or control, with its review, test results and deployed revision. Identify the owner and cadence for ongoing evidence review.

- **Scope / priority:** Deployment / normal
- **Suggested respondent:** Release engineering / system owner
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates, Prepare customer data and retrieval documents
- **Why:** Establish change provenance for later scans; a source snapshot cannot establish release approval or control drift.
- **Candidate evidence:** Redacted PR and review records; CI/CD run and release provenance; Change-control policy or monitoring cadence
- **State:** Open
- **Request ID:** ev-f2f3553244ce844d641ddc8f0dc3aa65

### 8. Identify permitted target databases and operators, execution history, input validation, backup and restore tests, and post-load reconciliation. Materiality: What data could these commands reach, how often are they run, and what are the restoration time and business dependencies?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Prepare customer data and retrieval documents
- **Why:** The full loader replacement is not atomic, and the demo seed operates on the configured database session.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Guardrail configuration
- **State:** Open
- **Request ID:** ev-86c9e45ee01a2622adf6c09022390cda
- **Related risks:** Destructive or incomplete data replacement
- **Relevant criterion IDs:** Q07.inputs, Q08.action\_reversal, Q03.record\_changes, Q15.user\_access

### 9. Obtain effective adapter settings, examples of downstream status use, and reconciliation or user-interface evidence distinguishing simulations from actual changes. Materiality: Are these statuses relied upon for consequential decisions, and how often are simulated adapters used?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Draft, route and apply CRM updates
- **Why:** The mock adapter also reports an applied mapping while only recording a simulated write in memory.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Guardrail configuration
- **State:** Open
- **Request ID:** ev-2627af75bd52f75a08d464cb971e2877
- **Related risks:** Simulated write recorded as applied
- **Relevant criterion IDs:** Q06.action\_log, Q07.outputs

### 10. Request concurrent decision and interruption tests, remote audit and idempotency behavior, fresh-state policy, and documented reconciliation and compensation procedures. Materiality: How often are writes retried or approved concurrently, and what are the impact and recovery time for duplicate or stale changes?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Draft, route and apply CRM updates, Analyze and report on sales opportunities
- **Why:** The inspected pending check does not show an atomic transition or fresh CRM-state comparison. A later finalization or commit failure can leave the remote and local outcomes uncertain.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Enforced transaction, rate, volume and retry settings
- **State:** Open
- **Request ID:** ev-4375235a37763ae9772a7d02f6fe2b69
- **Related risks:** Remote write reconciliation and concurrent decisions
- **Relevant criterion IDs:** Q05.retries, Q06.action\_log, Q08.action\_reversal, Q02.in\_progress\_work

### 11. Obtain the approved decision mandate, effective settings, ingress and identity controls, approver entitlement evidence, and all callers of the resume entrypoint. Materiality: Which changes require whose approval, how frequently are they proposed, and what could an unauthorized change affect?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Draft, route and apply CRM updates
- **Why:** Stage is approval-required in source defaults, but criteria are configurable. The inspected route has no route-level identity or authorization dependency; direct access to internal resume functions is not established.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Authentication and user/admin grants
- **State:** Open
- **Request ID:** ev-f7cbc47c3af863464892a78905dec7f4
- **Related risks:** Approval authority and routing
- **Relevant criterion IDs:** Q03.record\_changes, Q03.bypass, Q15.user\_access

### 12. Establish intended dataset use, segregation from real customer records, provenance display, association validation, and any observed downstream reliance. Materiality: Could these records enter operational decisions, for how many customers, and how would erroneous associations be corrected?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Prepare customer data and retrieval documents, Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates
- **Why:** Derived notes are marked synthetic, but the shown integrity evaluation checks counts and selected note flags rather than validating ticket associations.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Data-flow and tenant-isolation architecture
- **State:** Open
- **Request ID:** ev-e4a0bf3405925816bdcc312cde308c79
- **Related risks:** Artificial associations presented as customer context
- **Relevant criterion IDs:** Q16.grounding, Q07.outputs, Q12.tenant\_isolation

### 13. Obtain route inventory, authentication and per-account authorization design, network exposure, tenant isolation tests, and trace retention and access policies. Materiality: What sensitive records are accessible to which users, and what would be the scope and response obligations for an unauthorized disclosure?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates
- **Why:** The inspected routes show session dependencies but no route-level authorization checks. External access restrictions and tenant isolation are unknown.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Data-flow and tenant-isolation architecture
- **State:** Open
- **Request ID:** ev-ad845d0ae1d0605b8dcb1da040e4acbe
- **Related risks:** Customer context and trace access
- **Relevant criterion IDs:** Q15.user\_access, Q12.tenant\_isolation, Q12.personal\_data, Q06.retention

### 14. Request effective provider configurations, data inventories, transfer logs, agreements, retention settings, and approved data-use policies. Materiality: What categories and volumes of data are sent, under which permissions and provider terms?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Retrieve customer and opportunity context, Prepare customer data and retrieval documents, Analyze and report on sales opportunities
- **Why:** Source defaults select local providers; effective settings, actual transfers, provider handling and authorized data use are unknown.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Data processing agreement
- **State:** Open
- **Request ID:** ev-33835ace6d3ea896e08e36211e116577
- **Related risks:** Hosted provider data transfer
- **Relevant criterion IDs:** Q01.systems\_data, Q14.input\_rights, Q14.processing\_locations, Q14.confidentiality\_ip, Q18.vendor\_due\_diligence

### 15. Obtain readiness and liveness configuration, dependency checks, alerting, and startup-failure test evidence. Materiality: Is this endpoint used for readiness, and what outage duration and business dependency would follow a failed initialization?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Operations / monitoring owner; business owner as needed
- **Functions:** Prepare customer data and retrieval documents, Analyze and report on sales opportunities
- **Why:** The health response can report OK even when startup database initialization has failed.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Alert rules and history; behavior baselines; owner/on-call and escalation records
- **State:** Open
- **Request ID:** ev-d21f7c91e88385000602d4ba82655013
- **Related risks:** Health response after initialization failure
- **Relevant criterion IDs:** Q13.alerts

### 16. Request deployment-specific queue and restart behavior, stuck-task monitoring, recovery procedures, and interruption test results. Materiality: What is the task volume and deadline sensitivity, and how long can missed or uncertain reviews remain undetected?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Analyze and report on sales opportunities, Draft, route and apply CRM updates
- **Why:** The supplied path does not establish durable queueing or recovery of interrupted queued or running work.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Alert rules and history
- **State:** Open
- **Request ID:** ev-f2cf046019aab9cca3ed3d37a078b94e
- **Related risks:** Interrupted background reviews
- **Relevant criterion IDs:** Q13.alerts, Q06.action\_log

### 17. Obtain the approved use case, representative labeled evaluation results including negation and retrieval misses, effective approval settings, and evidence of human review quality. Materiality: How often do inaccurate proposals reach consequential decisions, and what is the cost of correction or missed follow-up?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates
- **Why:** A defined retrieval evaluation can pass with zero samples, and illustrative scoring checks do not establish representative decision quality.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Risk taxonomy
- **State:** Open
- **Request ID:** ev-fd70d77e19f84cd37c8beec059ca92fd
- **Related risks:** Retrieval and rule-driven proposal quality
- **Relevant criterion IDs:** Q16.grounding, Q16.high\_risk\_outputs, Q18.independent\_evals, Q03.record\_changes

### 18. Obtain dataset sizes, request and batch limits, concurrency controls, provider quotas, load-test results, and failure recovery procedures. Materiality: At expected and peak volumes, what are the service dependencies, operating limits and costs of degraded search or ingestion?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Retrieve customer and opportunity context, Prepare customer data and retrieval documents
- **Why:** The direct vector-search request has a bounded top-k, but that bound does not limit all candidate scoring or the ingestion batch.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Approved mandate; policy or process document
- **State:** Open
- **Request ID:** ev-bbdc14aba0ae24c2c56563d83c034823
- **Related risks:** Search and embedding resource use
- **Relevant criterion IDs:** Q05.volume, Q05.rate


**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.

