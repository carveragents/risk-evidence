# AI risk evidence — information request

**System:** crm-risk · **Run:** 20261228T142741Z-2ae75448f4cb · **Assessment:** baseline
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

### 8. Determine effective adapter settings, how writeback rows are consumed, and whether target-state readback distinguishes simulations from actual changes. Materiality: What decisions depend on applied status, how often are simulated adapters used for those decisions, and how quickly are discrepancies corrected?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Draft, route and apply CRM updates
- **Why:** An applied writeback row can represent a dry-run or mock operation rather than a CRM mutation.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Guardrail configuration
- **State:** Open
- **Request ID:** ev-3f5404e0e8f94c7dba4971f89c1b5a32
- **Related risks:** Simulated writeback recorded as applied
- **Relevant criterion IDs:** Q06.action\_log, Q07.outputs

### 9. Identify databases reachable by loader credentials, execution and approval history, backup isolation, restoration tests, and recovery time objectives. Materiality: Does this command have access to business-critical data, how often is it run, and what would restoration and interruption cost?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Prepare customer data and retrieval documents
- **Why:** The replacement is not one atomic transaction: committed deletion precedes replacement and vector building.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Workload identities
- **State:** Open
- **Request ID:** ev-b1728cdb3e8efb59a825d5fd41040455
- **Related risks:** Data replacement can stop after deletion
- **Relevant criterion IDs:** Q03.record\_changes, Q08.action\_reversal, Q04.read\_write

### 10. Obtain effective live-write configuration, retry behavior, remote audit and readback procedures, and evidence of recovery after failures between PATCH and commit. Materiality: How many live updates occur, what downstream effects can an unreconciled change cause, and what is the recovery time and cost?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Draft, route and apply CRM updates
- **Why:** A remote effect can occur before final local persistence; the cited path does not show post-write readback or compensation.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Redacted action/approval logs; logging architecture
- **State:** Open
- **Request ID:** ev-9da7a33c8b51b39bfaed69552fd0f690
- **Related risks:** Remote write and local outcome can diverge
- **Relevant criterion IDs:** Q06.action\_log, Q05.retries, Q08.action\_reversal

### 11. Review representative retrieval relevance, accountless and fallback frequency, ticket completeness, provenance shown to reviewers, and decision-quality testing against the intended mandate. Materiality: What decisions rely on these outputs, how frequently do fallback and truncated ticket histories occur, and what review and correction mechanisms exist?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Product risk / agent engineering; business owner as needed
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates
- **Why:** Fallback can broaden the source scope, ticket totals can be incomplete, and keyword matching does not assess context or negation.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications; output and intervention evals; Approved mandate
- **State:** Open
- **Request ID:** ev-35614b2f77b208c2bd6e398d2ea63864
- **Related risks:** Broadened or incomplete context influences analysis
- **Relevant criterion IDs:** Q16.grounding, Q16.high\_risk\_outputs

### 12. Obtain effective provider settings, data-flow inventory, contractual and retention terms, permitted data classes, and evidence of any filtering before transmission. Materiality: What sensitive content and volume are sent externally, under which agreements, and what remedies apply to an improper transfer?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Platform engineering / procurement; business owner as needed
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Prepare customer data and retrieval documents
- **Why:** Source defaults are local, but optional external requests transmit runtime inputs. Effective configuration and provider handling are unknown.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; SBOM and lockfiles; resolved model/tool inventory; provider configuration and change records; Data processing agreement
- **State:** Open
- **Request ID:** ev-ae38eb3daeb712b26b30287a48485711
- **Related risks:** Configured providers receive runtime content
- **Relevant criterion IDs:** Q14.input\_rights, Q14.confidentiality\_ip, Q14.processing\_locations, Q09.dependency\_inventory

### 13. Obtain the approved authority matrix, effective field and threshold settings, deployment authentication and authorization controls, adapter configuration, and evidence of actual decision identities. Materiality: Which changes require independent approval, how frequently are they proposed, and what financial or operational effects can an unauthorized change have?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Draft, route and apply CRM updates
- **Why:** The inspected route and service do not authenticate the supplied approver. Current drafting changes stage, which is approval-required in source defaults; effective settings and external access controls are unknown.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Redacted action/approval logs
- **State:** Open
- **Request ID:** ev-70c2c1846479fb41e509cd62d01e03d7
- **Related risks:** Approval identity and automatic routing
- **Relevant criterion IDs:** Q03.record\_changes, Q03.bypass, Q15.user\_access, Q06.action\_log

### 14. Establish intended dataset use, execution and data lineage, separation from real customer records, consumer labeling, and validation of associations. Materiality: Are illustrative records ever used for actual customer decisions, and what decisions, volume, correction effort, or customer effects would follow?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Product risk / agent engineering; business owner as needed
- **Functions:** Prepare customer data and retrieval documents, Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates
- **Why:** The artificial relationship is not separately identified by the ticket's non-synthetic flag. Derived notes are marked synthetic.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications; output and intervention evals; Approved mandate
- **State:** Open
- **Request ID:** ev-9d55371c58b3f6135782615fe1573ae0
- **Related risks:** Artificial associations used as customer context
- **Relevant criterion IDs:** Q16.grounding, Q16.high\_risk\_outputs

### 15. Inspect effective identity, authorization, tenant isolation, network access, logging and retention controls; inventory actual data classes and authorized users. Materiality: What data and users are in scope, what disclosure obligations apply, and how many records could be affected by a control failure?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Privacy / security; business owner as needed
- **Functions:** Retrieve customer and opportunity context, Analyze and report on sales opportunities, Draft, route and apply CRM updates
- **Why:** Identifier filtering is present but does not itself establish caller authorization; deployment-level controls are not shown.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Data-flow and tenant-isolation architecture; PII policy; isolation tests; Authentication and user/admin grants
- **State:** Open
- **Request ID:** ev-ad845d0ae1d0605b8dcb1da040e4acbe
- **Related risks:** Customer context and traces may be exposed
- **Relevant criterion IDs:** Q15.user\_access, Q12.tenant\_isolation, Q12.personal\_data

### 16. Test concurrent approve/reject requests and intervening CRM changes using representative transaction isolation; inspect any additional locking, expiry, versioning, and reconciliation controls. Materiality: How long do approvals remain pending, how often do multiple reviewers act, and what is the impact of an outdated or repeated update?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Draft, route and apply CRM updates
- **Why:** The shown decision and resume path contains no visible atomic pending transition, expiry, draft version check, or fresh CRM-state check.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Enforced transaction, rate, volume and retry settings
- **State:** Open
- **Request ID:** ev-523aaa0509898dfe1c0bb7126e3f39b6
- **Related risks:** Saved approvals may be stale or concurrent
- **Relevant criterion IDs:** Q03.bypass, Q07.tool\_parameters, Q05.retries

### 17. Inspect actual liveness and readiness probes, dependency monitoring, alerting, startup logs, and failover behavior. Materiality: Is this endpoint used to admit traffic, and what interruption duration and workload would a dependency failure affect?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Platform engineering / procurement; business owner as needed
- **Functions:** Analyze and report on sales opportunities, Prepare customer data and retrieval documents
- **Why:** An OK health response can be returned even after an initialization failure; it does not establish readiness.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; SBOM and lockfiles; resolved model/tool inventory; provider configuration and change records; Alert rules and history
- **State:** Open
- **Request ID:** ev-f15c85440c3a7efd9a85177403039c6c
- **Related risks:** Health response does not verify dependencies
- **Relevant criterion IDs:** Q13.alerts, Q09.provider\_failure

### 18. Inspect deployment process lifecycle, queue and restart mechanisms, monitoring of aged tasks, retry policy, and reconciliation with any external writes. Materiality: What review turnaround is required, how many tasks are processed, and what operational impact follows a stalled or ambiguous task?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Analyze and report on sales opportunities, Draft, route and apply CRM updates
- **Why:** The cited path does not establish durable queueing, restart recovery, or independently committed audit records.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Redacted action/approval logs; logging architecture
- **State:** Open
- **Request ID:** ev-65518f832d9b676097f9115fbcb7b112
- **Related risks:** Queued reviews may lack interruption recovery
- **Relevant criterion IDs:** Q13.alerts, Q05.retries, Q06.action\_log

### 19. Measure dataset sizes, backend selection, request and input limits, concurrency, rate limits, embedding batch limits, cost controls, and load-test results. Materiality: What are the peak document and request volumes, service commitments, marginal provider costs, and recovery options under overload?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Retrieve customer and opportunity context, Prepare customer data and retrieval documents
- **Why:** Result limits do not bound the Python path's scan of matching documents, and the shown loader constructs a batch from all collected documents.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Guardrail configuration; parameter schemas
- **State:** Open
- **Request ID:** ev-3a7a65549ef4b0a89678323b5bda6dd2
- **Related risks:** Search and embedding resource demand
- **Relevant criterion IDs:** Q05.volume, Q05.rate, Q07.inputs


**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.

