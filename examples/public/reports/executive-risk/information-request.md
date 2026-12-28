# AI risk evidence — information request

**System:** executive-risk · **Run:** 20261228T140114Z-4c87a5524cd3 · **Assessment:** baseline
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

### 8. Verify provider ordering, run-creation failure handling, monitoring of marker-to-run consistency, and replay or reconciliation procedures with controlled tests. Materiality: What message volumes and response deadlines apply, and how frequently would an omitted run be detected and recovered before an adverse outcome?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Triage incoming email
- **Why:** A previously seen message ends the entire cron iteration rather than only skipping that message. A failure after the metadata update but before run creation can also leave a seen marker without the requested run.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Redacted action/approval logs
- **State:** Open
- **Request ID:** ev-83b06626c36f0195d3e8ab2ba6566353
- **Related risks:** Ingestion can stop before processing unseen messages
- **Relevant criterion IDs:** Q02.failure\_behavior, Q06.action\_log, Q13.alerts

### 9. Inspect controlled insertion-failure tests, graph traces, event read-back and notification reconciliation, including handling of uncertain provider outcomes. Materiality: How often are invitations relied upon without independent confirmation, and what are the consequences and recovery options for a missed meeting?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Assist with meeting scheduling
- **Why:** An insertion exception caught by the helper can produce a success message even though the helper returned false. The graph then routes back to drafting.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Redacted action/approval logs
- **State:** Open
- **Request ID:** ev-d9338a6ad6e459fd8ffd7dd70e2117a1
- **Related risks:** Calendar insertion can be reported as successful after failure
- **Relevant criterion IDs:** Q02.failure\_behavior, Q07.outputs, Q06.action\_log

### 10. Inspect resume expiry, authorization and freshness checks, retry policies, provider idempotency, sent-message and event reconciliation, and compensation procedures. Materiality: How long can proposals remain pending, how often are runs retried, and what would duplicate or outdated communications cost to correct?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Triage incoming email, Prepare and send email replies, Assist with meeting scheduling
- **Why:** The excerpts show no immediate mailbox or calendar freshness check before these actions and no reconciliation of a completed reply followed by mark-read failure. Requested rollback multitasking does not itself establish reversal of external effects.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Enforced transaction, rate, volume and retry settings
- **State:** Open
- **Request ID:** ev-9cf0751874d27fa6984f2bca1b9a3e4d
- **Related risks:** Pending actions and completed sends require reconciliation
- **Relevant criterion IDs:** Q02.in\_progress\_work, Q05.retries, Q08.action\_reversal, Q06.action\_log

### 11. Inspect assistant-ID assignment, store authorization and isolation, retention and deletion policies, provider data terms, example deduplication and cross-namespace tests. Materiality: What sensitive information and user populations are in scope, how much data is retained or transmitted, and what contractual or regulatory obligations govern it?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Privacy / security; business owner as needed
- **Functions:** Adapt assistant preferences from feedback, Triage incoming email, Prepare and send email replies
- **Why:** The example lookup uses the email ID while the write uses a random key. Retrieval is limited, but the shown write does not establish storage retention or tenant isolation; provider handling is also unverified.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Data-flow and tenant-isolation architecture; PII policy; isolation tests; Data processing agreement
- **State:** Open
- **Request ID:** ev-9266ab2475b537d2eb471737ce46ce78
- **Related risks:** Stored examples and model prompts may carry mailbox information
- **Relevant criterion IDs:** Q12.tenant\_isolation, Q12.personal\_data, Q14.input\_rights, Q14.confidentiality\_ip

### 12. Test local-day boundaries, daylight-saving transitions, all-day events and the effective timezone configuration; inspect conflict checks and event read-back. Materiality: Which timezones and meeting types are in scope, how often are time-sensitive events scheduled, and how are conflicts detected and corrected?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Assist with meeting scheduling
- **Why:** The query boundaries and formatting default are not derived from the configured timezone in the shown tool. No independent conflict check immediately before insertion is shown.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-2b4d2b196a54727632e6a49e0ebc943a
- **Related risks:** Calendar availability can depend on mismatched time boundaries
- **Relevant criterion IDs:** Q07.tool\_parameters, Q07.outputs, Q16.grounding

### 13. Inspect interrupt authentication and authorization, actual review procedures, recipient previews, address-parsing tests, prompt-injection evaluations and sent-message audit records. Materiality: What authority may replies exercise, what sensitive information can they contain, and what are the frequency and consequences of incorrect recipients or commitments?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Prepare and send email replies
- **Why:** Edited arguments are substituted directly, and recipient construction uses headers and substring filtering. The excerpts do not establish the identity or authority of an interrupt resumer or independent content and recipient validation.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Guardrail configuration
- **State:** Open
- **Request ID:** ev-1fdf4b20c2bd87a9a6280ac77d78d497
- **Related risks:** Reply content and recipients depend on a software interrupt
- **Relevant criterion IDs:** Q03.external\_messages, Q03.bypass, Q15.user\_access, Q07.tool\_parameters, Q10.indirect\_injection

### 14. Review feedback authorization, category validation, instruction-change audit logs, versioning, rollback, monitoring and controlled tests of misleading feedback. Materiality: How many subsequent communications can depend on one stored instruction, what authority do they carry, and how quickly can an incorrect preference be detected and reversed?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Adapt assistant preferences from feedback, Prepare and send email replies
- **Why:** Category restrictions are included as model instructions; the shown replacement write has no separate approval or content validation. Successful updates and rollback are not established.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Recovery runbook
- **State:** Open
- **Request ID:** ev-68fa47ec675a3a5d5442c287c0025c64
- **Related risks:** Feedback can change instructions used in later actions
- **Relevant criterion IDs:** Q07.inputs, Q11.model\_prompt, Q08.version\_restore, Q13.behavior\_change, Q15.user\_access

### 15. Obtain effective schedules and lookbacks, error and backlog alerts, outage history, replay procedures and evidence of independent mailbox reconciliation. Materiality: Which messages require complete or timely processing, what is their volume, and what loss or remediation could follow an unrecovered omission?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Triage incoming email
- **Why:** The supplied excerpts do not show reconciliation for skipped messages or messages outside the lookback; the schedule request alone does not establish an active schedule.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; SBOM and lockfiles
- **State:** Open
- **Request ID:** ev-ccb52115384aa73d53f780e916ba84cb
- **Related risks:** Lookback and per-message errors may leave mail unprocessed
- **Relevant criterion IDs:** Q09.provider\_failure, Q13.alerts, Q06.action\_log

### 16. Obtain the approved triage mandate, classification evaluations by message type, mailbox monitoring practices and a recovery method for incorrectly marked messages. Materiality: Which obligations depend on unread status, how often do relevant messages arrive, and what independent review or deadline tracking exists?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Triage incoming email, Prepare and send email replies
- **Why:** The instruction to notify when uncertain is prompt guidance; the shown routes do not independently validate whether a message needs attention before requesting the label change.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Approval policy
- **State:** Open
- **Request ID:** ev-aa1e41457187ea7fa72bc0987db7422e
- **Related risks:** Model routing can remove the unread signal
- **Relevant criterion IDs:** Q01.purpose, Q03.record\_changes, Q07.outputs, Q16.feedback\_intervention

### 17. Obtain actual OAuth grants, user-to-credential mappings, provider configuration, access reviews, revocation procedures and audit coverage without sharing credentials. Materiality: Which accounts and data are actually accessible, what actions are authorized, and what would be the cost and recovery time for an unauthorized operation?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Security / IAM; business owner as needed
- **Functions:** Triage incoming email, Prepare and send email replies, Assist with meeting scheduling
- **Why:** The code requests broad scopes, but the supplied excerpts do not establish actual grants, provider creation, authorized users or effective deployment access controls.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Workload identities; effective IAM grants; tool permissions; redacted secret-management records
- **State:** Open
- **Request ID:** ev-c8981f58c05eb81199e22dea62d59a34
- **Related risks:** Shared credentials and external providers define a broad boundary
- **Relevant criterion IDs:** Q04.identity, Q04.read\_write, Q04.shared\_credentials, Q15.user\_access, Q18.vendor\_due\_diligence

### 18. Run controlled tests for new-thread requests, invalid model outputs and repeated corrective routing; inspect graph timeouts, alerts and user-visible failure handling. Materiality: Are new-thread drafting and timely completion mandated, how often are these paths used, and what manual fallback is available?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Prepare and send email replies, Assist with meeting scheduling
- **Why:** The corrective path can return to drafting, while the bounded retry does not ensure a valid final tool call.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Guardrail configuration; parameter schemas
- **State:** Open
- **Request ID:** ev-e31ad6b22d6b3507ff01b2ac4f36d5a5
- **Related risks:** Some draft selections may not reach an intended action
- **Relevant criterion IDs:** Q05.retries, Q07.failures, Q13.alerts


**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.

