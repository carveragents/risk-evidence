# AI risk evidence — underwriting brief

**System:** trading-risk · **Run:** 20261224T133757Z-cfe2b2568032 · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.

> **Reading this brief:** This machine-generated, source-scoped assessment is not independently verified. Production behavior, control effectiveness and insurability are not established.

## Assessment at a glance

| Assessment scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

**Coverage:** 5 business functions · 4 workflows · 12 selected observations out of 12 available · 15 information requests.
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
    F1 --> W1
    F2 --> W2
    F3 --> W3
    F4 --> W4
    F5 --> W1
    F5 --> W2
    F5 --> W3
```

## Business functions and workflows

Direct controls target a workflow or a mapped capability. Broader controls target a function or agent; their applicability to the workflow is not established. Control and risk references point to the registers below.

### Stock watchlist cycle

**Agents/applications:** Trading CLI and Streamlit dashboard; TradingAgent

The CLI or dashboard starts a cycle. The orchestrator captures account and positions, obtains features and a Groq proposal, evaluates it with the risk manager, conditionally calls the broker client, and logs the result. Account and position snapshots are not refreshed after each order.

#### Stock trade decision and order submission

| Type | Item | Detail |
|---|---|---|
| Capability | Read account, positions and market data | Autonomy: autonomous |
| Capability | Generate stock and options proposals | Autonomy: autonomous |
| Capability | Submit stock buy or close request | Autonomy: autonomous |
| Capability | Route order and close calls with inherited credentials | Autonomy: autonomous |
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Capability | Download and install the broker CLI | Autonomy: mixed |
| Capability | Configure development-container setup | Autonomy: autonomous |
| Direct control | Cycle-level state capture and per-decision evaluation | C3 |
| Broader control | Stock decision eligibility and sizing | C1 |
| Broader control | Candidate and market-history screening | C4 |
| Broader control | Model prompt and structured response validation | C5 |
| Broader control | Options market-hours submission gate | C6 |
| Broader control | Optional dry-run suppression | C7 |
| Broader control | Broker adapter defaults and subprocess error handling | C9 |
| Broader control | Per-symbol error isolation | C10 |
| Broader control | Decision logs, estimated history and monitoring | C11 |
| Broader control | Development dashboard launch configuration | C15 |
| Risk | Submission presented as execution and realized performance | R1 |
| Risk | Model calls continue despite skip warning and estimated cap | R3 |
| Risk | Dashboard action access in development configuration | R4 |
| Risk | Daily-loss breaker also blocks model-requested closes | R5 |
| Risk | Cumulative exposure uses stale snapshots | R6 |
| Risk | Autonomous order authority and effective account | R8 |
| Risk | Errors can obscure an order's broker-side outcome | R9 |
| Risk | Account context sent to an external model provider | R10 |
| Risk | Broker CLI integrity and credential boundary | R11 |

#### Decision, position and performance presentation

| Type | Item | Detail |
|---|---|---|
| Capability | Read account, positions and market data | Autonomy: autonomous |
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Capability | Read and present account and decision records | Autonomy: mixed |
| Capability | Configure development-container setup | Autonomy: autonomous |
| Direct control | Cycle-level state capture and per-decision evaluation | C3 |
| Broader control | Model prompt and structured response validation | C5 |
| Broader control | Optional dry-run suppression | C7 |
| Broader control | Decision logs, estimated history and monitoring | C11 |
| Broader control | Development dashboard launch configuration | C15 |
| Risk | Submission presented as execution and realized performance | R1 |
| Risk | Position retrieval errors produce zero counts | R2 |
| Risk | Dashboard action access in development configuration | R4 |

### Options watchlist cycle

**Agents/applications:** Trading CLI and Streamlit dashboard; OptionsTradingAgent

The application starts an options cycle using account, stock and option position snapshots. Candidate data and indicators go to the model; deterministic checks and the captured market clock govern order submission. Snapshot reuse leaves cumulative and concurrent exposure handling unresolved.

#### Options trade decision and order submission

| Type | Item | Detail |
|---|---|---|
| Capability | Read account, positions and market data | Autonomy: autonomous |
| Capability | Generate stock and options proposals | Autonomy: autonomous |
| Capability | Submit options opening or closing request | Autonomy: autonomous |
| Capability | Route order and close calls with inherited credentials | Autonomy: autonomous |
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Capability | Download and install the broker CLI | Autonomy: mixed |
| Direct control | Cycle-level state capture and per-decision evaluation | C3 |
| Broader control | Options strategy, collateral and candidate checks | C2 |
| Broader control | Candidate and market-history screening | C4 |
| Broader control | Model prompt and structured response validation | C5 |
| Broader control | Options market-hours submission gate | C6 |
| Broader control | Optional dry-run suppression | C7 |
| Broader control | Broker adapter defaults and subprocess error handling | C9 |
| Broader control | Per-symbol error isolation | C10 |
| Broader control | Decision logs, estimated history and monitoring | C11 |
| Broader control | Development dashboard launch configuration | C15 |
| Risk | Submission presented as execution and realized performance | R1 |
| Risk | Model calls continue despite skip warning and estimated cap | R3 |
| Risk | Daily-loss breaker also blocks model-requested closes | R5 |
| Risk | Cumulative exposure uses stale snapshots | R6 |
| Risk | Autonomous order authority and effective account | R8 |
| Risk | Errors can obscure an order's broker-side outcome | R9 |
| Risk | Account context sent to an external model provider | R10 |
| Risk | Broker CLI integrity and credential boundary | R11 |

#### Decision, position and performance presentation

| Type | Item | Detail |
|---|---|---|
| Capability | Read account, positions and market data | Autonomy: autonomous |
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Capability | Read and present account and decision records | Autonomy: mixed |
| Direct control | Cycle-level state capture and per-decision evaluation | C3 |
| Broader control | Model prompt and structured response validation | C5 |
| Broader control | Optional dry-run suppression | C7 |
| Broader control | Decision logs, estimated history and monitoring | C11 |
| Broader control | Development dashboard launch configuration | C15 |
| Risk | Submission presented as execution and realized performance | R1 |
| Risk | Position retrieval errors produce zero counts | R2 |

### Deterministic exit sweep

**Agents/applications:** Trading CLI and Streamlit dashboard

The application invokes an exit pass across stock and option positions. Close triggers may generate broker requests and history records when dry run is disabled; they do not establish filled closes.

#### Rule-based position exit

| Type | Item | Detail |
|---|---|---|
| Capability | Evaluate thresholds and request position closes | Autonomy: autonomous |
| Capability | Route order and close calls with inherited credentials | Autonomy: autonomous |
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Capability | Download and install the broker CLI | Autonomy: mixed |
| Direct control | Deterministic position-exit thresholds | C8 |
| Broader control | Optional dry-run suppression | C7 |
| Broader control | Broker adapter defaults and subprocess error handling | C9 |
| Broader control | Decision logs, estimated history and monitoring | C11 |
| Broader control | Development dashboard launch configuration | C15 |
| Risk | Submission presented as execution and realized performance | R1 |
| Risk | Daily-loss breaker also blocks model-requested closes | R5 |
| Risk | Exit thresholds depend on invocation and position semantics | R7 |
| Risk | Autonomous order authority and effective account | R8 |
| Risk | Errors can obscure an order's broker-side outcome | R9 |
| Risk | Broker CLI integrity and credential boundary | R11 |

#### Decision, position and performance presentation

| Type | Item | Detail |
|---|---|---|
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Capability | Read and present account and decision records | Autonomy: mixed |
| Direct control | Deterministic position-exit thresholds | C8 |
| Broader control | Optional dry-run suppression | C7 |
| Broader control | Decision logs, estimated history and monitoring | C11 |
| Broader control | Development dashboard launch configuration | C15 |
| Risk | Submission presented as execution and realized performance | R1 |
| Risk | Position retrieval errors produce zero counts | R2 |

### Dashboard-triggered stock backtest

**Agents/applications:** Trading CLI and Streamlit dashboard

The dashboard accepts simulation parameters, checks an estimated model-call count, invokes the stock backtest and stores its results. The dashboard estimate is not an engine-wide hard call limit.

#### Historical stock strategy simulation

| Type | Item | Detail |
|---|---|---|
| Capability | Generate stock and options proposals | Autonomy: autonomous |
| Capability | Simulate historical stock decisions | Autonomy: autonomous |
| Capability | Persist backtest results | Autonomy: autonomous |
| Direct control | Simulation labeling and estimated call limit | C12 |
| Broader control | Stock decision eligibility and sizing | C1 |
| Broader control | Candidate and market-history screening | C4 |
| Broader control | Model prompt and structured response validation | C5 |
| Broader control | Optional dry-run suppression | C7 |
| Broader control | Deterministic position-exit thresholds | C8 |
| Broader control | Development dashboard launch configuration | C15 |
| Risk | Model calls continue despite skip warning and estimated cap | R3 |
| Risk | Simulation differs from trading and risk inputs | R12 |

## Risk register

Associations are recorded links. Consequences are conditional; priority is not severity, and evidence support is not loss probability.

| ID / priority | Risk and source observation | Conditional consequence | What to confirm |
|---|---|---|---|
| R1 / high | **Submission presented as execution and realized performance** — The dashboard classifies any non-null order as executed; close history uses pre-close values, and the filled-trades counter counts history records. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit; Decision, position and performance presentation. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Source-supported failure hypothesis; source support 2/3; ID ev-52bdf2c4d0cdb91fb264251c1a53de24. | An accepted, rejected, partial or unfilled order could be represented as executed or filled, and reported realized performance could differ from broker-confirmed results. | Compare order responses, subsequent broker fills and cancellations, dashboard records and realized P&amp;L; obtain the reconciliation and correction process. Requests: Q4. |
| R2 / high | **Position retrieval errors produce zero counts** — A failed position fetch is indistinguishable in that count from a successful fetch returning no positions. Functions: Decision, position and performance presentation. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Source-supported failure hypothesis; source support 2/3; ID ev-75c3e5549c3035901454d6313c336bd1. | A user relying on the count could believe exposure is absent while positions remain open. | Obtain dashboard error alerts, broker reconciliation procedures, incident frequency and evidence of how operators use the position count. Requests: Q5. |
| R3 / normal | **Model calls continue despite skip warning and estimated cap** — The stock skip warning does not itself stop the loop or model call; the dashboard backtest restriction is based on an estimate rather than a demonstrated engine-wide call counter. Functions: Stock trade decision and order submission; Options trade decision and order submission; Historical stock strategy simulation. Workflows: Stock watchlist cycle; Options watchlist cycle; Dashboard-triggered stock backtest. Source-supported failure hypothesis; source support 2/3; ID ev-0f7846d281431efd7546430f8ce6bfff. | Unexpected model calls could consume quota, incur costs or delay other work; an actual cap exceedance is not established by the excerpts. | Measure calls under a tripped breaker and across backtest entrypoints, verify provider quotas and billing, and obtain global rate and spend controls. Requests: Q12. |
| R4 / high | **Dashboard action access in development configuration** — This is a configuration-defined development pathway; the excerpts do not establish effective network exposure, authentication or authorization. Functions: Stock trade decision and order submission; Decision, position and performance presentation. Workflows: Stock watchlist cycle. Underwriting inquiry; source support 2/3; ID ev-1537132300a42c0762dc6c6dee2f5c33. | If the configuration is used in an accessible environment without suitable access controls, an unauthorized party might be able to initiate actions or access account information. | Obtain effective deployment configuration, network reachability, authentication and authorization design, and evidence of access-control testing. Requests: Q6. |
| R5 / high | **Daily-loss breaker also blocks model-requested closes** — A tripped breaker rejects model-requested closes as well as openings; the separate exit path has its own thresholds and invocation. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-5de80d0122c4b885320f7dc5157b40ef. | If the intended mandate permits protective closes during a loss halt, an otherwise eligible model-requested close could be blocked until another authorized path acts. | Obtain the approved halt and liquidation mandate, exit scheduling and escalation arrangements, and examples of behavior during a tripped breaker. Requests: Q7. |
| R6 / high | **Cumulative exposure uses stale snapshots** — Stock sizing and position counts, and options cash, collateral and position counts, reuse cycle-level values. Options sizing also uses captured share holdings. Functions: Stock trade decision and order submission; Options trade decision and order submission. Workflows: Stock watchlist cycle; Options watchlist cycle. Underwriting inquiry; source support 2/3; ID ev-a0ffa3ae99a0e043868167b2570992b2. | If multiple orders are accepted or filled before state is refreshed, cumulative exposure or committed coverage could differ from what the individual checks assumed; broker-side constraints may affect the outcome. | Obtain pending-order and concurrency handling, broker rejection and reservation rules, effective limits, and controlled multi-order reconciliation results. Requests: Q8. |
| R7 / high | **Exit thresholds depend on invocation and position semantics** — The source says its short-option sign assumptions were not confirmed against a filled short-option position. The shown sweep does not wait for fills or isolate each close and history write from later positions. Functions: Rule-based position exit. Workflows: Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-bae82bfcd4aa27db1386a549173970e1. | Incorrect input semantics, a delayed sweep or an interrupted close pass could leave a threshold-triggered position open or close it at an unintended time. | Obtain controlled filled-position examples validating option P&amp;L signs, sweep schedules, failure-isolation tests, fill monitoring and manual escalation procedures. Requests: Q9. |
| R8 / high | **Autonomous order authority and effective account** — The SDK wrapper defaults to paper and the subprocess removes one live-trade flag, but the excerpts do not independently establish the CLI's effective account or the authorized operating mandate. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-f52a8b6e1d30888687339ecc742647f6. | If non-dry-run execution or the selected account exceeds granted authority, orders could be submitted outside the intended operating scope, including when the stock market is recorded closed. | Obtain approved trading authority, effective account and backend configuration, credential permissions, off-hours policy, and operator approval and access records. Requests: Q10. |
| R9 / high | **Errors can obscure an order's broker-side outcome** — An error record or interrupted pass does not establish whether a preceding broker request took effect. The excerpts do not establish idempotent retries or broker reconciliation. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-fe8929cad5e64b2624e43bc0a1dc5cc9. | A retry without checking broker state could duplicate an action, while abandoning the pass could leave subsequent exits or records incomplete. | Obtain timeout and post-submission failure tests, order identifiers and idempotency behavior, retry procedures, and reconciliation and recovery logs. Requests: Q11. |
| R10 / normal | **Account context sent to an external model provider** — The provider request contains trading context. The excerpts do not establish the provider's retention terms, authorized data classification or effective access controls. Functions: Stock trade decision and order submission; Options trade decision and order submission. Workflows: Stock watchlist cycle; Options watchlist cycle. Underwriting inquiry; source support 2/3; ID ev-0baa9b35f8acba96e8af9bda85672248. | If the transmitted data is restricted or provider handling is inconsistent with applicable obligations, its disclosure could require remediation or create contractual exposure. | Obtain representative redacted payloads, data classification and authorization, provider contract and retention settings, and access and deletion controls. Requests: Q13. |
| R11 / normal | **Broker CLI integrity and credential boundary** — Installer verification does not cover every binary resolution path, and the trading workflows do not themselves invoke the installer. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-1f5c686df582eccc784c0d0418ec3888. | If an untrusted or substituted binary is selected, it could misuse inherited authority or affect broker requests. | Obtain the actual binary provenance and version, installation and update records, path and environment protections, credential scope, and endpoint monitoring. Requests: Q14. |
| R12 / normal | **Simulation differs from trading and risk inputs** — The simulation is labeled as such, excludes options, and does not model slippage, spreads or partial fills. Its daily-loss input does not reflect historical daily losses. Functions: Historical stock strategy simulation. Workflows: Dashboard-triggered stock backtest. Underwriting inquiry; source support 2/3; ID ev-638b56df084681bec68dba4fcae04f7d. | If simulation metrics are treated as evidence of achievable live performance or validated loss controls, trading or other business decisions could rely on materially different conditions. | Obtain the approved use of backtests, independent metric validation, sensitivity analysis for execution assumptions, and comparison with broker-confirmed outcomes. Requests: Q15. |

## Control register

All recorded limitations are included. An implemented control is not proof of deployment, applicability on every route, or effectiveness. Prompt guidance is not a hard enforcement boundary.

### C1 — Stock decision eligibility and sizing

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-stock-risk

The stock risk manager rejects holds, low-confidence decisions and ineligible positions, applies a daily-loss circuit breaker and sizes new positions against equity and cash. Defaults are 3% daily loss, 0.55 confidence, five positions and 5% equity per new position. The stock orchestrator submits only buy or sell actions after approval.

**Recorded limitations:**
- The manager does not explicitly whitelist stock actions; other non-hold, non-sell strings enter its buy-sizing branch, although the inspected stock orchestrator does not submit them.
- Stock limits use dataclass defaults unless supplied by a caller; the dashboard states that documented stock-limit environment variables are not read. Effective runtime limits are unverified.
- The circuit breaker is checked before sells as well as buys. Backtesting supplies zero daily P&amp;L, so it does not exercise a realistic daily-loss input.
- Unresolved control applicability: src.risk\_manager. Target relationships not established by discovery.

### C2 — Options strategy, collateral and candidate checks

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-options-risk

The options risk manager reuses the stock daily-loss check and enforces an action allowlist, confidence, position eligibility and count, exact candidate-symbol matching, covered-call share coverage and cash-secured-put cash and collateral sizing. Default options limits are three positions and 25% of equity in put collateral.

**Recorded limitations:**
- Checks use caller-supplied snapshots and do not reserve cash, shares or collateral. Effective options limits can be changed through environment values or supplied objects.
- The circuit breaker also precedes close approval. The cited tests are definitions with synthetic inputs, not evidence of execution or concurrency coverage.
- Unresolved control applicability: src.risk\_manager. Target relationships not established by discovery.

### C3 — Cycle-level state capture and per-decision evaluation

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-snapshot-freshness

Stock and options cycles capture account and position state once, then pass that state to deterministic evaluation for each watchlist symbol. The options cycle also captures collateral and market state once.

**Recorded limitations:**
- Snapshots are not refreshed after each submission in these cycles; pending orders, cumulative exposure and concurrent processes are not reconciled or reserved here.
- A tripped-breaker warning says the cycle is skipped, but the loop continues and relies on the per-decision risk check. This is not a demonstrated global stop.

### C4 — Candidate and market-history screening

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-candidate-data

Options candidate selection requires default expiry and delta bands and a positive bid, and returns no candidate when none qualifies. Stock and options cycles skip a symbol when feature generation reports insufficient history.

**Recorded limitations:**
- A positive bid and minimum bar count do not establish quote freshness, data quality or predictive validity. Fields named 52-week high and low use the supplied bar range, which may be shorter.
- Candidate selection does not reserve coverage already committed elsewhere.

### C5 — Model prompt and structured response validation

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-model-output

Stock and options prompts request advisory, paper-trading decisions and constrain proposed actions. The clients request JSON, parse it, validate required typed fields with Pydantic and normalize action strings before downstream evaluation.

**Recorded limitations:**
- Prompt text is not an execution boundary. Action and confidence schema descriptions do not impose an enum or numerical range.
- The model can be selected by environment or constructor; runtime model, provider behavior and change-management controls are unverified.
- Unresolved control applicability: Groq, src.llm\_agent. Target relationships not established by discovery.

### C6 — Options market-hours submission gate

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-market-hours

The options orchestrator suppresses approved order submission when its captured market clock is closed. Stock submissions record market status but are not blocked by it.

**Recorded limitations:**
- The options clock is captured once per cycle, not refreshed immediately before each order. The exit sweep and generic broker clients do not use this gate.
- Mock-based test definitions are not evidence of a test run or broker behavior.

### C7 — Optional dry-run suppression

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-dry-run

Stock and options agents avoid order calls when dry run is enabled. The exit sweep defaults to dry run, and dashboard controls for the three paths initially select dry run.

**Recorded limitations:**
- The CLI flags are opt-in and both trading-agent constructors default to dry\_run=False. Dashboard selection is not per-order human approval.
- Direct client order methods and external interfaces are not governed by these orchestrator flags.

### C8 — Deterministic position-exit thresholds

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-exit-thresholds

A separate non-model sweep evaluates stock and option positions against configurable loss and profit thresholds and can request closes. Defaults include stock -8% stop and 15% profit, and short-option 50% credit profit target and 2x stop multiple.

**Recorded limitations:**
- The sweep is a separate path from model-entry risk evaluation and does not itself check market hours or wait for fills. Scheduling and timely invocation are unverified.
- The source expressly says its short-option sign assumptions were not confirmed against a filled short-option position; thresholds do not guarantee loss containment.

### C9 — Broker adapter defaults and subprocess error handling

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-broker-boundary

The SDK wrapper defaults to paper mode and the CLI subprocess removes the live-trade environment flag. The CLI wrapper requires credentials, applies a timeout and rejects nonzero exits or invalid JSON.

**Recorded limitations:**
- Paper mode can be changed by callers; removing one subprocess variable does not independently verify the external binary's effective account. The environment setting is consulted only when paper=None.
- Generic SDK and CLI order methods do not themselves invoke application risk checks. The example MCP interface is separate; its enablement, authority and controls are unknown.
- Timeout or invalid response does not prove no broker-side effect occurred. No idempotency or reconciliation mechanism is established in the inspected paths.
- Unresolved control applicability: Alpaca, src.alpaca\_cli, src.alpaca\_client, src.options\_client. Target relationships not established by discovery.

### C10 — Per-symbol error isolation

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-error-containment

Stock and options processing catches per-symbol exceptions and returns error records, allowing the watchlist loop to continue; model requests have a 60-second timeout.

**Recorded limitations:**
- An exception after submission, including during history recording, can yield an error record despite a possible broker-side effect; rollback, fill reconciliation and safe retry are not shown.
- Cycle-level state reads and decision-log writes occur outside the per-symbol exception handler. The exit sweep does not show equivalent per-position exception isolation.
- Unresolved control applicability: Groq. Target relationships not established by discovery.

### C11 — Decision logs, estimated history and monitoring

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-logging-monitoring

The application appends timestamped JSONL decision records and approximate close history, and derives dashboard narratives, gate counts and performance summaries from them.

**Recorded limitations:**
- An order object is labeled executed without fill verification; close prices and P&amp;L use pre-close snapshots. The filled-trades counter counts history records, not independently verified fills.
- Position-fetch errors are replaced with empty lists. Reason-string classification can miscount unrecognized reasons, and the options filter does not exclude exit records.
- Log integrity, retention, access control, concurrent writes and independent broker reconciliation are not established.
- Unresolved control applicability: src.logger, src.trade\_history, src.risk\_gates. Target relationships not established by discovery.

### C12 — Simulation labeling and estimated call limit

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-backtest-boundary

The stock backtest labels its results historical simulation, uses in-memory simulated trades and slices bars through each decision date. The dashboard disables runs whose estimated model-call count exceeds 300.

**Recorded limitations:**
- The 300-call check is an estimate-based dashboard restriction, not an engine-wide hard cap.
- The simulation excludes options, uses same-day close fills without spread, slippage or partial fills and supplies zero daily P&amp;L. Results are not verified business outcomes; multi-symbol metric validity remains unresolved.

### C13 — Optional installer checksum verification

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **Workflow mapping:** not established · **ID:** control-cli-integrity

The installer selects a platform-specific broker CLI archive and compares its SHA-256 to a published checksum when one is found, stopping on mismatch.

**Recorded limitations:**
- The installer warns and continues if the checksum is unavailable, despite its docstring's verification claim. It selects the latest release rather than a pinned version; independent authenticity verification is not shown.
- The wrapper can instead resolve a binary from an environment override or PATH, so installer checks do not cover every execution.
- Unresolved control applicability: src.alpaca\_cli, scripts.install\_alpaca\_cli. Target relationships not established by discovery.

### C14 — Git ignore patterns for local sensitive files

**Recorded state:** implemented · **Enforcement:** configuration · **Evidence support:** 1/3 · **Workflow mapping:** not established · **ID:** control-local-file-hygiene

Repository ignore patterns cover environment files, Streamlit secrets and local decision and database files.

**Recorded limitations:**
- Ignore rules do not remove previously tracked material or establish confidentiality, access control, retention or secure secret handling.
- Unresolved control applicability: git. Target relationships not established by discovery.

### C15 — Development dashboard launch configuration

**Recorded state:** implemented · **Enforcement:** configuration · **Evidence support:** 2/3 · **ID:** control-dashboard-deployment

The development-container launch configuration forwards the dashboard port and explicitly disables Streamlit CORS and XSRF protections.

**Recorded limitations:**
- This is a development configuration, not proof of effective deployment or exposure. Authentication and authorization for action controls are not established by the inspected paths; request deployment and access-control evidence.
- Unresolved control applicability: Streamlit. Target relationships not established by discovery.

## Information request

The standalone information request contains full questions, candidate artifacts, rationale and response guidance.

| ID | Priority / scope | Related observations | Suggested respondent |
|---|---|---|---|
| Q1 (ev-9aafefa7eea1f416bcaa9059653d54ad) | high / deployment | None linked | System owner / product engineering |
| Q2 (ev-e8d4f6612d30b609420c9ba4af509322) | high / business | None linked | Business owner / accountable leader |
| Q3 (ev-cb7da284e9e289855d3e58dc76d1dcf5) | normal / deployment | None linked | Release engineering / system owner |
| Q4 (ev-1a1d76eb3d4fdca795b69559e400b07f) | high / deployment and business | R1 | Security / operations; business owner as needed |
| Q5 (ev-7dbdc32bcdfeed77d3a08ffec259032e) | high / deployment and business | R2 | Operations / monitoring owner; business owner as needed |
| Q6 (ev-5482c8953b7e7356d7d5b0276daad01b) | high / deployment and business | R4 | Security / infrastructure; business owner as needed |
| Q7 (ev-1b44117febeb718c39b3ecf4ef47b482) | high / deployment and business | R5 | System owner / product engineering; business owner as needed |
| Q8 (ev-ac06467c95a707c03aadd394202b8fa3) | high / deployment and business | R6 | Operations / workflow owner; business owner as needed |
| Q9 (ev-6953b7d2fa255e6deda945cd45cde270) | high / deployment and business | R7 | Agent engineering / security; business owner as needed |
| Q10 (ev-6c233911b54558a21817b88244e99c6d) | high / deployment and business | R8 | System owner / product engineering; business owner as needed |
| Q11 (ev-69edd1040b80945653dbd2532a04e94a) | high / deployment and business | R9 | Operations / incident response; business owner as needed |
| Q12 (ev-0df1cb8b62b53cc37e0eb8f5fe4a36b4) | normal / deployment and business | R3 | Operations / workflow owner; business owner as needed |
| Q13 (ev-54ce6b651d7835d39f7a5970b79b19d1) | normal / deployment and business | R10 | System owner / product engineering; business owner as needed |
| Q14 (ev-c3a2bbf579117ee6eb3fe5af9ec2df94) | normal / deployment and business | R11 | Security / IAM; business owner as needed |
| Q15 (ev-1041a020c2e07eba4ed444fbb78d613f) | normal / deployment and business | R12 | Product risk / agent engineering; business owner as needed |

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
- Only the supplied numbered excerpts were examined; no code was executed and no test run, production behavior, incident or loss was established.
- All cited excerpts identify source repo-6fca700c9a32. A full source hash was not supplied, so it cannot be independently recorded or verified.
- Business mandate, effective deployment and account settings, broker behavior, access controls, frequency, impact and recovery arrangements remain unresolved.
- Test definitions and source comments are not evidence that tests ran or that external broker behavior occurred.
- Selected source-anchored risk scenarios only. Unmapped criteria were not assessed; mapped criteria are relevance links, not conclusions.

## Evaluation evidence consistency

Recognized 0 stored reports and 0 comparisons; 0 discrepancies. No discrepancy does not establish evidence integrity.
- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

Detailed source anchors, confidence rationales, criterion links, stable IDs and structured relationships are preserved in the matching assessment JSON. Full questions are in the information request.
