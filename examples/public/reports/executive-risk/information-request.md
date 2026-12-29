# AI risk evidence — information request

**System:** executive-risk · **Run:** 20261229T112251Z-85725069743e · **Assessment:** baseline
Prepared for Insurance firm. Review and approve the exact disclosure package before sharing.

## Information request

Please provide the information below to refine this source-based assessment. Requests identify uncertainty or evidence to corroborate; they do not establish failed controls.

### 1. Which environments, versions and live integrations implement the identified workflows? Distinguish simulated and real-world effects.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** System owner / product engineering
- **Functions:** Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback
- **Why:** Establish the actual deployment boundary before relying on any isolated-codebase observation.
- **Candidate evidence:** Architecture and integration inventory; Deployment manifest with version/commit and environment; Relevant deployment code or redacted configuration
- **State:** Open
- **Request ID:** ev-1d034216bb130fd4ac29c7ce0e1e32a5

### 2. For each deployed workflow, which agent, service and tool identities are used, and what effective data, tool and system permissions do they have? Include shared credentials, delegated access and alternate execution paths where applicable.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Deployment owner / identity and access management
- **Functions:** Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback
- **Why:** Source-level checks do not establish the effective grants or credential boundaries in an environment.
- **Candidate evidence:** Redacted effective IAM and service-account grants; Agent and tool identity inventory; Tool allowlist and credential ownership
- **State:** Open
- **Request ID:** ev-999737320f8cb6c57dcfbb82d4a5affa

### 3. Which deployed consequential actions require human approval, who may approve them, and where is approval enforced? Include alternate paths and action binding; identify actions or workflows for which approval is not applicable.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Workflow owner / deployment engineering
- **Functions:** Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback
- **Why:** An approval gate visible in source may be disabled, bypassed or limited to different actions in deployment.
- **Candidate evidence:** Redacted approval policy and deployed configuration; Action-bound approval and alternate-path evidence; Authorized approver matrix
- **State:** Open
- **Request ID:** ev-a8a0041fece30d9d49ad4e4367779716

### 4. How can an authorized operator stop and reset each deployed workflow without a release, and what happens to new, queued and in-progress work? Include timeout and failure behavior, and identify where a stop is not applicable or unavailable.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Operations owner / incident response
- **Functions:** Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback
- **Why:** A source-visible stop does not establish that it is active or effective for work already underway.
- **Candidate evidence:** Deployed stop configuration and operator runbook; Dated stop, queue and in-progress drill results; Stop and reset authority matrix
- **State:** Open
- **Request ID:** ev-08b8db388385241c733e84148c30ba3a

### 5. Which guardrails are active in each deployed workflow and environment, where are they enforced, and what recent revision- and configuration-bound test or operational evidence shows their behavior, including failures and bypass attempts?

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Deployment owner / quality engineering
- **Functions:** Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback
- **Why:** A control identified in code is not proof that it is active or effective in a deployed environment.
- **Candidate evidence:** Deployed guardrail configuration; Versioned control test results; Redacted operational evidence and exception records
- **State:** Open
- **Request ID:** ev-c59c8f181925be6576d4e76ff17120da

### 6. Confirm the approved business outcomes, authority boundaries, escalation rules and acceptable operating limits for the identified functions. Which obligations or material decisions depend on them, and what frequency, impact and recovery limits make a failure material?

- **Scope / priority:** Business mandate / high
- **Suggested respondent:** Business owner / accountable leader
- **Functions:** Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback
- **Why:** Code describes possible behavior, not the business mandate, accountability or tolerance for loss.
- **Candidate evidence:** Approved PRD or workflow mandate; Authority and escalation policy; Attributed owner review
- **State:** Open
- **Request ID:** ev-3fd38d2224ca92d7e041e5980243c641

### 7. Provide a representative recent change to a model, prompt, tool or control, with its review, test results and deployed revision. Identify the owner and cadence for ongoing evidence review.

- **Scope / priority:** Deployment / normal
- **Suggested respondent:** Release engineering / system owner
- **Functions:** Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback
- **Why:** Establish change provenance for later scans; a source snapshot cannot establish release approval or control drift.
- **Candidate evidence:** Redacted PR and review records; CI/CD run and release provenance; Change-control policy or monitoring cadence
- **State:** Open
- **Request ID:** ev-6a994e2682e28b363dfeaa07a6b899ca

### 8. Test failed and ambiguous run submissions, inspect metadata persistence and retry behavior, and obtain reconciliation and manual rerun records. Materiality: What correspondence requires reliable processing, how frequently do submissions fail, and how quickly are missed runs recovered?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Triage incoming email
- **Why:** Both inspected ingestion paths write the marker before run creation. The cron path breaks on a match; manual behavior depends on its flags.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Enforced transaction, rate, volume and retry settings
- **State:** Open
- **Request ID:** ev-9c2a59d63f486c852d10ebf02c4f5fcd
- **Related risks:** Failed run submission can leave a seen marker
- **Relevant criterion IDs:** Q02.failure\_behavior, Q05.retries, Q06.action\_log, Q13.alerts

### 9. Obtain insertion-failure tests, downstream message handling, event and notification reconciliation, and retry or duplicate-prevention procedures. Materiality: How often are invitations attempted, what obligations depend on them, and how are missing or duplicate events detected and corrected?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Assist with meeting scheduling
- **Why:** A caught insertion failure can be represented to the graph as a sent invitation. Exceptions outside the helper's insertion try-block follow the graph's error branch.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Enforced transaction, rate, volume and retry settings
- **State:** Open
- **Request ID:** ev-d9338a6ad6e459fd8ffd7dd70e2117a1
- **Related risks:** Calendar insertion failure reported as success
- **Relevant criterion IDs:** Q02.failure\_behavior, Q06.action\_log, Q05.retries

### 10. Obtain effective memory settings, feedback authorization, preference-store history, concurrent update behavior, review and rollback procedures, and evaluations of downstream drift. Materiality: What authority is delegated to preference learning, how broadly are learned instructions reused, and how rapidly can harmful changes be identified and reversed?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Adapt assistant preferences from feedback, Prepare and send email replies
- **Why:** Category restrictions are instructions to the model, and the shown update path writes replacement text when the model sets an update flag. A separate approval of that replacement is not shown.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Recovery runbook
- **State:** Open
- **Request ID:** ev-0ee0dfcac8ded80d769e8f5ec8b56165
- **Related risks:** Feedback can change future assistant instructions
- **Relevant criterion IDs:** Q15.user\_access, Q07.outputs, Q13.behavior\_change, Q08.version\_restore, Q16.feedback\_intervention

### 11. Inspect effective assistant IDs, store access controls, encryption and retention, provider data handling, deletion behavior and duplicate-record rates. Materiality: What sensitive correspondence is processed, are namespaces shared between principals, and what contractual retention and disclosure obligations apply?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Privacy / security; business owner as needed
- **Functions:** Adapt assistant preferences from feedback, Triage incoming email
- **Why:** Full email data is stored in the cited write; body truncation applies to formatted retrieved examples. A default assistant namespace is used when no assistant ID is provided.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Data-flow and tenant-isolation architecture; PII policy; isolation tests; Data processing agreement
- **State:** Open
- **Request ID:** ev-0623c53716a7f7b1e61863004f353163
- **Related risks:** Stored email examples and namespace isolation
- **Relevant criterion IDs:** Q12.tenant\_isolation, Q12.personal\_data, Q14.input\_rights, Q15.environment\_isolation, Q18.vendor\_due\_diligence

### 12. Run timezone, daylight-saving, all-day-event and pagination tests; inspect approval freshness and any external conflict detection. Materiality: How consequential are scheduling errors, how often are invitations created, and what notice and correction processes exist?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Assist with meeting scheduling
- **Why:** The lookup can inform proposals but is not guaranteed on every invitation route. The event-list excerpt does not show pagination.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Guardrail configuration
- **State:** Open
- **Request ID:** ev-98f31adfb2cc97c0bb645bf4bd2bccc0
- **Related risks:** Calendar availability and timezone uncertainty
- **Relevant criterion IDs:** Q16.grounding, Q07.tool\_parameters, Q03.bypass

### 13. Obtain resume authentication and authorization design, edit and approval audit records, recipient display and validation behavior, and tests for stale approvals and inaccurate content. Materiality: Who may approve which communications and invitations, what sensitive information or commitments are involved, and what correction options exist after transmission?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Prepare and send email replies, Assist with meeting scheduling
- **Why:** The excerpts show a pause and editable arguments, but do not establish responder identity, authority or review. Recipient and factuality restrictions are model guidance; reply recipient construction does not independently authorize each recipient.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Redacted action/approval logs
- **State:** Open
- **Request ID:** ev-a797bc2f84caae2fcb4f7d7f08614939
- **Related risks:** External actions depend on resume authority and proposal quality
- **Relevant criterion IDs:** Q03.external\_messages, Q03.bypass, Q15.user\_access, Q07.tool\_parameters, Q16.grounding, Q06.action\_log

### 14. Obtain actual scheduling and lookback settings, Gmail ordering evidence, failure logs, backlog reconciliation and outage-recovery tests. Materiality: Which message classes and response deadlines are in scope, and what are the volume, outage tolerance and recovery arrangements?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Triage incoming email
- **Why:** Completeness depends on message ordering, lookback coverage, successful per-message processing and whether skipped items are revisited.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Redacted action/approval logs
- **State:** Open
- **Request ID:** ev-3c4130d095266c4cc1e6db7f4600f92d
- **Related risks:** Mailbox ingestion completeness
- **Relevant criterion IDs:** Q02.queued\_work, Q02.failure\_behavior, Q13.alerts, Q06.action\_log

### 15. Obtain the authorized triage mandate, classification evaluations by message category, mailbox monitoring practices and a process for finding wrongly marked messages. Materiality: Do users rely on unread status for time-sensitive obligations, and how often are consequential messages incorrectly routed?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Triage incoming email, Prepare and send email replies
- **Why:** Uncertainty-to-notify is prompt guidance, not an independently measured confidence gate; the two cited automatic routes do not pass through an interrupt.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Guardrail configuration
- **State:** Open
- **Request ID:** ev-19441e149872555ee9f161325cc20fa6
- **Related risks:** Automatic read status after model routing
- **Relevant criterion IDs:** Q01.autonomous\_actions, Q07.outputs, Q16.feedback\_intervention, Q13.behavior\_change

### 16. Test malformed calls and new-email requests end to end; obtain graph recursion limits, alerting, run failure rates and manual recovery procedures. Materiality: How often are unsupported or malformed requests encountered, and what delays or costs matter for the intended service?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Prepare and send email replies, Assist with meeting scheduling
- **Why:** The offered new-email draft tool has no dedicated branch in the shown router. The corrective route returns to drafting.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Redacted action/approval logs
- **State:** Open
- **Request ID:** ev-9e1dc99a4368138d63498202395afd03
- **Related risks:** Draft tool selection can stall processing
- **Relevant criterion IDs:** Q02.failure\_behavior, Q13.alerts, Q10.tool\_misuse, Q06.action\_log

### 17. Test successful sends followed by mark-read failures and ambiguous send responses; obtain retry, idempotency and mailbox reconciliation evidence. Materiality: How are failed runs retried, and what would duplicate or untracked replies cost for the correspondence handled?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Prepare and send email replies
- **Why:** Sending and marking read are distinct external operations. The cited graph path shows no compensating action if the later modification fails.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Enforced transaction, rate, volume and retry settings
- **State:** Open
- **Request ID:** ev-fc2afdcec9f3a00a9d05920e68706d67
- **Related risks:** Reply send and read-state reconciliation
- **Relevant criterion IDs:** Q02.failure\_behavior, Q05.retries, Q06.action\_log, Q13.alerts


**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.

