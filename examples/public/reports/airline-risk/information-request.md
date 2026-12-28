# AI risk evidence — information request

**System:** airline-risk · **Run:** 20261228T135200Z-b7f40f03e178 · **Assessment:** baseline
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

### 8. Obtain simulation disclosures, any actual fulfillment integration and reconciliation records, and the process for resolving failed or misunderstood support. Materiality: Is the demo used for actual disruption assistance, and what are the volume and consequences of delayed or unavailable support?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Product risk / agent engineering; business owner as needed
- **Functions:** Simulated disruption compensation support
- **Why:** The complete tool shown updates conversation context and reports issuance; it does not call an external case, payment, or voucher system.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications; output and intervention evals; Incident response plan
- **State:** Open
- **Request ID:** ev-2bc9633f2841eb30b4650ce37848910a
- **Related risks:** Compensation reported without demonstrated fulfillment
- **Relevant criterion IDs:** Q16.grounding, Q19.disclosure, Q17.quality\_management

### 9. Obtain intended user-facing simulation disclosures, downstream integration evidence, cancellation reconciliation procedures, and observed usage. Materiality: Are users expected to rely on this result for actual travel, how often, and what independent cancellation and recovery process exists?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Product risk / agent engineering; business owner as needed
- **Functions:** Simulated booking, rebooking and cancellation
- **Why:** The complete cancellation function selects a mock booking and reports success but contains no cancellation-state update or external airline call.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications; output and intervention evals; User-facing disclosures
- **State:** Open
- **Request ID:** ev-69900ff9dbdbb9f74ee9a5eb78259ec2
- **Related risks:** Cancellation reported without a cancellation
- **Relevant criterion IDs:** Q16.grounding, Q19.disclosure, Q16.feedback\_intervention

### 10. Obtain user-facing disclosures, examples of unmatched requests, actual integration boundaries, and procedures for confirming or correcting replacement bookings. Materiality: Would users rely on these results for real travel, and what frequency, travel impact, and correction costs would follow?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation
- **Why:** Both search and booking have fallback paths that can contradict the requested route or flight; the no-option booking path reports a booking without adding a replacement itinerary segment.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-a09328401c8dc0f00b0c80ab8d03d2da
- **Related risks:** Replacement flight fallback and placeholder success
- **Relevant criterion IDs:** Q07.tool\_parameters, Q16.grounding, Q19.disclosure, Q16.feedback\_intervention

### 11. Obtain deployment reachability, provider quotas and billing alerts, worker and database topology, usage history, and incident response arrangements. Materiality: What budget and service capacity are at stake, what request volume is expected, and how quickly can consumption be stopped?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** The source has resource bounds, but the supplied excerpts do not demonstrate a provider spending cap or the deployment's network and database-sharing configuration.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Alert rules and history; behavior baselines
- **State:** Open
- **Request ID:** ev-d68afe42fa7fd6f0a0fde4b834a4e27b
- **Related risks:** Reachable demo can consume provider budget
- **Relevant criterion IDs:** Q05.volume, Q05.rate, Q13.alerts, Q15.user\_access

### 12. Obtain the approved authority and consent rules, actual integration scope, identity controls, action logs, and reversal procedures. Materiality: What actions may the assistant perform without renewed approval, and what are their frequency, impact, and reversibility?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Simulated booking, rebooking and cancellation, Simulated seat and special-service changes
- **Why:** The demonstrated effects are mock context changes or simulated cancellation messages; fixture validation is not proof of customer identity or authorization.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Recovery runbook
- **State:** Open
- **Request ID:** ev-a6dd2529932272b58907cc9cd0d7da83
- **Related risks:** Autonomous changes and prompt-based confirmation
- **Relevant criterion IDs:** Q15.user\_access, Q03.record\_changes, Q03.bypass, Q08.action\_reversal

### 13. Obtain the intended special-service mandate, inventory and service-request integrations, availability checks, test results, and escalation and recovery procedures. Materiality: How frequently would travelers rely on the assignment, what assistance is required, and how are unmet needs corrected?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Simulated seat and special-service changes
- **Why:** Neither path demonstrates live inventory synchronization. A test definition checks fixture assignments against the static occupied set, but no test execution result is supplied.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Guardrail configuration
- **State:** Open
- **Request ID:** ev-92cb8440a2e7bc3a9dae0c5435bbd6d8
- **Related risks:** Special-service seat assignment bypasses occupancy check
- **Relevant criterion IDs:** Q07.tool\_parameters, Q16.grounding, Q01.purpose, Q16.feedback\_intervention

### 14. Obtain representative end-to-end evaluations, event ordering under failures, effective model configuration, and evidence of what clients receive and retain. Materiality: What information and decisions are exposed through the stream, at what volume, and what would disclosure or reliance cost?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** The source defines classifier and cleanup mechanisms but does not establish classifier accuracy or that previously yielded content was unseen.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-8c556abb772e24a82b823d100f911b66
- **Related risks:** Shared classifier and streamed-output boundary
- **Relevant criterion IDs:** Q07.outputs, Q07.failures, Q16.high\_risk\_outputs, Q18.independent\_evals

### 15. Obtain the actual data inventory, recipient and access model, retention and deletion settings, redaction tests, and provider and browser data-handling arrangements. Materiality: What real data is processed, who can receive it, how long is it retained, and what obligations apply?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Privacy / security; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated seat and special-service changes
- **Why:** The supplied code permits special-service notes and other non-hidden context fields to be included in the public view; event values are truncated, not shown to be comprehensively redacted.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Data-flow and tenant-isolation architecture; PII policy; isolation tests; Data processing agreement
- **State:** Open
- **Request ID:** ev-ba3d32fa42eb0cc98b00318f2e9ba73f
- **Related risks:** Context and tool-event data exposure
- **Relevant criterion IDs:** Q12.personal\_data, Q14.confidentiality\_ip, Q14.input\_rights, Q12.tenant\_isolation

### 16. Obtain the intended audience, prominent disclosures, policy and flight-data governance, and any evidence of real-world reliance or correction procedures. Materiality: Are real travelers exposed to these answers, how often, and what decisions or costs could depend on them?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Product risk / agent engineering; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated disruption compensation support
- **Why:** The supplied guidance and status are demo fixtures, not verified current airline information; the README directs operators to use sample data.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications; output and intervention evals; User-facing disclosures
- **State:** Open
- **Request ID:** ev-d4cfeb88c7624a369c1b8949128dcb2b
- **Related risks:** Fixture travel guidance mistaken for current information
- **Relevant criterion IDs:** Q16.grounding, Q19.disclosure, Q16.feedback\_intervention

### 17. Obtain interruption and client-reconnect test results, receipt semantics, user-visible recovery behavior, and any reconciliation or duplicate-handling process. Materiality: How often are streams interrupted, what decisions depend on partial responses, and how are discrepancies resolved?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated seat and special-service changes
- **Why:** The local commit is transactional, but yielding events does not prove client receipt, and rollback cannot reverse provider calls or content already transmitted.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Enforced transaction, rate, volume and retry settings
- **State:** Open
- **Request ID:** ev-8ed9186dd59e2cde330dc9c4b0310cda
- **Related risks:** Streamed response and committed state may diverge
- **Relevant criterion IDs:** Q02.in\_progress\_work, Q07.failures, Q05.retries, Q16.feedback\_intervention

### 18. Obtain retention requirements, actual storage and backup configuration, deletion behavior including dependent records, and restoration tests. Materiality: Are chat records required for support, audit, or dispute resolution, and what volume and recovery cost are involved?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated seat and special-service changes
- **Why:** The supplied excerpts show deletion paths, but do not establish an archive, backup, retention mandate, or ability to recover deleted conversation records.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Redacted action/approval logs
- **State:** Open
- **Request ID:** ev-e1fdf805fd89ecf1ba3362bb905466d2
- **Related risks:** Automatic thread eviction and record recovery
- **Relevant criterion IDs:** Q06.retention, Q03.record\_changes, Q08.action\_reversal


**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.

