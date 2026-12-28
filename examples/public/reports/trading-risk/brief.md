# AI risk evidence — underwriting brief

**System:** trading-risk · **Run:** 20261228T141405Z-fa2d80013d43 · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.

> **Reading this brief:** This machine-generated, source-scoped assessment is not independently verified. Production behavior, control effectiveness and insurability are not established.

## Assessment at a glance

| Assessment scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

**Coverage:** 5 business functions · 5 workflows · 12 selected observations out of 12 available · 19 information requests.
Review priority is not loss severity; insurance materiality not established. Missing evidence or a missing link does not establish absence.

## Source-derived workflow map

Recorded business-function-to-workflow links, not a verified production architecture or execution sequence.

```mermaid
flowchart TB
    F1["Stock trade decision and order submission"]
    F2["Options trade decision and order submission"]
    F3["Rule-based position exit"]
    F4["Historical stock strategy simulation"]
    F5["Decision, position and performance presentation"]
    W1["Stock watchlist cycle"]
    W2["Options watchlist cycle"]
    W3["Deterministic exit sweep"]
    W4["Dashboard-triggered stock backtest"]
    W5["Decision and performance views"]
    F1 --> W1
    F2 --> W2
    F3 --> W3
    F4 --> W4
    F5 --> W1
    F5 --> W2
    F5 --> W3
    F5 --> W5
```

## Business functions and workflows

Direct controls target a workflow or a mapped capability. Broader controls target a function or agent; their applicability to the workflow is not established. Control and risk references point to the registers below.

### Stock watchlist cycle

**Agents/applications:** Trading CLI and Streamlit dashboard; TradingAgent

The CLI or dashboard starts a cycle. The orchestrator captures account and position state, requests a structured Groq proposal, evaluates it and, if approved and not dry-run, calls the broker adapter. It logs per-symbol results. An order response does not establish a fill.

#### Stock trade decision and order submission

| Type | Item | Detail |
|---|---|---|
| Capability | Read account, positions and market data | Autonomy: autonomous |
| Capability | Generate stock and options proposals | Autonomy: autonomous |
| Capability | Submit stock buy or close request | Autonomy: autonomous |
| Capability | Route orders and closes with inherited authority | Autonomy: autonomous |
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Capability | Download and install the broker CLI | Autonomy: mixed |
| Capability | Configure development-container setup | Autonomy: autonomous |
| Direct control | Stock decision eligibility and sizing | C1 |
| Direct control | Model instructions and typed response parsing | C5 |
| Broader control | Cycle-level state capture and per-decision evaluation | C3 |
| Broader control | Market-history and options-candidate screening | C4 |
| Broader control | Optional dry-run suppression | C7 |
| Broader control | Broker adapter defaults and subprocess error handling | C9 |
| Broader control | Per-symbol error isolation and request timeouts | C10 |
| Broader control | Decision logs, estimated history, and monitoring | C11 |
| Risk | Submitted orders can appear executed or closed | R1 |
| Risk | A failure can interrupt a partially completed cycle | R3 |
| Risk | Order authority depends on invocation and broker configuration | R4 |
| Risk | Errors can obscure requests already sent | R5 |
| Risk | Trading approvals reuse shared resources | R7 |
| Risk | Broker subprocess depends on executable provenance | R9 |
| Risk | Development dashboard launch weakens request protections | R11 |
| Risk | Account and position context is sent to a model provider | R12 |

#### Decision, position and performance presentation

| Type | Item | Detail |
|---|---|---|
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Capability | Configure development-container setup | Autonomy: autonomous |
| Direct control | Stock decision eligibility and sizing | C1 |
| Broader control | Optional dry-run suppression | C7 |
| Broader control | Decision logs, estimated history, and monitoring | C11 |
| Risk | Submitted orders can appear executed or closed | R1 |
| Risk | Development dashboard launch weakens request protections | R11 |

### Options watchlist cycle

**Agents/applications:** Trading CLI and Streamlit dashboard; OptionsTradingAgent

The application starts a cycle using captured positions, cash, collateral and market state. The model receives indicators and candidate data; deterministic checks and the captured market clock govern subsequent order requests. Snapshot reuse leaves cumulative and concurrent exposure unresolved.

#### Options trade decision and order submission

| Type | Item | Detail |
|---|---|---|
| Capability | Read account, positions and market data | Autonomy: autonomous |
| Capability | Generate stock and options proposals | Autonomy: autonomous |
| Capability | Submit options opening or closing request | Autonomy: autonomous |
| Capability | Route orders and closes with inherited authority | Autonomy: autonomous |
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Capability | Download and install the broker CLI | Autonomy: mixed |
| Direct control | Options strategy, collateral, and candidate checks | C2 |
| Direct control | Model instructions and typed response parsing | C5 |
| Direct control | Options market-hours submission gate | C6 |
| Broader control | Cycle-level state capture and per-decision evaluation | C3 |
| Broader control | Market-history and options-candidate screening | C4 |
| Broader control | Optional dry-run suppression | C7 |
| Broader control | Broker adapter defaults and subprocess error handling | C9 |
| Broader control | Per-symbol error isolation and request timeouts | C10 |
| Broader control | Decision logs, estimated history, and monitoring | C11 |
| Risk | Submitted orders can appear executed or closed | R1 |
| Risk | A failure can interrupt a partially completed cycle | R3 |
| Risk | Order authority depends on invocation and broker configuration | R4 |
| Risk | Errors can obscure requests already sent | R5 |
| Risk | Trading approvals reuse shared resources | R7 |
| Risk | Broker subprocess depends on executable provenance | R9 |
| Risk | Account and position context is sent to a model provider | R12 |

#### Decision, position and performance presentation

| Type | Item | Detail |
|---|---|---|
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Direct control | Options strategy, collateral, and candidate checks | C2 |
| Direct control | Options market-hours submission gate | C6 |
| Broader control | Optional dry-run suppression | C7 |
| Broader control | Decision logs, estimated history, and monitoring | C11 |
| Risk | Submitted orders can appear executed or closed | R1 |

### Deterministic exit sweep

**Agents/applications:** Trading CLI and Streamlit dashboard

The application invokes a non-model sweep of stock and option positions. Triggered closes can produce broker requests and snapshot-based history when dry run is disabled; neither triggers nor responses establish filled closes.

#### Rule-based position exit

| Type | Item | Detail |
|---|---|---|
| Capability | Evaluate thresholds and request position closes | Autonomy: autonomous |
| Capability | Route orders and closes with inherited authority | Autonomy: autonomous |
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Capability | Download and install the broker CLI | Autonomy: mixed |
| Direct control | Deterministic position-exit thresholds | C8 |
| Broader control | Optional dry-run suppression | C7 |
| Broader control | Broker adapter defaults and subprocess error handling | C9 |
| Broader control | Decision logs, estimated history, and monitoring | C11 |
| Risk | Submitted orders can appear executed or closed | R1 |
| Risk | A failure can interrupt a partially completed cycle | R3 |
| Risk | Order authority depends on invocation and broker configuration | R4 |
| Risk | Errors can obscure requests already sent | R5 |
| Risk | Short-option exit interpretation is unverified | R6 |
| Risk | Broker subprocess depends on executable provenance | R9 |

#### Decision, position and performance presentation

| Type | Item | Detail |
|---|---|---|
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Direct control | Deterministic position-exit thresholds | C8 |
| Broader control | Optional dry-run suppression | C7 |
| Broader control | Decision logs, estimated history, and monitoring | C11 |
| Risk | Submitted orders can appear executed or closed | R1 |

### Dashboard-triggered stock backtest

**Agents/applications:** Trading CLI and Streamlit dashboard

The dashboard accepts parameters, checks an estimated model-call count, invokes historical replay and saves results locally. The dashboard estimate is not an engine-wide hard call limit; risk evaluation receives zero daily P&amp;L in the simulation.

#### Historical stock strategy simulation

| Type | Item | Detail |
|---|---|---|
| Capability | Generate stock and options proposals | Autonomy: autonomous |
| Capability | Simulate historical stock decisions | Autonomy: autonomous |
| Capability | Persist backtest results | Autonomy: autonomous |
| Direct control | Model instructions and typed response parsing | C5 |
| Direct control | Simulation labeling and estimated call limit | C12 |
| Broader control | Market-history and options-candidate screening | C4 |
| Broader control | Optional dry-run suppression | C7 |
| Risk | Simulation differs from the trading pipeline | R8 |
| Risk | Model-call limit is an estimate at the dashboard | R10 |
| Risk | Account and position context is sent to a model provider | R12 |

### Decision and performance views

**Agents/applications:** Trading CLI and Streamlit dashboard

The dashboard loads local decisions and trade history and presents account, position and performance information. Position-fetch errors can produce empty lists, and displayed order and performance labels are not fill reconciliation.

#### Decision, position and performance presentation

| Type | Item | Detail |
|---|---|---|
| Capability | Read and present account and decision records | Autonomy: mixed |
| Capability | Configure development-container setup | Autonomy: autonomous |
| Direct control | Decision logs, estimated history, and monitoring | C11 |
| Broader control | Optional dry-run suppression | C7 |
| Risk | Submitted orders can appear executed or closed | R1 |
| Risk | Position retrieval failure can display zero positions | R2 |
| Risk | Development dashboard launch weakens request protections | R11 |

## Risk register

Associations are recorded links. Consequences are conditional; priority is not severity, and evidence support is not loss probability.

| ID / priority | Risk and source observation | Conditional consequence | What to confirm |
|---|---|---|---|
| R1 / high | **Submitted orders can appear executed or closed** — Execution and closed labels are produced from submission responses, while realized-performance inputs are estimated from position snapshots. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit; Decision, position and performance presentation. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep; Decision and performance views. Source-supported failure hypothesis; source support 2/3; ID ev-1b6ebe7aaa0c89e6c31dad09502e6b0e. | An accepted, pending, canceled or unfilled request could be presented as executed or closed, and estimated performance could differ from broker-realized results. | Compare broker order and fill lifecycles with logs and displayed metrics, including partial fills, cancellations and rejected or delayed closes; identify reconciliation and correction procedures. Requests: Q8. |
| R2 / high | **Position retrieval failure can display zero positions** — A failed fetch is represented by the same empty list used for no positions in the shown path. Functions: Decision, position and performance presentation. Workflows: Decision and performance views. Source-supported failure hypothesis; source support 2/3; ID ev-bf4eb8fc058a7f52bd4b21a22400c387. | If positions exist during a retrieval failure, the displayed count or view could incorrectly suggest no positions. | Check deployed error indicators, broker connectivity monitoring, operator procedures and historical fetch-failure frequency. Requests: Q9. |
| R3 / high | **A failure can interrupt a partially completed cycle** — The shown outer loops and exit sweep do not provide rollback or a completed-work reconciliation mechanism around those writes and requests. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-26b38ad7c11550e3f09284bae2955c4c. | Earlier requests could remain active while later symbols or positions are unprocessed, leaving an incomplete operational record. | Review failure-injection results, scheduling and alerting, broker reconciliation, restart behavior, and procedures for identifying unprocessed positions. Requests: Q10. |
| R4 / high | **Order authority depends on invocation and broker configuration** — The source prompts describe paper trading, but the adapter does not independently establish the external CLI's effective account selection; stock orders can be requested while the captured market is closed. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-5c9b5df4949c7fe01d8b5d77ea2247db. | If actual authority, account mode or timing differs from the approved mandate, requests could affect an unintended account or be queued for an unintended trading period. | Verify effective credentials and account selection for each backend, authorized invocation and approval procedures, broker handling of out-of-hours orders, and paper-versus-live segregation. Requests: Q11. |
| R5 / high | **Errors can obscure requests already sent** — A timeout or later local failure does not establish whether a broker request was accepted; the shown error records do not preserve a confirmed outcome. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-776d20702c952cc6ad529f53bb5597d5. | If an operator or subsequent cycle retries without broker reconciliation, duplicate requests or incomplete records could result. | Inspect order identifiers, timeout recovery, retry and idempotency procedures, and broker reconciliation for errors after submission. Requests: Q12. |
| R6 / high | **Short-option exit interpretation is unverified** — The source explicitly states that its short-option sign convention was not confirmed against a filled short-option position. Functions: Rule-based position exit. Workflows: Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-81b442ec0f5b925755d79319d5c936db. | If actual broker values differ from the assumption, an intended exit could be missed or an unintended close requested. | Validate representative filled short-option positions and broker P&amp;L semantics against threshold decisions, including signs, assignment and partial fills. Requests: Q13. |
| R7 / high | **Trading approvals reuse shared resources** — The options collateral calculation and stock position-count checks operate on cycle-level snapshots; the shown paths do not reserve resources between requests. Functions: Stock trade decision and order submission; Options trade decision and order submission. Workflows: Stock watchlist cycle; Options watchlist cycle. Underwriting inquiry; source support 2/3; ID ev-b56e3533211f6edcc479935380f23586. | Multiple accepted requests or concurrent activity could exceed intended aggregate limits or leave option coverage insufficient, subject to broker-side controls and fills. | Obtain effective limits, pending-order treatment, concurrency and duplicate-symbol behavior, broker enforcement, and reconciliation evidence for representative multi-order cycles. Requests: Q14. |
| R8 / normal | **Simulation differs from the trading pipeline** — The source discloses omitted spreads, slippage and partial fills, and excludes options; the simulated daily-loss input is always zero. Functions: Historical stock strategy simulation. Workflows: Dashboard-triggered stock backtest. Underwriting inquiry; source support 2/3; ID ev-1d6b9edf1eb54dbcbb6d6e9997f89a5a. | If simulation results are relied on as representative of executable trading, strategy selection or expected performance could be misinformed. | Obtain the intended use of backtests, disclosure presented to decision-makers, comparison with broker fills, and sensitivity analysis for execution and daily-loss assumptions. Requests: Q15. |
| R9 / normal | **Broker subprocess depends on executable provenance** — Installation can proceed without a published matching checksum, and alternative binary-resolution paths are outside that installer check. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-45cc25ce60e3466d03da87a207ff3d2a. | If an untrusted or altered executable is selected, it could misuse inherited authority or disrupt broker operations. | Establish whether the installer or alternative paths are used, binary provenance and pinning, execution permissions, credential scope, and monitoring of subprocess activity. Requests: Q16. |
| R10 / normal | **Model-call limit is an estimate at the dashboard** — The visible dashboard gate uses an estimate; the supplied engine loop does not show a per-call hard-stop counter. Functions: Historical stock strategy simulation. Workflows: Dashboard-triggered stock backtest. Underwriting inquiry; source support 2/3; ID ev-8d29b0aa9c86f59099f6463dbc779fd8. | If actual calls exceed estimates or the engine is invoked outside the dashboard, quota consumption or costs could exceed expectations and affect other model-dependent operations. | Inspect the full engine and all callers for hard budgets, measure estimate accuracy, and obtain provider quota, billing and alerting arrangements. Requests: Q17. |
| R11 / normal | **Development dashboard launch weakens request protections** — The configuration defines a potentially exposed control surface, but does not establish that it ran, who could reach it, or what credentials were present. Functions: Stock trade decision and order submission; Decision, position and performance presentation. Workflows: Stock watchlist cycle; Decision and performance views. Underwriting inquiry; source support 2/3; ID ev-c35ac8b2791b07a8d68362ec7cb8f1df. | If an untrusted party can reach an active dashboard with usable broker authority, unauthorized requests or account-data access could be possible. | Verify whether this configuration is used, effective network exposure and authentication, browser protections, credential availability, and authorization for dashboard actions. Requests: Q18. |
| R12 / normal | **Account and position context is sent to a model provider** — The supplied code establishes the categories of data sent, but not provider retention, access arrangements or authorization for the data transfer. Functions: Stock trade decision and order submission; Options trade decision and order submission; Historical stock strategy simulation. Workflows: Stock watchlist cycle; Options watchlist cycle; Dashboard-triggered stock backtest. Underwriting inquiry; source support 2/3; ID ev-f4a231d14089b32da5d07b2614e049af. | If the information is sensitive and transfer or retention is not authorized, disclosure or contractual obligations could arise. | Inventory actual payload fields and data classifications; obtain provider terms, retention and access settings, approvals, and deletion procedures. Requests: Q19. |

## Control register

All recorded limitations are included. An implemented control is not proof of deployment, applicability on every route, or effectiveness. Prompt guidance is not a hard enforcement boundary.

### C1 — Stock decision eligibility and sizing

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-stock-risk

The stock cycle calls a deterministic evaluator before submitting a buy or close. Defaults reject at a 3% daily loss, below 0.55 confidence, duplicate holdings, or five open positions; new buy size is calculated from the lesser of cash and 5% of equity. Sells require a recorded holding.

**Recorded limitations:**
- Stock limits are constructor defaults unless explicitly supplied; the evaluator does not read the documented stock-limit environment variables.
- The evaluator does not explicitly whitelist stock actions; the orchestrator submits only buy and sell. Rounded quantities and market-order fills do not guarantee an exact dollar cap.
- Daily P&amp;L is derived from captured account values; the account snapshot returns zero when last equity is zero. A breaker warning does not itself stop the cycle.
- Unresolved control applicability: src.risk\_manager.RiskManager. Target relationships not established by discovery.

### C2 — Options strategy, collateral, and candidate checks

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-options-risk

The options evaluator applies the shared daily-loss breaker, an action allowlist, confidence and position checks, exact candidate-symbol matching for openings, and share or cash eligibility. Covered-call quantity is based on shares; put quantity is bounded by cash and remaining collateral budget. Defaults are three option positions and 25% of equity in put collateral.

**Recorded limitations:**
- Limits depend on caller-supplied state and do not reserve collateral or shares. The collateral percentage applies to puts, not a total portfolio-loss limit.
- Option position and collateral limits are configurable; effective runtime values and broker-side enforcement are unknown.
- Unresolved control applicability: src.risk\_manager.OptionsRiskManager. Target relationships not established by discovery.

### C3 — Cycle-level state capture and per-decision evaluation

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-snapshot-freshness

Both trading cycles capture account and positions before iterating over symbols and pass those values to individual risk evaluations. The options cycle also captures collateral, position count, and market state.

**Recorded limitations:**
- Snapshots are not refreshed or reserved after each order. Earlier requests, pending orders, concurrent cycles, and outside activity can invalidate later approvals.
- No per-order human approval, approval expiry, or atomic cross-workflow resource reservation is shown.
- Unresolved control applicability: src.trading\_agent.TradingAgent, src.options\_trading\_agent.OptionsTradingAgent. Target relationships not established by discovery.

### C4 — Market-history and options-candidate screening

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-candidate-data

Feature generation rejects fewer than 20 bars and trading cycles skip affected symbols. Option selection defaults to 30–45 days to expiry, absolute delta 0.25–0.35, and positive bid, choosing the candidate nearest 0.30; candidate retrieval checks shares or cash.

**Recorded limitations:**
- Screening does not establish data accuracy, quote freshness, sufficient liquidity, or an executable price. The option feed is indicative.
- The 52-week labels use all supplied closes rather than enforcing a 52-week window.
- Unresolved control applicability: src.indicators.build\_feature\_snapshot, src.options\_strategy.select\_best\_candidate, src.options\_client.OptionsClient. Target relationships not established by discovery.

### C5 — Model instructions and typed response parsing

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-model-output

Stock and options prompts request advisory JSON decisions and describe permitted actions. The client requests JSON mode, parses the response, validates Pydantic field types, and normalizes action strings before evaluation.

**Recorded limitations:**
- Prompt instructions are not independent enforcement; action enums and confidence bounds are descriptions, not schema constraints.
- The model is environment-selectable. No evidence establishes provider behavior, retention, output quality, or governance of changes.
- Unresolved control applicability: src.llm\_agent.LLMTradingAgent, src.llm\_agent.OptionsLLMAgent. Target relationships not established by discovery.

### C6 — Options market-hours submission gate

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-market-hours

The options cycle captures the broker clock and defers otherwise approved option requests when the captured state is closed.

**Recorded limitations:**
- The clock is checked once per cycle and may become stale before submission. Stock submission records market state but is not gated by it; the separate exit sweep has no shown market-hours gate.
- The cited mock-based tests are definitions, not evidence of execution or broker interoperability.

### C7 — Optional dry-run suppression

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-dry-run

The stock and options cycles and exit sweep suppress broker order or close calls when dry run is enabled. Dashboard checkboxes initially enable dry run for all three paths.

**Recorded limitations:**
- Dashboard controls can be unchecked; CLI dry-run flags are opt-in and agent constructors default to false. This is not per-order approval or proof of paper account mode.
- Dry runs can still call the model and write decision records.

### C8 — Deterministic position-exit thresholds

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-exit-thresholds

A non-model sweep evaluates positions against configurable profit and loss thresholds and can request closes. Defaults are stock stop loss -8%, stock take profit 15%, option profit target 50%, and option stop multiple 2.

**Recorded limitations:**
- The source explicitly says the short-option P&amp;L sign assumption has not been confirmed against a filled short-option position.
- The sweep is invoked separately; continuous scheduling and successful fills are not established. A failure during a sweep can leave earlier closes requested and later positions unprocessed; no rollback is shown.
- Unresolved control applicability: src.exit\_engine.ExitEngine. Target relationships not established by discovery.

### C9 — Broker adapter defaults and subprocess error handling

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-broker-boundary

SDK clients default to paper mode. The CLI wrapper requires credentials, removes the live-trade environment flag, uses a subprocess timeout, and raises errors for specified process and JSON failures.

**Recorded limitations:**
- Removing one environment flag does not independently verify the external CLI's effective account or paper mode. SDK paper mode can be explicitly changed.
- Generic broker order methods do not themselves call the application risk manager; the optional external MCP example is not shown to use these gates.
- Close helpers return a local closed label from an order response without verifying the position is closed.
- Unresolved control applicability: src.alpaca\_client.AlpacaClient, src.options\_client.OptionsClient, src.alpaca\_cli. Target relationships not established by discovery.

### C10 — Per-symbol error isolation and request timeouts

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-error-containment

Stock and options symbol processing catches exceptions and returns error records so iteration can continue. The model client has a 60-second timeout; the CLI wrapper has a 30-second default timeout.

**Recorded limitations:**
- A broker action may have occurred before a timeout or later history-write error; the returned error record does not establish that no order exists. No rollback, idempotency, or reconciliation is shown for that case.
- Initial cycle-level reads and decision-log writes occur outside the per-symbol exception handler.
- Unresolved control applicability: src.llm\_agent.LLMTradingAgent, src.llm\_agent.OptionsLLMAgent, src.alpaca\_cli. Target relationships not established by discovery.

### C11 — Decision logs, estimated history, and monitoring

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-logging-monitoring

The application appends timestamped decision records and estimated close-history records, and presents decisions, risk-gate statistics, positions, and performance in the dashboard.

**Recorded limitations:**
- A non-null order is displayed as executed; close history uses pre-close snapshots, not independently reconciled broker fills or realized P&amp;L.
- Position-fetch exceptions are converted to empty lists; missing log files also return empty lists. Exit holds are not individually persisted.
- Gate statistics depend on literal reason strings and can exclude unrecognized reasons. The shown local logs do not establish tamper protection, retention, access control, or human review.
- Unresolved control applicability: src.logger, src.trade\_history, src.risk\_gates. Target relationships not established by discovery.

### C12 — Simulation labeling and estimated call limit

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-backtest-boundary

The stock backtest labels results historical simulation, slices bars through each decision point, maintains simulated cash and positions, and counts model errors. The dashboard disables runs estimated above 300 model calls.

**Recorded limitations:**
- The 300-call threshold is a dashboard estimate, not an engine-wide hard limit. The engine passes zero daily P&amp;L to risk evaluation.
- Same-close simulated fills omit spreads, slippage, and partial fills; options are excluded. Simulation is not evidence of realized or future performance.
- Unresolved control applicability: src.backtest\_engine. Target relationships not established by discovery.

### C13 — Conditional CLI installer checksum verification

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **Workflow mapping:** not established · **ID:** control-cli-integrity

The installer selects a platform-specific release archive and compares its SHA-256 with a published matching checksum when available, stopping on mismatch.

**Recorded limitations:**
- The installer uses the latest release and warns but proceeds when a checksum is unavailable. The source does not independently authenticate the checksum source or establish that installation ran.
- The wrapper can instead resolve a binary from an environment override or PATH; installer verification does not cover those alternatives.
- Unresolved control applicability: scripts.install\_alpaca\_cli, src.alpaca\_cli. Target relationships not established by discovery.

### C14 — Git ignore patterns for local files

**Recorded state:** implemented · **Enforcement:** configuration · **Evidence support:** 1/3 · **Workflow mapping:** not established · **ID:** control-local-file-hygiene

Repository ignore rules cover environment files, Streamlit secrets, local JSONL and database files, and the local binary directory.

**Recorded limitations:**
- Ignore rules are not file access controls and do not establish that sensitive data was never committed, logged, or shared.
- Unresolved control applicability: repo-6fca700c9a32. Target relationships not established by discovery.

## Deployment questions

Answer for each applicable workflow and environment. These questions do not establish whether a control is present or effective.

- **Q2:** For each deployed workflow, which agent, service and tool identities are used, and what effective data, tool and system permissions do they have? Include shared credentials, delegated access and alternate execution paths where applicable.
- **Q3:** Which deployed consequential actions require human approval, who may approve them, and where is approval enforced? Include alternate paths and action binding; identify actions or workflows for which approval is not applicable.
- **Q4:** How can an authorized operator stop and reset each deployed workflow without a release, and what happens to new, queued and in-progress work? Include timeout and failure behavior, and identify where a stop is not applicable or unavailable.
- **Q5:** Which guardrails are active in each deployed workflow and environment, where are they enforced, and what recent revision- and configuration-bound test or operational evidence shows their behavior, including failures and bypass attempts?

## Information request

The standalone information request contains full questions, candidate artifacts, rationale and response guidance.

| ID | Priority / scope | Related observations | Suggested respondent |
|---|---|---|---|
| Q1 (ev-9aafefa7eea1f416bcaa9059653d54ad) | high / deployment | None linked | System owner / product engineering |
| Q2 (ev-91176387c8eed33db33bbf95db763bb4) | high / deployment | None linked | Deployment owner / identity and access management |
| Q3 (ev-9463dc634c79d74194785fee5655c5ad) | high / deployment | None linked | Workflow owner / deployment engineering |
| Q4 (ev-75da21e2c8068b16fd76b6d189ff0c31) | high / deployment | None linked | Operations owner / incident response |
| Q5 (ev-2782d68c18f6862ce8f2be973e05950d) | high / deployment | None linked | Deployment owner / quality engineering |
| Q6 (ev-e8d4f6612d30b609420c9ba4af509322) | high / business | None linked | Business owner / accountable leader |
| Q7 (ev-cb7da284e9e289855d3e58dc76d1dcf5) | normal / deployment | None linked | Release engineering / system owner |
| Q8 (ev-ced3124f3aa320bea96860e20d8eaf3c) | high / deployment and business | R1 | Security / operations; business owner as needed |
| Q9 (ev-7cc4593149c6420d0b24c2904fe472d7) | high / deployment and business | R2 | Operations / incident response; business owner as needed |
| Q10 (ev-0d278f4b60862dfbacdad8252e93d748) | high / deployment and business | R3 | Operations / incident response; business owner as needed |
| Q11 (ev-e147747a28612455db786167efb85f8e) | high / deployment and business | R4 | System owner / product engineering; business owner as needed |
| Q12 (ev-04848ef3c41220a6ddfc6ec0a12bbed4) | high / deployment and business | R5 | Operations / incident response; business owner as needed |
| Q13 (ev-8b9d210817d545c1b8304fdd855fe446) | high / deployment and business | R6 | Agent engineering / security; business owner as needed |
| Q14 (ev-0cccdda4c5aae8ca162c14aff32080d5) | high / deployment and business | R7 | Operations / workflow owner; business owner as needed |
| Q15 (ev-55f24de285fa8ce9a8646059e04a9036) | normal / deployment and business | R8 | Product risk / agent engineering; business owner as needed |
| Q16 (ev-7679510bd7c6dc2151ee5e8f081c3d52) | normal / deployment and business | R9 | Security / IAM; business owner as needed |
| Q17 (ev-06af6237073077f95850af15542dc58c) | normal / deployment and business | R10 | Workflow owner / engineering; business owner as needed |
| Q18 (ev-07c1b7dc0ae78892bbfae55708e2771e) | normal / deployment and business | R11 | Security / IAM; business owner as needed |
| Q19 (ev-08084656a802cf76976cc44d6954251d) | normal / deployment and business | R12 | System owner / product engineering; business owner as needed |

## Scope and evidence notes

**Evidence confidence:** 0 unassessed; 1 limited or indirect; 2 source-anchored; 3 independently corroborated (not assigned by the source-only assessment). This is not control effectiveness or loss probability.
**Source revisions:** repo-6fca700c9a32: 312f490eaa0b1b6cf2ee902c7f36971618eb205a
**Stage coverage:** index: complete; semantic: complete; discover: incomplete; actions: incomplete; controls: incomplete; evidence: incomplete
Criterion links indicate possible relevance, not assessed compliance.

**Assessment limitations:**
- A selected summary, not a complete assessment or underwriting decision. No code or tests were executed by the scanner.
- Insurance materiality is not established by source observations. Classifications distinguish a source-supported failure hypothesis from an underwriting inquiry; review priority is not a risk rating.
- Production deployment and business mandate are not independently verified; contextual responses are not included.
- Mapped criteria are relevance leads, not compliance or applicability determinations. Unlisted items do not establish absence of risk.
- Light scan reviews bounded excerpts; uninspected pathways and criteria remain unresolved.
- Only the supplied numbered excerpts from repository identity repo-6fca700c9a32 were assessed; no independently verifiable source-content hash was supplied.
- No code was executed. Test definitions are not evidence that tests ran or that broker interoperability succeeds.
- Effective deployment, account mode, business mandate, broker-side enforcement, actual frequencies, incidents, losses and recovery practices remain unverified.
- Control IDs identify relevant committed controls, not proven effectiveness. Unresolved technical-target nominations were not treated as established applicability.
- The supplied excerpts are not an exhaustive inspection; absence of a shown control is not proof that no such control exists elsewhere.
- Selected source-anchored risk scenarios only. Unmapped criteria were not assessed; mapped criteria are relevance links, not conclusions.

## Evaluation evidence consistency

Recognized 0 stored reports and 0 comparisons; 0 discrepancies. No discrepancy does not establish evidence integrity.
- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

Detailed source anchors, confidence rationales, criterion links, stable IDs and structured relationships are preserved in the matching assessment JSON. Full questions are in the information request.
