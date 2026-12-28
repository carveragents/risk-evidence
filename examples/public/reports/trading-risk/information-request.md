# AI risk evidence — information request

**System:** trading-risk · **Run:** 20261228T141405Z-fa2d80013d43 · **Assessment:** baseline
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

### 8. Compare broker order and fill lifecycles with logs and displayed metrics, including partial fills, cancellations and rejected or delayed closes; identify reconciliation and correction procedures. Materiality: Who relies on these labels and performance figures, for what decisions or reporting, and how are discrepancies detected and corrected?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Security / operations; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Decision, position and performance presentation
- **Why:** Execution and closed labels are produced from submission responses, while realized-performance inputs are estimated from position snapshots.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture; retention and integrity configuration; Risk taxonomy
- **State:** Open
- **Request ID:** ev-ced3124f3aa320bea96860e20d8eaf3c
- **Related risks:** Submitted orders can appear executed or closed
- **Relevant criterion IDs:** Q06.action\_log, Q16.grounding, Q16.high\_risk\_outputs, Q16.feedback\_intervention

### 9. Check deployed error indicators, broker connectivity monitoring, operator procedures and historical fetch-failure frequency. Materiality: Are position views used to make time-sensitive trading or oversight decisions, and what independent source is available during failures?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Decision, position and performance presentation
- **Why:** A failed fetch is represented by the same empty list used for no positions in the shown path.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Alert rules and history
- **State:** Open
- **Request ID:** ev-7cc4593149c6420d0b24c2904fe472d7
- **Related risks:** Position retrieval failure can display zero positions
- **Relevant criterion IDs:** Q02.failure\_behavior, Q16.high\_risk\_outputs, Q13.alerts

### 10. Review failure-injection results, scheduling and alerting, broker reconciliation, restart behavior, and procedures for identifying unprocessed positions. Materiality: How time-sensitive are the affected exits and what is the maximum exposure before a failed cycle is detected and resumed?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit
- **Why:** The shown outer loops and exit sweep do not provide rollback or a completed-work reconciliation mechanism around those writes and requests.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Redacted action/approval logs
- **State:** Open
- **Request ID:** ev-0d278f4b60862dfbacdad8252e93d748
- **Related risks:** A failure can interrupt a partially completed cycle
- **Relevant criterion IDs:** Q02.failure\_behavior, Q02.in\_progress\_work, Q06.action\_log, Q13.alerts

### 11. Verify effective credentials and account selection for each backend, authorized invocation and approval procedures, broker handling of out-of-hours orders, and paper-versus-live segregation. Materiality: What trading authority and timing are approved, which accounts can actually be reached, and what values can be committed without per-order approval?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit
- **Why:** The source prompts describe paper trading, but the adapter does not independently establish the external CLI's effective account selection; stock orders can be requested while the captured market is closed.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Stop and queue-drain runbook
- **State:** Open
- **Request ID:** ev-e147747a28612455db786167efb85f8e
- **Related risks:** Order authority depends on invocation and broker configuration
- **Relevant criterion IDs:** Q01.autonomous\_actions, Q04.identity, Q03.bypass, Q02.queued\_work

### 12. Inspect order identifiers, timeout recovery, retry and idempotency procedures, and broker reconciliation for errors after submission. Materiality: How often do ambiguous errors occur, what amounts are affected, and who resolves them before another request?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / incident response; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit
- **Why:** A timeout or later local failure does not establish whether a broker request was accepted; the shown error records do not preserve a confirmed outcome.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration; drill results; Enforced transaction, rate, volume and retry settings
- **State:** Open
- **Request ID:** ev-04848ef3c41220a6ddfc6ec0a12bbed4
- **Related risks:** Errors can obscure requests already sent
- **Relevant criterion IDs:** Q02.failure\_behavior, Q05.retries, Q06.action\_log

### 13. Validate representative filled short-option positions and broker P&amp;L semantics against threshold decisions, including signs, assignment and partial fills. Materiality: Are option exits relied upon for loss containment, how frequently are they run, and what exposures remain if an exit is missed?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Agent engineering / security; business owner as needed
- **Functions:** Rule-based position exit
- **Why:** The source explicitly states that its short-option sign convention was not confirmed against a filled short-option position.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas; enforcement and error-path tests; Risk taxonomy
- **State:** Open
- **Request ID:** ev-8b9d210817d545c1b8304fdd855fe446
- **Related risks:** Short-option exit interpretation is unverified
- **Relevant criterion IDs:** Q07.inputs, Q07.tool\_parameters, Q16.grounding

### 14. Obtain effective limits, pending-order treatment, concurrency and duplicate-symbol behavior, broker enforcement, and reconciliation evidence for representative multi-order cycles. Materiality: What account values, order frequencies and aggregate coverage limits apply, and what happens when competing orders consume the same resources?

- **Scope / priority:** Deployment &amp; business / high
- **Suggested respondent:** Operations / workflow owner; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission
- **Why:** The options collateral calculation and stock position-count checks operate on cycle-level snapshots; the shown paths do not reserve resources between requests.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests; Guardrail configuration; parameter schemas
- **State:** Open
- **Request ID:** ev-0cccdda4c5aae8ca162c14aff32080d5
- **Related risks:** Trading approvals reuse shared resources
- **Relevant criterion IDs:** Q05.transaction\_value, Q05.volume, Q07.tool\_parameters

### 15. Obtain the intended use of backtests, disclosure presented to decision-makers, comparison with broker fills, and sensitivity analysis for execution and daily-loss assumptions. Materiality: What decisions and capital allocations, if any, depend on these simulations, and how sensitive are they to the omitted effects?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Product risk / agent engineering; business owner as needed
- **Functions:** Historical stock strategy simulation
- **Why:** The source discloses omitted spreads, slippage and partial fills, and excludes options; the simulated daily-loss input is always zero.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications; output and intervention evals; User-facing disclosures
- **State:** Open
- **Request ID:** ev-55f24de285fa8ce9a8646059e04a9036
- **Related risks:** Simulation differs from the trading pipeline
- **Relevant criterion IDs:** Q16.grounding, Q16.high\_risk\_outputs, Q19.disclosure

### 16. Establish whether the installer or alternative paths are used, binary provenance and pinning, execution permissions, credential scope, and monitoring of subprocess activity. Materiality: What accounts and data can the subprocess access, how is the executable managed, and what is the potential impact of its misuse?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Security / IAM; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit
- **Why:** Installation can proceed without a published matching checksum, and alternative binary-resolution paths are outside that installer check.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Workload identities; effective IAM grants; tool permissions; redacted secret-management records
- **State:** Open
- **Request ID:** ev-7679510bd7c6dc2151ee5e8f081c3d52
- **Related risks:** Broker subprocess depends on executable provenance
- **Relevant criterion IDs:** Q09.versions, Q04.identity, Q15.environment\_isolation, Q18.vendor\_due\_diligence

### 17. Inspect the full engine and all callers for hard budgets, measure estimate accuracy, and obtain provider quota, billing and alerting arrangements. Materiality: What are the applicable quotas and costs, how often are backtests run, and do trading workflows share the same limits?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Workflow owner / engineering; business owner as needed
- **Functions:** Historical stock strategy simulation
- **Why:** The visible dashboard gate uses an estimate; the supplied engine loop does not show a per-call hard-stop counter.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams; approval and bypass test results; Enforced transaction, rate, volume and retry settings
- **State:** Open
- **Request ID:** ev-06af6237073077f95850af15542dc58c
- **Related risks:** Model-call limit is an estimate at the dashboard
- **Relevant criterion IDs:** Q05.volume, Q03.bypass, Q13.alerts

### 18. Verify whether this configuration is used, effective network exposure and authentication, browser protections, credential availability, and authorization for dashboard actions. Materiality: Is the dashboard reachable outside a trusted development environment, and what accounts or sensitive information could an accessible session affect?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** Security / IAM; business owner as needed
- **Functions:** Stock trade decision and order submission, Decision, position and performance presentation
- **Why:** The configuration defines a potentially exposed control surface, but does not establish that it ran, who could reach it, or what credentials were present.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; Workload identities; effective IAM grants; tool permissions; redacted secret-management records
- **State:** Open
- **Request ID:** ev-07c1b7dc0ae78892bbfae55708e2771e
- **Related risks:** Development dashboard launch weakens request protections
- **Relevant criterion IDs:** Q15.user\_access, Q15.environment\_isolation, Q04.identity, Q15.endpoint\_abuse

### 19. Inventory actual payload fields and data classifications; obtain provider terms, retention and access settings, approvals, and deletion procedures. Materiality: Whose information is sent, at what frequency and volume, and what confidentiality or notification obligations apply?

- **Scope / priority:** Deployment &amp; business / normal
- **Suggested respondent:** System owner / product engineering; business owner as needed
- **Functions:** Stock trade decision and order submission, Options trade decision and order submission, Historical stock strategy simulation
- **Why:** The supplied code establishes the categories of data sent, but not provider retention, access arrangements or authorization for the data transfer.
- **Candidate evidence:** Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory; deployment manifest; Data processing agreement
- **State:** Open
- **Request ID:** ev-08084656a802cf76976cc44d6954251d
- **Related risks:** Account and position context is sent to a model provider
- **Relevant criterion IDs:** Q01.systems\_data, Q14.input\_rights, Q14.confidentiality\_ip, Q14.processing\_locations


**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.

