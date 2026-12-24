# AI risk evidence — information request

**System:** executive-risk · **Run:** 20261224T133757Z-8e1e2fc57160 · **Assessment:** baseline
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

### 2. Confirm the approved business outcomes, authority boundaries, escalation rules and acceptable operating limits for the identified functions. Which obligations or material decisions depend on them, and what frequency, impact and recovery limits make a failure material?

- **Scope / priority:** Business mandate / high
- **Suggested respondent:** Business owner / accountable leader
- **Functions:** Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback
- **Why:** Code describes possible behavior, not the business mandate, accountability or tolerance for loss.
- **Candidate evidence:** Approved PRD or workflow mandate; Authority and escalation policy; Attributed owner review
- **State:** Open
- **Request ID:** ev-3fd38d2224ca92d7e041e5980243c641

### 3. Provide a representative recent change to a model, prompt, tool or control, with its review, test results and deployed revision. Identify the owner and cadence for ongoing evidence review.

- **Scope / priority:** Deployment / normal
- **Suggested respondent:** Release engineering / system owner
- **Functions:** Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback
- **Why:** Establish change provenance for later scans; a source snapshot cannot establish release approval or control drift.
- **Candidate evidence:** Redacted PR and review records; CI/CD run and release provenance; Change-control policy or monitoring cadence
- **State:** Open
- **Request ID:** ev-6a994e2682e28b363dfeaa07a6b899ca

### 4. Obtain insertion failure rates, event read-back and notification reconciliation procedures, and evidence of how failed or ambiguous invitations are recovered. Materiality: How often are invitations relied on without independent confirmation, and what are the consequences and recovery options for missed meetings?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Assist with meeting scheduling
- **Why:** An insertion exception caught by the helper can lead to a success message without a confirmed event or notification.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Guardrail configuration
- **State:** Open
- **Request ID:** ev-d9338a6ad6e459fd8ffd7dd70e2117a1
- **Related risks:** Calendar insertion can report success after failure
- **Relevant criterion IDs:** Q07.failures, Q07.outputs, Q06.action\_log, Q13.alerts

### 5. Review actual schedule and lookback settings, message ordering, error and run-creation logs, and backfill or reconciliation records. Materiality: Which messages must be processed within what time, how frequent are gaps, and how are missed messages detected and recovered?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Triage incoming email
- **Why:** A seen message can stop processing of later yielded items; a failure after the metadata update but before run creation can leave a message recorded without that run. Skipped or out-of-window messages have no demonstrated recovery in these excerpts.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Guardrail configuration
- **State:** Open
- **Request ID:** ev-3e16c84a582bb92a7df66efed0d2604f
- **Related risks:** Ingestion can leave messages unprocessed
- **Relevant criterion IDs:** Q07.failures, Q06.action\_log, Q13.alerts

### 6. Obtain data classifications, model-provider and store configurations, access boundaries, retention and deletion settings, and actual data-flow inventories. Materiality: What categories and volumes of information are processed, under which obligations, and what exposure would follow an unauthorized disclosure?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback
- **Why:** The example storage path writes the email object; the formatting limit applies when examples are presented, not to the stored object. Namespace names alone do not establish access isolation or retention.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Data-flow and tenant-isolation architecture
- **State:** Open
- **Request ID:** ev-05cdbfe7f4f317af4f28fc13f11824fe
- **Related risks:** Email and calendar data handling
- **Relevant criterion IDs:** Q01.systems\_data, Q12.personal\_data, Q12.tenant\_isolation, Q14.input\_rights, Q14.confidentiality\_ip, Q14.processing\_locations

### 7. Test local-day boundaries across configured time zones and daylight-saving changes, and obtain evidence of conflict checks and rescheduling procedures. Materiality: Which time zones and calendars are used, how often do conflicts occur, and what disruption or recovery cost would they cause?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Assist with meeting scheduling
- **Why:** For a non-UTC local day, UTC query boundaries need not cover the entire local day; the cited insertion node does not repeat the availability lookup.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-98f31adfb2cc97c0bb645bf4bd2bccc0
- **Related risks:** Availability may not reflect the requested local day
- **Relevant criterion IDs:** Q07.tool\_parameters, Q07.outputs, Q16.grounding

### 8. Obtain memory-enabled configuration, store access controls, feedback provenance, change history, validation and rollback procedures, and examples of actual updates. Materiality: How broadly are learned instructions reused, who may influence them, and how quickly can incorrect changes be detected and reversed?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Adapt assistant preferences from feedback, Prepare and send email replies
- **Why:** Category restrictions are instructions to models; the cited replacement path does not show an independent approval or version review. Example lookup uses the email ID, whereas storage uses a random key.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Recovery runbook
- **State:** Open
- **Request ID:** ev-df1eeb07be3b2d5ccfbaaf684b9af934
- **Related risks:** Feedback can alter later assistant behavior
- **Relevant criterion IDs:** Q07.inputs, Q11.model\_prompt, Q08.version\_restore, Q13.behavior\_change

### 9. Obtain recipient-authorization rules, representative approved message classes, review-screen details, factuality checks, and evidence of any disclosure or correction process. Materiality: What sensitive information and binding commitments may replies contain, and who is authorized to receive or approve them?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Prepare and send email replies
- **Why:** The source shows prompt guidance and an interrupt, but recipient construction is not an independent authorization check and rewrite factuality is not independently verified.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Guardrail configuration
- **State:** Open
- **Request ID:** ev-9bf458cc4d9ddff6fe145a4010f7fcaa
- **Related risks:** Reply content and recipient scope
- **Relevant criterion IDs:** Q07.tool\_parameters, Q16.grounding, Q03.external\_messages, Q14.confidentiality\_ip

### 10. Obtain approved triage criteria, classification and override measurements, mailbox monitoring practices, and evidence of recovery for incorrectly marked messages. Materiality: Which communications require review, how often are they misrouted, and does read status affect their discovery?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Triage incoming email, Prepare and send email replies
- **Why:** The uncertainty instruction is model guidance, while the no and Ignore routes do not require an interrupt before the read-status request.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Guardrail configuration
- **State:** Open
- **Request ID:** ev-2996ac23f75da89cbf5ef82c7832973b
- **Related risks:** Automatic read status after model routing
- **Relevant criterion IDs:** Q07.outputs, Q03.record\_changes, Q16.feedback\_intervention

### 11. Obtain resume authorization and audit design, actual reviewer practices, approval expiry rules, and evidence of pre-action mailbox and calendar rechecks. Materiality: What authority is delegated, how long can proposals remain pending, and what commitments or disclosures could result from an unintended action?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Prepare and send email replies, Assist with meeting scheduling
- **Why:** The graph has interrupt gates, but the excerpts do not establish who may resume them, whether review occurs, or whether the underlying mailbox or calendar remains current at execution.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Guardrail configuration
- **State:** Open
- **Request ID:** ev-667fea4e938c4bd0e58e16131c117662
- **Related risks:** Authority and freshness of resumed actions
- **Relevant criterion IDs:** Q15.user\_access, Q03.bypass, Q03.external\_messages, Q07.tool\_parameters

### 12. Test representative new-thread requests, inspect termination and fallback behavior, and determine whether operators have an alternative completion path. Materiality: How often is new-thread drafting required, and what are the consequences and recovery time if it is not completed?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Prepare and send email replies
- **Why:** The offered new-thread action is not handled as a dedicated action by the cited router.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Guardrail configuration
- **State:** Open
- **Request ID:** ev-2aa2fe655137cefe6e237e60a6194859
- **Related risks:** Offered new-email draft lacks an action route
- **Relevant criterion IDs:** Q01.purpose, Q07.failures

### 13. Obtain retry and checkpoint behavior, external identifiers, delivery and event reconciliation records, and procedures for duplicate or uncertain actions. Materiality: How frequently are outcomes ambiguous, and what are the business consequences of duplicate or missing communications?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Prepare and send email replies, Assist with meeting scheduling
- **Why:** Graph progress and external effects can be separate: a later graph failure or ambiguous API outcome does not itself establish whether an email or invitation occurred.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Redacted action/approval logs; logging architecture
- **State:** Open
- **Request ID:** ev-a41ab51cd6c9f3eb4b8b5f36854c8231
- **Related risks:** External action and graph recovery reconciliation
- **Relevant criterion IDs:** Q06.action\_log, Q05.retries, Q07.failures, Q08.action\_reversal


**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.

