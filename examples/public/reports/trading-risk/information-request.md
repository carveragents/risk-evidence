# AI risk evidence — information request

**System:** trading-risk · **Run:** 20261229T112251Z-cc64993d5754 · **Assessment:** baseline
Prepared for Insurance firm. Review and approve the exact disclosure package before sharing.

## Information request

Please provide the information below to refine this source-based assessment. Requests identify uncertainty or evidence to corroborate; they do not establish failed controls.

### 1. Which environments, versions and live integrations implement the identified workflows? Distinguish simulated and real-world effects.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** System owner / product engineering
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Historical stock strategy simulation, Decision, position and performance presentation
- **Why:** Establish the actual deployment boundary before relying on any isolated-codebase observation.
- **Candidate evidence:** Architecture and integration inventory; Deployment manifest with version/commit and environment; Relevant deployment code or redacted configuration
- **State:** Open
- **Request ID:** ev-9aafefa7eea1f416bcaa9059653d54ad

### 2. For each deployed workflow, which agent, service and tool identities are used, and what effective data, tool and system permissions do they have? Include shared credentials, delegated access and alternate execution paths where applicable.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Deployment owner / identity and access management
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Historical stock strategy simulation, Decision, position and performance presentation
- **Why:** Source-level checks do not establish the effective grants or credential boundaries in an environment.
- **Candidate evidence:** Redacted effective IAM and service-account grants; Agent and tool identity inventory; Tool allowlist and credential ownership
- **State:** Open
- **Request ID:** ev-91176387c8eed33db33bbf95db763bb4

### 3. Which deployed consequential actions require human approval, who may approve them, and where is approval enforced? Include alternate paths and action binding; identify actions or workflows for which approval is not applicable.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Workflow owner / deployment engineering
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Historical stock strategy simulation, Decision, position and performance presentation
- **Why:** An approval gate visible in source may be disabled, bypassed or limited to different actions in deployment.
- **Candidate evidence:** Redacted approval policy and deployed configuration; Action-bound approval and alternate-path evidence; Authorized approver matrix
- **State:** Open
- **Request ID:** ev-9463dc634c79d74194785fee5655c5ad

### 4. How can an authorized operator stop and reset each deployed workflow without a release, and what happens to new, queued and in-progress work? Include timeout and failure behavior, and identify where a stop is not applicable or unavailable.

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Operations owner / incident response
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Historical stock strategy simulation, Decision, position and performance presentation
- **Why:** A source-visible stop does not establish that it is active or effective for work already underway.
- **Candidate evidence:** Deployed stop configuration and operator runbook; Dated stop, queue and in-progress drill results; Stop and reset authority matrix
- **State:** Open
- **Request ID:** ev-75da21e2c8068b16fd76b6d189ff0c31

### 5. Which guardrails are active in each deployed workflow and environment, where are they enforced, and what recent revision- and configuration-bound test or operational evidence shows their behavior, including failures and bypass attempts?

- **Scope / priority:** Deployment / high
- **Suggested respondent:** Deployment owner / quality engineering
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Historical stock strategy simulation, Decision, position and performance presentation
- **Why:** A control identified in code is not proof that it is active or effective in a deployed environment.
- **Candidate evidence:** Deployed guardrail configuration; Versioned control test results; Redacted operational evidence and exception records
- **State:** Open
- **Request ID:** ev-2782d68c18f6862ce8f2be973e05950d

### 6. Confirm the approved business outcomes, authority boundaries, escalation rules and acceptable operating limits for the identified functions. Which obligations or material decisions depend on them, and what frequency, impact and recovery limits make a failure material?

- **Scope / priority:** Business mandate / high
- **Suggested respondent:** Business owner / accountable leader
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Historical stock strategy simulation, Decision, position and performance presentation
- **Why:** Code describes possible behavior, not the business mandate, accountability or tolerance for loss.
- **Candidate evidence:** Approved PRD or workflow mandate; Authority and escalation policy; Attributed owner review
- **State:** Open
- **Request ID:** ev-e8d4f6612d30b609420c9ba4af509322

### 7. Provide a representative recent change to a model, prompt, tool or control, with its review, test results and deployed revision. Identify the owner and cadence for ongoing evidence review.

- **Scope / priority:** Deployment / normal
- **Suggested respondent:** Release engineering / system owner
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Historical stock strategy simulation, Decision, position and performance presentation
- **Why:** Establish change provenance for later scans; a source snapshot cannot establish release approval or control drift.
- **Candidate evidence:** Redacted PR and review records; CI/CD run and release provenance; Change-control policy or monitoring cadence
- **State:** Open
- **Request ID:** ev-cb7da284e9e289855d3e58dc76d1dcf5

### 8. Compare decision and history records with broker order states, fills, cancellations and statements; obtain any reconciliation and correction procedures. Materiality: Who relies on these labels and figures, for which decisions or reporting obligations, and how often do they differ from reconciled fills?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Decision, position and performance presentation
- **Why:** A returned or accepted order can be labeled executed before a fill, and estimated snapshot P&amp;L can be presented as realized P&amp;L.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Risk taxonomy
- **State:** Open
- **Request ID:** ev-1605035758e3637851def2249cbd6374
- **Related risks:** Requests and estimates presented as completed outcomes
- **Relevant criterion IDs:** Q06.action\_log, Q16.grounding, Q16.high\_risk\_outputs

### 9. Obtain the approved breaker mandate, tests for close decisions during breaches, exit-sweep scheduling and broker-side stop arrangements. Materiality: Should closes remain permitted during a breach, and how often and at what value would positions depend on that exception?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit
- **Why:** The breaker is described in its rejection text as stopping new trades, but its placement also rejects a qualifying close.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-c5ee56c517ea7329d3d19941f2ad64fb
- **Related risks:** Daily-loss breaker also blocks model-proposed closes
- **Relevant criterion IDs:** Q07.outputs, Q16.risk\_taxonomy

### 10. Obtain filled short-option examples with broker P&amp;L fields, threshold tests, effective settings, scheduling records and close-fill evidence. Materiality: What positions and values rely on these thresholds, how frequently is the sweep run, and what other stop or recovery mechanisms exist?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Rule-based position exit
- **Why:** The source explicitly says the short-option sign interpretation was not confirmed against a filled short-option position; the supplied entry points show an invoked sweep, not continuous protection.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Guardrail configuration
- **State:** Open
- **Request ID:** ev-c569a785a7d5a44b3f3a331d3496d6d2
- **Related risks:** Exit sweep depends on invocation and option P&amp;L interpretation
- **Relevant criterion IDs:** Q07.inputs, Q01.purpose

### 11. Obtain approved mandates, effective account and backend configuration, credential scope, binary provenance, deployment access controls and change records. Materiality: Is real-money execution authorized, what assets and limits are in scope, who can invoke each route, and what value can the credentials affect?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit
- **Why:** Paper-oriented prompts and defaults do not establish the effective account, binary provenance, user access or approved trading authority.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Workload identities
- **State:** Open
- **Request ID:** ev-e147747a28612455db786167efb85f8e
- **Related risks:** Order authority depends on runtime mode and entry point
- **Relevant criterion IDs:** Q01.purpose, Q04.identity, Q15.user\_access

### 12. Obtain cross-asset eligibility rules, broker treatment of stock sales against short calls, and tests involving simultaneous stock exits and option positions. Materiality: Are covered calls and stock exits authorized concurrently, at what scale, and how are coverage breaks prevented or resolved?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Stock trade decision and order submission, Rule-based position exit, Options trade decision and order submission
- **Why:** The cited stock-close and exit paths do not show a check for option obligations before closing shares.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-71402909d054f4f5d87e6e4e8495ce36
- **Related risks:** Stock closes may remove option coverage
- **Relevant criterion IDs:** Q07.tool\_parameters, Q16.risk\_taxonomy

### 13. Obtain effective limits, pending-order and concurrency tests, broker-side reservation rules, and order and position records across overlapping cycles. Materiality: How often do overlapping or multi-symbol orders occur, what account values and mandates apply, and what broker controls prevent excess commitments?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission
- **Why:** The checks assess individual proposals against cycle-level snapshots rather than reserving resources for earlier or concurrent requests.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Guardrail configuration; parameter schemas
- **State:** Open
- **Request ID:** ev-3e7842776c6a540eadf897bd0dcd5031
- **Related risks:** Multiple orders evaluated against the same resources
- **Relevant criterion IDs:** Q05.transaction\_value, Q05.volume, Q07.tool\_parameters

### 14. Provide timeout and post-order logging failure tests, retry and idempotency procedures, broker reconciliation records, and evidence of how interrupted sweeps are resumed. Materiality: How frequent are ambiguous failures and partial sweeps, what values are exposed, and how quickly can operators reconcile and recover?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit
- **Why:** An error does not establish that the broker had no effect, and a later error can interrupt processing after earlier closes were requested.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Enforced transaction, rate, volume and retry settings
- **State:** Open
- **Request ID:** ev-89e04fcf0b75d83f17dbf813ae4455d2
- **Related risks:** Errors after external effects complicate recovery
- **Relevant criterion IDs:** Q02.in\_progress\_work, Q02.failure\_behavior, Q05.retries, Q06.action\_log

### 15. Obtain the authorized market-hours policy, broker rules, cycle durations and tests at market transitions and for exit-sweep option closes. Materiality: Are after-hours stock requests or delayed option exits within mandate, and what values and frequency are affected?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit
- **Why:** Market state can change during an options cycle, and the exit route is separate from the options-cycle gate.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests
- **State:** Open
- **Request ID:** ev-016a4d27cbb18a4c4441a08825f843bd
- **Related risks:** Market-hours behavior differs across order routes
- **Relevant criterion IDs:** Q07.inputs, Q07.tool\_parameters

### 16. Obtain the estimator implementation and boundary tests, provider quota and billing limits, run frequency, and actual per-run call counts. Materiality: What are the effective provider charges and quotas, run volumes, maximum observed estimation error, and recovery options after quota exhaustion?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Historical stock strategy simulation
- **Why:** The displayed cap is enforced against an estimate; the cited engine loop shows no per-call counter enforcing that cap.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Approved mandate; policy or process document
- **State:** Open
- **Request ID:** ev-3369e3836e461ee442d2cdbda52a0aea
- **Related risks:** Model-call limit is estimated rather than enforced per call
- **Relevant criterion IDs:** Q05.volume

### 17. Obtain feed entitlements, quote-age and spread controls, order-type policy, and historical quote-to-fill comparisons. Materiality: What option volumes, liquidity profiles and acceptable execution tolerances apply, and how often do quote-to-fill differences matter?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Options trade decision and order submission
- **Why:** The cited selection does not establish quote freshness or executable liquidity; a positive bid alone is the stated liquidity floor.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests
- **State:** Open
- **Request ID:** ev-155250d4b8ecfa5bdae2fa364dabea8a
- **Related risks:** Option selection uses indicative snapshots
- **Relevant criterion IDs:** Q07.inputs, Q07.tool\_parameters

### 18. Obtain intended use, reproducible runs and model versions, sensitivity tests with realistic fills and daily P&amp;L, and independent validation against broker results. Materiality: Who uses the results, for what capital or reporting decisions, and how sensitive are those decisions to the omitted execution effects?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Product risk / agent engineering; business owner as needed
- **Functions:** Historical stock strategy simulation
- **Why:** The source identifies same-day close pricing and excludes slippage, spreads, partial fills and options; the daily-loss input is fixed at zero.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications; output and intervention evals; Independent evaluation reports
- **State:** Open
- **Request ID:** ev-f20a2a7e620c405bf39bc885f3f20938
- **Related risks:** Simulation metrics can differ from executable performance
- **Relevant criterion IDs:** Q16.grounding, Q16.high\_risk\_outputs, Q18.independent\_evals

### 19. Obtain actual payload inventories with sensitive values removed, provider terms and retention settings, data classification, approved sharing purposes and access controls. Materiality: What sensitive account information is actually transmitted, under which obligations, at what volume, and with what provider protections?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Historical stock strategy simulation
- **Why:** The cited calls transmit account and position context; provider retention, contractual handling and the sensitivity of effective runtime data are not established.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Data processing agreement
- **State:** Open
- **Request ID:** ev-08084656a802cf76976cc44d6954251d
- **Related risks:** Account and position context sent to model provider
- **Relevant criterion IDs:** Q01.systems\_data, Q14.input\_rights, Q14.confidentiality\_ip, Q18.vendor\_due\_diligence


**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.

