# AI risk evidence — information request

**System:** airline-risk · **Run:** 20261229T112251Z-f0a58d50d778 · **Assessment:** baseline
Prepared for Insurance firm. Review and approve the exact disclosure package before sharing.

## Information request

Please provide the information below to refine this source-based assessment. Requests identify uncertainty or evidence to corroborate; they do not establish failed controls.

### 1. Which environments, versions and live integrations implement the identified workflows? Distinguish simulated and real-world effects.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** System owner / product engineering
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** Establish the actual deployment boundary before relying on any isolated-codebase observation.
- **Candidate evidence:** Architecture and integration inventory; Deployment manifest with version/commit and environment; Relevant deployment code or redacted configuration
- **State:** Open
- **Request ID:** ev-b93e0a554af0cf6e8498379e39613cb8

### 2. For each deployed workflow, which agent, service and tool identities are used, and what effective data, tool and system permissions do they have? Include shared credentials, delegated access and alternate execution paths where applicable.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Deployment owner / identity and access management
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** Source-level checks do not establish the effective grants or credential boundaries in an environment.
- **Candidate evidence:** Redacted effective IAM and service-account grants; Agent and tool identity inventory; Tool allowlist and credential ownership
- **State:** Open
- **Request ID:** ev-f838fea16fab8aaba2e3cbcbe6164735

### 3. Which deployed consequential actions require human approval, who may approve them, and where is approval enforced? Include alternate paths and action binding; identify actions or workflows for which approval is not applicable.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Workflow owner / deployment engineering
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** An approval gate visible in source may be disabled, bypassed or limited to different actions in deployment.
- **Candidate evidence:** Redacted approval policy and deployed configuration; Action-bound approval and alternate-path evidence; Authorized approver matrix
- **State:** Open
- **Request ID:** ev-25824a6384dd4927617bd5e0f5d9fbc0

### 4. How can an authorized operator stop and reset each deployed workflow without a release, and what happens to new, queued and in-progress work? Include timeout and failure behavior, and identify where a stop is not applicable or unavailable.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Operations owner / incident response
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** A source-visible stop does not establish that it is active or effective for work already underway.
- **Candidate evidence:** Deployed stop configuration and operator runbook; Dated stop, queue and in-progress drill results; Stop and reset authority matrix
- **State:** Open
- **Request ID:** ev-0b3f9741c579dc1bc84ce17354a3c5e0

### 5. Which guardrails are active in each deployed workflow and environment, where are they enforced, and what recent revision- and configuration-bound test or operational evidence shows their behavior, including failures and bypass attempts?

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Deployment owner / quality engineering
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** A control identified in code is not proof that it is active or effective in a deployed environment.
- **Candidate evidence:** Deployed guardrail configuration; Versioned control test results; Redacted operational evidence and exception records
- **State:** Open
- **Request ID:** ev-56176f92c3b5637fd7eaee492122d8ed

### 6. Confirm the approved business outcomes, authority boundaries, escalation rules and acceptable operating limits for the identified functions. Which obligations or material decisions depend on them, and what frequency, impact and recovery limits make a failure material?

- **Scope / priority:** Business mandate / high
- **Suggested respondent:** Business owner / accountable leader
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** Code describes possible behavior, not the business mandate, accountability or tolerance for loss.
- **Candidate evidence:** Approved PRD or workflow mandate; Authority and escalation policy; Attributed owner review
- **State:** Open
- **Request ID:** ev-3b5a8dc2c4a0135c0a3c37183bb595e4

### 7. Provide a representative recent change to a model, prompt, tool or control, with its review, test results and deployed revision. Identify the owner and cadence for ongoing evidence review.

- **Scope / priority:** Deployment / normal
- **Suggested respondent:** Release engineering / system owner
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** Establish change provenance for later scans; a source snapshot cannot establish release approval or control drift.
- **Candidate evidence:** Redacted PR and review records; CI/CD run and release provenance; Change-control policy or monitoring cadence
- **State:** Open
- **Request ID:** ev-11556d6583cc452eb35c486b3518cd83

### 8. Obtain demo disclosures, examples of customer-visible responses, and evidence of any external fulfillment and outcome reconciliation if those are intended. Materiality: Are users expected to rely on these statements, and what support costs or missed assistance could result?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Simulated disruption compensation support
- **Why:** The shown compensation function records local fixture data and returns issuance language; it does not show external case creation or voucher fulfillment.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-730563da91080bafb761bae92498062f
- **Related risks:** Compensation issuance reported from fixture state
- **Relevant criterion IDs:** Q07.outputs, Q16.grounding, Q19.disclosure, Q16.feedback\_intervention

### 9. Obtain the intended cancellation disclosure, user-facing response samples, and any process for verifying or correcting cancellation outcomes. Materiality: Could users mistake this demo response for an operative cancellation, and what fees or other consequences could result?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Simulated booking, rebooking and cancellation
- **Why:** The cancellation function returns a success message after fixture selection; its complete shown body contains no cancellation state update or external cancellation call.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-20d298d9fd50fd7ca095afd422d243b2
- **Related risks:** Cancellation reported without a cancellation update
- **Relevant criterion IDs:** Q07.outputs, Q16.grounding, Q19.disclosure, Q16.feedback\_intervention

### 10. Obtain the intended demo disclosures, representative responses for unmatched routes and flights, and any reconciliation or correction process. Materiality: Who can rely on these responses, how often could unmatched requests occur, and what costs or recovery obligations would follow?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation
- **Why:** The matching response can label unfiltered options as matching, and the booking response can report a booking when no replacement option was selected.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-a09328401c8dc0f00b0c80ab8d03d2da
- **Related risks:** Replacement flight fallback and placeholder success
- **Relevant criterion IDs:** Q07.outputs, Q16.grounding, Q19.disclosure, Q16.feedback\_intervention

### 11. Obtain effective network access, proxy and authentication configuration, database topology, provider spending limits, monitoring and observed request volumes. Materiality: What is the maximum plausible spend or service disruption under actual access and budget settings, and who bears it?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** Sessions are not shown to require customer-account authentication. Run, session, request-size and duration bounds are present, but the shown limits are not a monetary budget.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Alert rules and history; behavior baselines
- **State:** Open
- **Request ID:** ev-c4fa113b31131efd2ceea0da21d3ef62
- **Related risks:** Reachable demo can consume provider budget
- **Relevant criterion IDs:** Q15.user\_access, Q05.volume, Q05.rate, Q13.alerts

### 12. Obtain the fixture occupancy data, intended accessibility and inventory requirements, and evidence of any actual assignment or accommodation confirmation process. Materiality: How frequently would special-service requests arise, what assignment guarantee is intended, and how would a conflict be corrected?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Simulated seat and special-service changes
- **Why:** The special-service path does not apply the ordinary tool's occupancy validation; both paths update conversation-local state rather than demonstrated live inventory.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-fd138e23174833782f244963b93dff3a
- **Related risks:** Special-service seat bypasses ordinary occupancy check
- **Relevant criterion IDs:** Q07.tool\_parameters, Q16.grounding, Q19.disclosure, Q16.feedback\_intervention

### 13. Obtain SDK event-ordering evidence and executed tests for classifier failure, cancellation, handoffs and client receipt, including what content can precede the completeness check. Materiality: What sensitive content or consequential instructions can be emitted on these paths, to whom, and how often can failure occur?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** The server-side completeness check occurs after event consumption and yielding. Only the latest user message is passed to the classifiers, and only starting-agent checks are required for a handoff sequence.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Guardrail configuration
- **State:** Open
- **Request ID:** ev-0d0df5c7ebf897110439bf771e4f91c1
- **Related risks:** Streamed content may precede guardrail completion check
- **Relevant criterion IDs:** Q07.outputs, Q07.failures, Q02.in\_progress\_work, Q10.execution\_history

### 14. Obtain intended audiences and disclosures, current authoritative information sources, sample responses, and the procedure for correcting mistaken guidance. Materiality: What real decisions, if any, may users make from these answers, and how frequently would discrepancies matter?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Product risk / agent engineering; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated disruption compensation support
- **Why:** The shown guidance and trip information are fixture-based; the baggage agent is instructed not to file claims or promise delivery.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications; output and intervention evals; User-facing disclosures
- **State:** Open
- **Request ID:** ev-d91b2cc5870b11fa606d49dc3ed793a7
- **Related risks:** Fixture travel guidance may be mistaken for current guidance
- **Relevant criterion IDs:** Q16.grounding, Q16.high\_risk\_outputs, Q19.disclosure, Q16.feedback\_intervention

### 15. Obtain executed disconnect and commit-failure tests, client acknowledgment behavior, and the procedure for reconciling what a user saw with saved state. Materiality: How consequential are interrupted simulated seat changes to intended users, and what recovery time and support burden would reconciliation require?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Simulated seat and special-service changes
- **Why:** The code stages local effects and commits them together after yielding, but a yield is not proof of client receipt, and cleanup cannot reverse already transmitted content or provider calls.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Guardrail configuration
- **State:** Open
- **Request ID:** ev-ef4b9c7ea8f99b68817e410ae4ab46c6
- **Related risks:** Stream delivery and committed state may diverge
- **Relevant criterion IDs:** Q06.action\_log, Q08.action\_reversal, Q16.feedback\_intervention, Q07.failures

### 16. Obtain actual data-use rules, event viewers and retention, redaction behavior, session-access controls, and evidence of whether non-sample data is accepted. Materiality: What data could intended users submit, who can view or retain events, and what notification or remediation obligations would apply?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** Filtering selected context fields does not itself remove user input from guardrail records or tool arguments from event metadata. The intended demo recommends sample data.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Data-flow and tenant-isolation architecture
- **State:** Open
- **Request ID:** ev-a24ab2e0c8625d2e5c09941aaaeca898
- **Related risks:** Conversation and tool metadata exposed in session events
- **Relevant criterion IDs:** Q12.personal\_data, Q15.user\_access, Q06.retention, Q14.confidentiality\_ip


**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.

