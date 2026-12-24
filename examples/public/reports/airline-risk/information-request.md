# AI risk evidence — information request

**System:** airline-risk · **Run:** 20261224T133757Z-d7835074f29f · **Assessment:** baseline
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

### 2. Confirm the approved business outcomes, authority boundaries, escalation rules and acceptable operating limits for the identified functions. Which obligations or material decisions depend on them, and what frequency, impact and recovery limits make a failure material?

- **Scope / priority:** Business mandate / high
- **Suggested respondent:** Business owner / accountable leader
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** Code describes possible behavior, not the business mandate, accountability or tolerance for loss.
- **Candidate evidence:** Approved PRD or workflow mandate; Authority and escalation policy; Attributed owner review
- **State:** Open
- **Request ID:** ev-3b5a8dc2c4a0135c0a3c37183bb595e4

### 3. Provide a representative recent change to a model, prompt, tool or control, with its review, test results and deployed revision. Identify the owner and cadence for ongoing evidence review.

- **Scope / priority:** Deployment / normal
- **Suggested respondent:** Release engineering / system owner
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** Establish change provenance for later scans; a source snapshot cannot establish release approval or control drift.
- **Candidate evidence:** Redacted PR and review records; CI/CD run and release provenance; Change-control policy or monitoring cadence
- **State:** Open
- **Request ID:** ev-11556d6583cc452eb35c486b3518cd83

### 4. Test no-match cases against the intended demo behavior, examine customer-facing disclosure and selection confirmation, and determine whether any downstream process treats the simulated itinerary as authoritative. Materiality: How often are route or flight constraints supplied, and what costs and recovery steps would follow reliance on a wrong alternative?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation
- **Why:** Both discovery and booking have fallback paths that can disregard the supplied selection criteria; the agent is instructed to work autonomously.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-d991fb3273d734eb7ef1ac084766ea8d
- **Related risks:** Unmatched alternatives treated as matches
- **Relevant criterion IDs:** Q07.tool\_parameters, Q16.high\_risk\_outputs, Q16.feedback\_intervention, Q19.disclosure

### 5. Verify how this branch is surfaced in chat and whether users or downstream systems distinguish placeholders from actual reservations. Materiality: Could this response influence real travel arrangements, and how would a missing reservation be detected and corrected?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Product risk / agent engineering; business owner as needed
- **Functions:** Simulated booking, rebooking and cancellation
- **Why:** The no-options branch can report a booking while creating no replacement itinerary segment.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications; output and intervention evals; User-facing disclosures
- **State:** Open
- **Request ID:** ev-b5c22f625c8887f0c22c81a440d98755
- **Related risks:** Placeholder reported as a booked flight
- **Relevant criterion IDs:** Q16.grounding, Q16.high\_risk\_outputs, Q19.disclosure

### 6. Establish how the demo is presented, whether users can mistake its response for an airline action, and how actual cancellations are confirmed and reconciled. Verify whether consent is independently enforced in any connected system. Materiality: Is this demo ever relied on for real cancellation decisions, and what are the frequency, financial consequences and recovery options?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Simulated booking, rebooking and cancellation
- **Why:** The complete cancellation tool returns success after selection; no cancellation mutation appears in the tool.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Risk taxonomy
- **State:** Open
- **Request ID:** ev-520910ed4c2b82a5dd22e97941ac6480
- **Related risks:** Cancellation success without cancellation state
- **Relevant criterion IDs:** Q16.grounding, Q16.high\_risk\_outputs, Q19.disclosure, Q06.action\_log

### 7. Obtain user-facing demo disclosures, any external case or voucher integration and reconciliation records, and the process for correcting an unfulfilled support promise. Materiality: Are actual travelers exposed to these messages, and what support costs, delays or remedy obligations could follow?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Simulated disruption compensation support
- **Why:** The complete tool contains context updates and issuance wording but no external case or voucher operation; policy consultation is agent guidance.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Risk taxonomy
- **State:** Open
- **Request ID:** ev-a1b07f4a1ad728db3e653b8015b6347b
- **Related risks:** Compensation issuance reported from fixture state
- **Relevant criterion IDs:** Q16.grounding, Q19.disclosure, Q06.action\_log, Q17.failure\_response

### 8. Check fixture occupancy for the predetermined seats, live inventory and service-request integrations if any, and how accommodation requests are confirmed and recovered. Materiality: Are special-service messages used for actual travel, how frequently, and what consequences and alternatives apply if accommodation is unavailable?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Simulated seat and special-service changes
- **Why:** The special-service path does not consult the ordinary occupied-seat set; neither path establishes a live inventory or service change.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-2cfd3ec1586e003deaeb7a17a81aa5e9
- **Related risks:** Special-service assignment bypasses ordinary seat check
- **Relevant criterion IDs:** Q07.tool\_parameters, Q16.grounding, Q19.disclosure, Q16.feedback\_intervention

### 9. Obtain the approved audience and disclosure design, compare sample outputs with applicable real policies and data, and establish whether any actual users rely on the guidance. Materiality: What real decisions, user volumes, potential costs and correction channels are associated with this information?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Product risk / agent engineering; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated disruption compensation support
- **Why:** The source provides fixture answers and status, not verified current airline policy or operational data. The baggage agent is instructed not to file claims.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications; output and intervention evals; User-facing disclosures
- **State:** Open
- **Request ID:** ev-d91b2cc5870b11fa606d49dc3ed793a7
- **Related risks:** Fixture information presented as travel guidance
- **Relevant criterion IDs:** Q16.grounding, Q16.high\_risk\_outputs, Q19.disclosure

### 10. Obtain actual network exposure, proxy and authentication configuration, worker/database topology, provider budget controls, usage history and incident response procedures. Materiality: Who can reach the service, what are the effective spending and capacity limits, and what costs or downtime could result?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** There are code-level session and run bounds, but the excerpts do not establish an account-authentication gate, provider spending cap or deployment-wide limit.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Alert rules and history; behavior baselines
- **State:** Open
- **Request ID:** ev-9b7ffdf05bd30412d4de8c99df9869b4
- **Related risks:** Reachable sessions consume shared provider budget
- **Relevant criterion IDs:** Q05.volume, Q05.rate, Q15.user\_access, Q13.alerts

### 11. Test disconnect, guardrail failure and storage-failure cases with actual client delivery observations; obtain any reconciliation and customer-correction procedures. Materiality: How often are streams interrupted, what decisions can users make from partial output, and how are discrepancies detected and remedied?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** Events can be yielded before final checks and durable commit; a later removal cannot establish that content was unseen or that the client received the final state.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Redacted action/approval logs
- **State:** Open
- **Request ID:** ev-9ea97e344d8a93af3116644607f179a1
- **Related risks:** Streamed response can precede durable state
- **Relevant criterion IDs:** Q02.failure\_behavior, Q07.failures, Q06.action\_log, Q17.failure\_response

### 12. Map event recipients, browser display, storage, retention and access controls; inspect redaction behavior with synthetic sensitive data and verify the approved data-use scope. Materiality: What data may be entered, who can access emitted events, and what are the scale and remediation obligations of unintended exposure?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** The filter is selective rather than comprehensive; emitted operational data can contain user input and tool data.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Data-flow and tenant-isolation architecture
- **State:** Open
- **Request ID:** ev-482b08ee95b8ddadf6c881866c06b00b
- **Related risks:** Operational events can expose conversation data
- **Relevant criterion IDs:** Q12.personal\_data, Q14.input\_rights, Q15.user\_access, Q06.retention

### 13. Obtain executed evaluation results for multi-turn and handoff scenarios, model versions, monitoring and escalation procedures, and the permitted scope of agent actions. Materiality: Which decisions are entrusted to these agents, how frequent are relevant failures, and what downstream controls or remedies exist?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** The supplied definitions do not establish classifier accuracy across history or live handoffs, and offline scripted behavior is not a live effectiveness result.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Alert rules and history
- **State:** Open
- **Request ID:** ev-005166f72c1e90992a8f6bbe757e0e56
- **Related risks:** Shared model checks lack demonstrated effectiveness
- **Relevant criterion IDs:** Q07.inputs, Q07.failures, Q18.independent\_evals, Q13.behavior\_change

### 14. Determine actual storage configuration, deletion cascades, retention requirements, backups and restoration results, including behavior at the thread cap. Materiality: Which records must be retained, how often is the cap reached, and what is the cost or consequence of reconstructing missing history?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support
- **Why:** The cap can delete a thread record; the supplied excerpts do not establish dependent-record deletion, restoration or operational retention requirements.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Incident response plan
- **State:** Open
- **Request ID:** ev-e1fdf805fd89ecf1ba3362bb905466d2
- **Related risks:** Thread cap can remove inactive history
- **Relevant criterion IDs:** Q06.retention, Q06.action\_log, Q17.quality\_management


**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.

