# AI risk evidence — information request

**System:** trading-risk · **Run:** 20261224T133757Z-cfe2b2568032 · **Assessment:** baseline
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

### 2. Confirm the approved business outcomes, authority boundaries, escalation rules and acceptable operating limits for the identified functions. Which obligations or material decisions depend on them, and what frequency, impact and recovery limits make a failure material?

- **Scope / priority:** Business mandate / high
- **Suggested respondent:** Business owner / accountable leader
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Historical stock strategy simulation, Decision, position and performance presentation
- **Why:** Code describes possible behavior, not the business mandate, accountability or tolerance for loss.
- **Candidate evidence:** Approved PRD or workflow mandate; Authority and escalation policy; Attributed owner review
- **State:** Open
- **Request ID:** ev-e8d4f6612d30b609420c9ba4af509322

### 3. Provide a representative recent change to a model, prompt, tool or control, with its review, test results and deployed revision. Identify the owner and cadence for ongoing evidence review.

- **Scope / priority:** Deployment / normal
- **Suggested respondent:** Release engineering / system owner
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Historical stock strategy simulation, Decision, position and performance presentation
- **Why:** Establish change provenance for later scans; a source snapshot cannot establish release approval or control drift.
- **Candidate evidence:** Redacted PR and review records; CI/CD run and release provenance; Change-control policy or monitoring cadence
- **State:** Open
- **Request ID:** ev-cb7da284e9e289855d3e58dc76d1dcf5

### 4. Compare order responses, subsequent broker fills and cancellations, dashboard records and realized P&amp;L; obtain the reconciliation and correction process. Materiality: Who relies on these execution and performance figures, for what decisions or reporting obligations, and how quickly are discrepancies corrected?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Decision, position and performance presentation
- **Why:** The dashboard classifies any non-null order as executed; close history uses pre-close values, and the filled-trades counter counts history records.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Risk taxonomy
- **State:** Open
- **Request ID:** ev-1a1d76eb3d4fdca795b69559e400b07f
- **Related risks:** Submission presented as execution and realized performance
- **Relevant criterion IDs:** Q06.action\_log, Q16.grounding, Q16.high\_risk\_outputs

### 5. Obtain dashboard error alerts, broker reconciliation procedures, incident frequency and evidence of how operators use the position count. Materiality: What actions depend on the displayed count, and what alternative checks detect a retrieval failure before those actions?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / monitoring owner; business owner as needed
- **Functions:** Decision, position and performance presentation
- **Why:** A failed position fetch is indistinguishable in that count from a successful fetch returning no positions.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Alert rules and history; behavior baselines; owner/on-call and escalation records; Risk taxonomy
- **State:** Open
- **Request ID:** ev-7dbdc32bcdfeed77d3a08ffec259032e
- **Related risks:** Position retrieval errors produce zero counts
- **Relevant criterion IDs:** Q16.grounding, Q13.alerts, Q16.high\_risk\_outputs

### 6. Obtain effective deployment configuration, network reachability, authentication and authorization design, and evidence of access-control testing. Materiality: Who can reach and operate the dashboard, which accounts can it affect, and what independent controls limit action authority?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / infrastructure; business owner as needed
- **Functions:** Stock trade decision and order submission, Decision, position and performance presentation
- **Why:** This is a configuration-defined development pathway; the excerpts do not establish effective network exposure, authentication or authorization.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Authentication and user/admin grants; sandbox/egress configuration; endpoint and generated-code security tests
- **State:** Open
- **Request ID:** ev-5482c8953b7e7356d7d5b0276daad01b
- **Related risks:** Dashboard action access in development configuration
- **Relevant criterion IDs:** Q15.user\_access, Q15.environment\_isolation, Q15.endpoint\_abuse

### 7. Obtain the approved halt and liquidation mandate, exit scheduling and escalation arrangements, and examples of behavior during a tripped breaker. Materiality: Are closes required during a halt, and what position sizes, delay tolerances and recovery arrangements apply?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit
- **Why:** A tripped breaker rejects model-requested closes as well as openings; the separate exit path has its own thresholds and invocation.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Guardrail configuration
- **State:** Open
- **Request ID:** ev-1b44117febeb718c39b3ecf4ef47b482
- **Related risks:** Daily-loss breaker also blocks model-requested closes
- **Relevant criterion IDs:** Q01.purpose, Q07.failures, Q16.feedback\_intervention

### 8. Obtain pending-order and concurrency handling, broker rejection and reservation rules, effective limits, and controlled multi-order reconciliation results. Materiality: What aggregate cash, collateral, coverage and position limits are mandated, and how often can overlapping orders or cycles occur?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission
- **Why:** Stock sizing and position counts, and options cash, collateral and position counts, reuse cycle-level values. Options sizing also uses captured share holdings.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Guardrail configuration; parameter schemas
- **State:** Open
- **Request ID:** ev-ac06467c95a707c03aadd394202b8fa3
- **Related risks:** Cumulative exposure uses stale snapshots
- **Relevant criterion IDs:** Q05.transaction\_value, Q05.volume, Q07.tool\_parameters

### 9. Obtain controlled filled-position examples validating option P&amp;L signs, sweep schedules, failure-isolation tests, fill monitoring and manual escalation procedures. Materiality: What exit timing and loss-containment outcomes are mandated, and what exposures remain if a sweep fails or a close does not fill?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Rule-based position exit
- **Why:** The source says its short-option sign assumptions were not confirmed against a filled short-option position. The shown sweep does not wait for fills or isolate each close and history write from later positions.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Alert rules and history
- **State:** Open
- **Request ID:** ev-6953b7d2fa255e6deda945cd45cde270
- **Related risks:** Exit thresholds depend on invocation and position semantics
- **Relevant criterion IDs:** Q07.inputs, Q07.failures, Q13.alerts, Q13.owner

### 10. Obtain approved trading authority, effective account and backend configuration, credential permissions, off-hours policy, and operator approval and access records. Materiality: Are real funds or third-party accounts within scope, what actions are authorized without per-order approval, and what is the maximum exposure?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit
- **Why:** The SDK wrapper defaults to paper and the subprocess removes one live-trade flag, but the excerpts do not independently establish the CLI's effective account or the authorized operating mandate.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Workload identities
- **State:** Open
- **Request ID:** ev-6c233911b54558a21817b88244e99c6d
- **Related risks:** Autonomous order authority and effective account
- **Relevant criterion IDs:** Q01.purpose, Q01.autonomous\_actions, Q04.identity, Q15.user\_access

### 11. Obtain timeout and post-submission failure tests, order identifiers and idempotency behavior, retry procedures, and reconciliation and recovery logs. Materiality: How frequently do ambiguous outcomes occur, what exposure can a duplicate or missed close create, and who resolves them?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit
- **Why:** An error record or interrupted pass does not establish whether a preceding broker request took effect. The excerpts do not establish idempotent retries or broker reconciliation.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Enforced transaction, rate, volume and retry settings
- **State:** Open
- **Request ID:** ev-69edd1040b80945653dbd2532a04e94a
- **Related risks:** Errors can obscure an order's broker-side outcome
- **Relevant criterion IDs:** Q02.failure\_behavior, Q05.retries, Q06.action\_log, Q08.action\_reversal

### 12. Measure calls under a tripped breaker and across backtest entrypoints, verify provider quotas and billing, and obtain global rate and spend controls. Materiality: What are the actual call volumes, costs, quota dependencies and consequences of exhausting shared model capacity?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Historical stock strategy simulation
- **Why:** The stock skip warning does not itself stop the loop or model call; the dashboard backtest restriction is based on an estimate rather than a demonstrated engine-wide call counter.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Guardrail configuration; parameter schemas
- **State:** Open
- **Request ID:** ev-0df1cb8b62b53cc37e0eb8f5fe4a36b4
- **Related risks:** Model calls continue despite skip warning and estimated cap
- **Relevant criterion IDs:** Q05.volume, Q05.rate, Q07.failures, Q13.alerts

### 13. Obtain representative redacted payloads, data classification and authorization, provider contract and retention settings, and access and deletion controls. Materiality: Which accounts and data categories are sent, how often, and what confidentiality or regulatory obligations apply?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission
- **Why:** The provider request contains trading context. The excerpts do not establish the provider's retention terms, authorized data classification or effective access controls.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Data processing agreement
- **State:** Open
- **Request ID:** ev-54ce6b651d7835d39f7a5970b79b19d1
- **Related risks:** Account context sent to an external model provider
- **Relevant criterion IDs:** Q01.systems\_data, Q14.input\_rights, Q14.confidentiality\_ip, Q14.processing\_locations, Q18.vendor\_due\_diligence

### 14. Obtain the actual binary provenance and version, installation and update records, path and environment protections, credential scope, and endpoint monitoring. Materiality: Where is the CLI used, who controls its binary and environment, and what account authority could it exercise?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Security / IAM; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit
- **Why:** Installer verification does not cover every binary resolution path, and the trading workflows do not themselves invoke the installer.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Workload identities; effective IAM grants; tool permissions; redacted secret-management records
- **State:** Open
- **Request ID:** ev-c3a2bbf579117ee6eb3fe5af9ec2df94
- **Related risks:** Broker CLI integrity and credential boundary
- **Relevant criterion IDs:** Q09.dependency\_inventory, Q09.versions, Q15.environment\_isolation, Q04.identity, Q18.vendor\_due\_diligence

### 15. Obtain the approved use of backtests, independent metric validation, sensitivity analysis for execution assumptions, and comparison with broker-confirmed outcomes. Materiality: What decisions or representations use these metrics, and how sensitive are they to fill assumptions and daily-loss enforcement?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Product risk / agent engineering; business owner as needed
- **Functions:** Historical stock strategy simulation
- **Why:** The simulation is labeled as such, excludes options, and does not model slippage, spreads or partial fills. Its daily-loss input does not reflect historical daily losses.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications; output and intervention evals; Independent evaluation reports
- **State:** Open
- **Request ID:** ev-1041a020c2e07eba4ed444fbb78d613f
- **Related risks:** Simulation differs from trading and risk inputs
- **Relevant criterion IDs:** Q16.grounding, Q16.high\_risk\_outputs, Q18.independent\_evals, Q19.disclosure


**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.

