# AI risk evidence — underwriting brief

**System:** trading-risk · **Run:** 20261224T133757Z-cfe2b2568032 · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.
Machine-generated source assessment; no human verification, test execution, production certification or underwriting decision.

## Scope and summary

| Scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

5 business functions · 4 workflows · 13 capabilities · 15 recorded controls.
12 selected observations out of 12 available: 3 source-supported failure hypotheses, 9 underwriting inquiries, 0 awaiting explicit classification.
Review priority is not loss severity. Unlisted controls or risks are not proof of absence.

**Source revisions:**
- repo-6fca700c9a32: 312f490eaa0b1b6cf2ee902c7f36971618eb205a (42 indexed files)

**Stage coverage:** index: complete; semantic: complete; discover: incomplete; actions: incomplete; controls: incomplete; evidence: incomplete

### Workflow at a glance

| Business function / workflow | Capabilities | Direct controls | Selected observations |
|---|---:|---:|---:|
| Stock trade decision and order submission / Stock watchlist cycle | 8 | 1 | 9 |
| Options trade decision and order submission / Options watchlist cycle | 7 | 1 | 8 |
| Rule-based position exit / Deterministic exit sweep | 5 | 1 | 6 |
| Historical stock strategy simulation / Dashboard-triggered stock backtest | 3 | 1 | 2 |
| Decision, position and performance presentation / Stock watchlist cycle | 5 | 1 | 3 |
| Decision, position and performance presentation / Options watchlist cycle | 4 | 1 | 2 |
| Decision, position and performance presentation / Deterministic exit sweep | 3 | 1 | 2 |

Counts are recorded links, not assurance or completeness; shared items may appear in more than one workflow.

### Evidence confidence

Ordinal evidence-support score per source claim; not a probability, severity or guarantee of correctness. A code reference does not verify that a control works.
- **0/3:** Unassessed: no indexed source support or necessary context is unavailable.
- **1/3:** Limited: indexed reference, documentation, test definition or other indirect support; no line-anchored implementation reference.
- **2/3:** Source-anchored: indexed implementation/configuration reference with line range; interpretation has not been independently checked.
- **3/3:** Independently corroborated: relevant claim checked against additional evidence for the same version; reserved, never assigned by this source-only projection.

## Evaluation evidence consistency

Recognized 0 stored evaluation reports and 0 comparisons. 0 discrepancy/discrepancies recorded.
These are deterministic checks of stored claims and identifiers, not execution or certification. No discrepancy does not establish sound evaluation evidence.

- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

## Business functions and workflows

Capabilities describe possible source behavior and autonomy, not effective deployment permissions. Direct controls target the workflow or one of its mapped actions; broader controls target its function or agents, without proving enforcement on this path. Prompt guidance is not a hard guardrail. Shared observations are listed in each affected workflow; full details appear at their first occurrence.

### Stock trade decision and order submission

For each watchlist symbol, obtain market features and account context, request a model proposal, apply deterministic risk checks and, when approved and not in dry run, submit a buy or close an existing position. Stock market status is recorded but does not gate submission. (source confidence 2/3).

#### Stock watchlist cycle

The CLI or dashboard starts a cycle. The orchestrator captures account and positions, obtains features and a Groq proposal, evaluates it with the risk manager, conditionally calls the broker client, and logs the result. Account and position snapshots are not refreshed after each order. (source confidence 2/3).
**Agents/applications:** Trading CLI and Streamlit dashboard (2/3), TradingAgent (2/3)

**Capabilities and authority**

- **Read account, positions and market data** — read; autonomous; confidence 2/3. Target: Alpaca trading and market-data APIs. Stock and options cycles retrieve account and position snapshots, market status, bars and, where applicable, option candidates. Account and position snapshots are captured once per cycle, not refreshed after each order.
- **Generate stock and options proposals** — generate; autonomous; confidence 2/3. Target: Groq chat completions API. The model receives structured indicators, account context and positions; options requests also include candidate contracts. Responses are JSON-parsed and Pydantic-validated, then action strings are normalized. The schemas type action and confidence but do not enforce an action enum or confidence range. Prompts are source constants and snapshots vary at runtime; the model selection can be supplied by environment. No runtime prompt editor was identified in the inspected paths. Prompts are not an execution control.
- **Submit stock buy or close request** — write; autonomous; confidence 2/3. Target: Alpaca order and position APIs through CLI or SDK. After a model proposal, the stock risk manager checks loss, confidence, holdings, position count and sizing. An approved buy or sell can submit an order or close when dry run is disabled; market-closed status is recorded but does not block this path. CLI dry run is opt-in and the dashboard control defaults to dry run. Initiating a cycle is not per-order human approval. An order response does not establish a fill.
- **Route order and close calls with inherited credentials** — write; autonomous; confidence 2/3. Target: Alpaca SDK or external Alpaca CLI process. The clients default to the CLI execution backend, with an SDK path for other backend values. Generic client order methods do not themselves invoke the application risk manager. The subprocess inherits its environment and receives configured broker credentials; it removes the live-trade flag, but external binary account selection is not independently established. SDK constructors default to paper, while a caller can supply another paper value. Close helpers return a local closed label after an order response, not fill confirmation.
- **Append decision and exit-summary records** — write; autonomous; confidence 2/3. Target: Local data/decisions.jsonl. Stock and options cycles append per-symbol records; the exit sweep logs close triggers and a summary, including in dry runs. Local logging is not a broker fill confirmation. Access controls, retention, tamper protection and concurrent-write behavior are not established by this code.
- **Append estimated closed-trade history** — write; autonomous; confidence 2/3. Target: Local data/trade\_history.jsonl. Close pathways record position-snapshot prices and unrealized P&amp;L as approximate closed-trade values. Entry time is best-effort from decision logs; neither these records nor the close helper's status proves a fill.
- **Download and install the broker CLI** — write; mixed; confidence 2/3. Target: GitHub release assets and local bin directory. A separate installer entrypoint fetches latest release metadata and an archive, then writes the named binary locally. It verifies a published checksum if found, but warns and proceeds if none is found. This supports CLI-backed trading; the trading workflows do not themselves invoke the installer.
- **Configure development-container setup** — write; autonomous; confidence 2/3. Target: Development container packages and dashboard process. The development-container configuration specifies package installation commands and a dashboard launch with CORS and XSRF protections disabled. This is a configuration-defined setup pathway, not evidence that it ran or that these are effective deployment settings.

**Directly mapped controls**

- **Cycle-level state capture and per-decision evaluation** — implemented / code; confidence 2/3. Stock and options cycles capture account and position state once, then pass that state to deterministic evaluation for each watchlist symbol. The options cycle also captures collateral and market state once. **Limitations:** Snapshots are not refreshed after each submission in these cycles; pending orders, cumulative exposure and concurrent processes are not reconciled or reserved here.; A tripped-breaker warning says the cycle is skipped, but the loop continues and relies on the per-decision risk check. This is not a demonstrated global stop.

**Broader function/agent controls (workflow applicability not established)**

- **Stock decision eligibility and sizing** — implemented / code; confidence 2/3. The stock risk manager rejects holds, low-confidence decisions and ineligible positions, applies a daily-loss circuit breaker and sizes new positions against equity and cash. Defaults are 3% daily loss, 0.55 confidence, five positions and 5% equity per new position. The stock orchestrator submits only buy or sell actions after approval. **Limitations:** The manager does not explicitly whitelist stock actions; other non-hold, non-sell strings enter its buy-sizing branch, although the inspected stock orchestrator does not submit them.; Stock limits use dataclass defaults unless supplied by a caller; the dashboard states that documented stock-limit environment variables are not read. Effective runtime limits are unverified.; The circuit breaker is checked before sells as well as buys. Backtesting supplies zero daily P&amp;L, so it does not exercise a realistic daily-loss input.; Unresolved control applicability: src.risk\_manager. Target relationships not established by discovery.
- **Candidate and market-history screening** — implemented / code; confidence 2/3. Options candidate selection requires default expiry and delta bands and a positive bid, and returns no candidate when none qualifies. Stock and options cycles skip a symbol when feature generation reports insufficient history. **Limitations:** A positive bid and minimum bar count do not establish quote freshness, data quality or predictive validity. Fields named 52-week high and low use the supplied bar range, which may be shorter.; Candidate selection does not reserve coverage already committed elsewhere.
- **Model prompt and structured response validation** — implemented / mixed; confidence 2/3. Stock and options prompts request advisory, paper-trading decisions and constrain proposed actions. The clients request JSON, parse it, validate required typed fields with Pydantic and normalize action strings before downstream evaluation. **Limitations:** Prompt text is not an execution boundary. Action and confidence schema descriptions do not impose an enum or numerical range.; The model can be selected by environment or constructor; runtime model, provider behavior and change-management controls are unverified.; Unresolved control applicability: Groq, src.llm\_agent. Target relationships not established by discovery.
- **Options market-hours submission gate** — implemented / code; confidence 2/3. The options orchestrator suppresses approved order submission when its captured market clock is closed. Stock submissions record market status but are not blocked by it. **Limitations:** The options clock is captured once per cycle, not refreshed immediately before each order. The exit sweep and generic broker clients do not use this gate.; Mock-based test definitions are not evidence of a test run or broker behavior.
- **Optional dry-run suppression** — implemented / mixed; confidence 2/3. Stock and options agents avoid order calls when dry run is enabled. The exit sweep defaults to dry run, and dashboard controls for the three paths initially select dry run. **Limitations:** The CLI flags are opt-in and both trading-agent constructors default to dry\_run=False. Dashboard selection is not per-order human approval.; Direct client order methods and external interfaces are not governed by these orchestrator flags.
- **Broker adapter defaults and subprocess error handling** — implemented / mixed; confidence 2/3. The SDK wrapper defaults to paper mode and the CLI subprocess removes the live-trade environment flag. The CLI wrapper requires credentials, applies a timeout and rejects nonzero exits or invalid JSON. **Limitations:** Paper mode can be changed by callers; removing one subprocess variable does not independently verify the external binary's effective account. The environment setting is consulted only when paper=None.; Generic SDK and CLI order methods do not themselves invoke application risk checks. The example MCP interface is separate; its enablement, authority and controls are unknown.; Timeout or invalid response does not prove no broker-side effect occurred. No idempotency or reconciliation mechanism is established in the inspected paths.; Unresolved control applicability: Alpaca, src.alpaca\_cli, src.alpaca\_client, src.options\_client. Target relationships not established by discovery.
- **Per-symbol error isolation** — implemented / code; confidence 2/3. Stock and options processing catches per-symbol exceptions and returns error records, allowing the watchlist loop to continue; model requests have a 60-second timeout. **Limitations:** An exception after submission, including during history recording, can yield an error record despite a possible broker-side effect; rollback, fill reconciliation and safe retry are not shown.; Cycle-level state reads and decision-log writes occur outside the per-symbol exception handler. The exit sweep does not show equivalent per-position exception isolation.; Unresolved control applicability: Groq. Target relationships not established by discovery.
- **Decision logs, estimated history and monitoring** — implemented / code; confidence 2/3. The application appends timestamped JSONL decision records and approximate close history, and derives dashboard narratives, gate counts and performance summaries from them. **Limitations:** An order object is labeled executed without fill verification; close prices and P&amp;L use pre-close snapshots. The filled-trades counter counts history records, not independently verified fills.; Position-fetch errors are replaced with empty lists. Reason-string classification can miscount unrecognized reasons, and the options filter does not exclude exit records.; Log integrity, retention, access control, concurrent writes and independent broker reconciliation are not established.; Unresolved control applicability: src.logger, src.trade\_history, src.risk\_gates. Target relationships not established by discovery.
- **Development dashboard launch configuration** — implemented / configuration; confidence 2/3. The development-container launch configuration forwards the dashboard port and explicitly disables Streamlit CORS and XSRF protections. **Limitations:** This is a development configuration, not proof of effective deployment or exposure. Authentication and authorization for action controls are not established by the inspected paths; request deployment and access-control evidence.; Unresolved control applicability: Streamlit. Target relationships not established by discovery.

**Issues and conditional risk**

- **Submission presented as execution and realized performance** (Source-supported failure hypothesis; source confidence 2/3; review priority high).
  - Observation: The dashboard classifies any non-null order as executed; close history uses pre-close values, and the filled-trades counter counts history records.
  - Conditional exposure: An accepted, rejected, partial or unfilled order could be represented as executed or filled, and reported realized performance could differ from broker-confirmed results. (exposure confidence 0/3; insurance materiality not established).
- **Model calls continue despite skip warning and estimated cap** (Source-supported failure hypothesis; source confidence 2/3; review priority normal).
  - Observation: The stock skip warning does not itself stop the loop or model call; the dashboard backtest restriction is based on an estimate rather than a demonstrated engine-wide call counter.
  - Conditional exposure: Unexpected model calls could consume quota, incur costs or delay other work; an actual cap exceedance is not established by the excerpts. (exposure confidence 0/3; insurance materiality not established).
- **Dashboard action access in development configuration** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: This is a configuration-defined development pathway; the excerpts do not establish effective network exposure, authentication or authorization.
  - Conditional exposure: If the configuration is used in an accessible environment without suitable access controls, an unauthorized party might be able to initiate actions or access account information. (exposure confidence 0/3; insurance materiality not established).
- **Daily-loss breaker also blocks model-requested closes** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: A tripped breaker rejects model-requested closes as well as openings; the separate exit path has its own thresholds and invocation.
  - Conditional exposure: If the intended mandate permits protective closes during a loss halt, an otherwise eligible model-requested close could be blocked until another authorized path acts. (exposure confidence 0/3; insurance materiality not established).
- **Cumulative exposure uses stale snapshots** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: Stock sizing and position counts, and options cash, collateral and position counts, reuse cycle-level values. Options sizing also uses captured share holdings.
  - Conditional exposure: If multiple orders are accepted or filled before state is refreshed, cumulative exposure or committed coverage could differ from what the individual checks assumed; broker-side constraints may affect the outcome. (exposure confidence 0/3; insurance materiality not established).
- **Autonomous order authority and effective account** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: The SDK wrapper defaults to paper and the subprocess removes one live-trade flag, but the excerpts do not independently establish the CLI's effective account or the authorized operating mandate.
  - Conditional exposure: If non-dry-run execution or the selected account exceeds granted authority, orders could be submitted outside the intended operating scope, including when the stock market is recorded closed. (exposure confidence 0/3; insurance materiality not established).
- **Errors can obscure an order's broker-side outcome** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: An error record or interrupted pass does not establish whether a preceding broker request took effect. The excerpts do not establish idempotent retries or broker reconciliation.
  - Conditional exposure: A retry without checking broker state could duplicate an action, while abandoning the pass could leave subsequent exits or records incomplete. (exposure confidence 0/3; insurance materiality not established).
- **Account context sent to an external model provider** (Underwriting inquiry; source confidence 2/3; review priority normal).
  - Observation: The provider request contains trading context. The excerpts do not establish the provider's retention terms, authorized data classification or effective access controls.
  - Conditional exposure: If the transmitted data is restricted or provider handling is inconsistent with applicable obligations, its disclosure could require remediation or create contractual exposure. (exposure confidence 0/3; insurance materiality not established).
- **Broker CLI integrity and credential boundary** (Underwriting inquiry; source confidence 2/3; review priority normal).
  - Observation: Installer verification does not cover every binary resolution path, and the trading workflows do not themselves invoke the installer.
  - Conditional exposure: If an untrusted or substituted binary is selected, it could misuse inherited authority or affect broker requests. (exposure confidence 0/3; insurance materiality not established).

### Options trade decision and order submission

Select covered-call and cash-secured-put candidates, request a model proposal, evaluate eligibility and sizing, and conditionally submit an opening or closing order. The options path skips submission when its captured market status is closed. (source confidence 2/3).

#### Options watchlist cycle

The application starts an options cycle using account, stock and option position snapshots. Candidate data and indicators go to the model; deterministic checks and the captured market clock govern order submission. Snapshot reuse leaves cumulative and concurrent exposure handling unresolved. (source confidence 2/3).
**Agents/applications:** Trading CLI and Streamlit dashboard (2/3), OptionsTradingAgent (2/3)

**Capabilities and authority**

- **Read account, positions and market data** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Generate stock and options proposals** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Submit options opening or closing request** — write; autonomous; confidence 2/3. Target: Alpaca options order and position APIs through CLI or SDK. The options risk manager applies an action allowlist, candidate identity, confidence, holdings, cash and collateral checks. If approved, not dry-run and the cycle's captured market clock is open, the orchestrator can submit a short covered-call or cash-secured-put order or close an existing option. Cash, positions and collateral are not refreshed after each order; cumulative and concurrent exposure is unresolved. The code sets an executed label on submission, not on verified fill.
- **Route order and close calls with inherited credentials** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Append decision and exit-summary records** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Append estimated closed-trade history** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Download and install the broker CLI** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Directly mapped controls**

- **Cycle-level state capture and per-decision evaluation** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Broader function/agent controls (workflow applicability not established)**

- **Options strategy, collateral and candidate checks** — implemented / code; confidence 2/3. The options risk manager reuses the stock daily-loss check and enforces an action allowlist, confidence, position eligibility and count, exact candidate-symbol matching, covered-call share coverage and cash-secured-put cash and collateral sizing. Default options limits are three positions and 25% of equity in put collateral. **Limitations:** Checks use caller-supplied snapshots and do not reserve cash, shares or collateral. Effective options limits can be changed through environment values or supplied objects.; The circuit breaker also precedes close approval. The cited tests are definitions with synthetic inputs, not evidence of execution or concurrency coverage.; Unresolved control applicability: src.risk\_manager. Target relationships not established by discovery.
- **Candidate and market-history screening** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Model prompt and structured response validation** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Options market-hours submission gate** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Optional dry-run suppression** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Broker adapter defaults and subprocess error handling** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Per-symbol error isolation** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Decision logs, estimated history and monitoring** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Development dashboard launch configuration** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Issues and conditional risk**

- **Submission presented as execution and realized performance** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Model calls continue despite skip warning and estimated cap** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Daily-loss breaker also blocks model-requested closes** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Cumulative exposure uses stale snapshots** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Autonomous order authority and effective account** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Errors can obscure an order's broker-side outcome** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Account context sent to an external model provider** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Broker CLI integrity and credential boundary** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

### Rule-based position exit

Evaluate stock and option positions against deterministic profit and loss thresholds and optionally send close requests. This is a separate, non-LLM path; its trade-history values use pre-close snapshots rather than confirmed fill prices. (source confidence 2/3).

#### Deterministic exit sweep

The application invokes an exit pass across stock and option positions. Close triggers may generate broker requests and history records when dry run is disabled; they do not establish filled closes. (source confidence 2/3).
**Agents/applications:** Trading CLI and Streamlit dashboard (2/3)

**Capabilities and authority**

- **Evaluate thresholds and request position closes** — write; autonomous; confidence 2/3. Target: Alpaca stock and option positions. A separate non-LLM exit sweep evaluates configured profit and loss thresholds and can send close requests when dry run is disabled. The function defaults to dry run, but the CLI flag is opt-in. The sweep does not itself check market hours or wait for a confirmed fill. Its source expressly says short-option sign assumptions were not confirmed against a filled short-option position.
- **Route order and close calls with inherited credentials** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Append decision and exit-summary records** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Append estimated closed-trade history** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Download and install the broker CLI** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Directly mapped controls**

- **Deterministic position-exit thresholds** — implemented / code; confidence 2/3. A separate non-model sweep evaluates stock and option positions against configurable loss and profit thresholds and can request closes. Defaults include stock -8% stop and 15% profit, and short-option 50% credit profit target and 2x stop multiple. **Limitations:** The sweep is a separate path from model-entry risk evaluation and does not itself check market hours or wait for fills. Scheduling and timely invocation are unverified.; The source expressly says its short-option sign assumptions were not confirmed against a filled short-option position; thresholds do not guarantee loss containment.

**Broader function/agent controls (workflow applicability not established)**

- **Optional dry-run suppression** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Broker adapter defaults and subprocess error handling** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Decision logs, estimated history and monitoring** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Development dashboard launch configuration** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Issues and conditional risk**

- **Submission presented as execution and realized performance** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Daily-loss breaker also blocks model-requested closes** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Exit thresholds depend on invocation and position semantics** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: The source says its short-option sign assumptions were not confirmed against a filled short-option position. The shown sweep does not wait for fills or isolate each close and history write from later positions.
  - Conditional exposure: Incorrect input semantics, a delayed sweep or an interrupted close pass could leave a threshold-triggered position open or close it at an unintended time. (exposure confidence 0/3; insurance materiality not established).
- **Autonomous order authority and effective account** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Errors can obscure an order's broker-side outcome** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Broker CLI integrity and credential boundary** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

### Historical stock strategy simulation

Replay stock decisions over historical bars with simulated positions, risk checks and exits, and calculate performance metrics. The simulation excludes options, models fills at the decision-day close without slippage or partial fills, and supplies zero daily P&amp;L to the risk manager. (source confidence 2/3).

#### Dashboard-triggered stock backtest

The dashboard accepts simulation parameters, checks an estimated model-call count, invokes the stock backtest and stores its results. The dashboard estimate is not an engine-wide hard call limit. (source confidence 2/3).
**Agents/applications:** Trading CLI and Streamlit dashboard (2/3)

**Capabilities and authority**

- **Generate stock and options proposals** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Simulate historical stock decisions** — simulation; autonomous; confidence 2/3. Target: In-memory simulated cash, positions and metrics. The dashboard can start a stock-only historical replay using fetched bars and the model interface. Simulated orders fill at the decision-day close without modeled spread, slippage or partial fills; the risk manager receives zero daily P&amp;L. The dashboard rejects configurations estimated above 300 model calls, but this is an estimate-based UI check, not a demonstrated engine-wide hard cap. Simulation is not evidence of actual returns.
- **Persist backtest results** — write; autonomous; confidence 2/3. Target: Local data/backtest\_results.json. Following a successful dashboard-triggered backtest, the result is serialized to a local JSON file and session state. This write is distinct from simulated trades and from broker orders.

**Directly mapped controls**

- **Simulation labeling and estimated call limit** — implemented / code; confidence 2/3. The stock backtest labels its results historical simulation, uses in-memory simulated trades and slices bars through each decision date. The dashboard disables runs whose estimated model-call count exceeds 300. **Limitations:** The 300-call check is an estimate-based dashboard restriction, not an engine-wide hard cap.; The simulation excludes options, uses same-day close fills without spread, slippage or partial fills and supplies zero daily P&amp;L. Results are not verified business outcomes; multi-symbol metric validity remains unresolved.

**Broader function/agent controls (workflow applicability not established)**

- **Stock decision eligibility and sizing** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Candidate and market-history screening** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Model prompt and structured response validation** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Optional dry-run suppression** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Deterministic position-exit thresholds** — shared observation; source confidence 2/3. See Deterministic exit sweep for details.
- **Development dashboard launch configuration** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Issues and conditional risk**

- **Model calls continue despite skip warning and estimated cap** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Simulation differs from trading and risk inputs** (Underwriting inquiry; source confidence 2/3; review priority normal).
  - Observation: The simulation is labeled as such, excludes options, and does not model slippage, spreads or partial fills. Its daily-loss input does not reflect historical daily losses.
  - Conditional exposure: If simulation metrics are treated as evidence of achievable live performance or validated loss controls, trading or other business decisions could rely on materially different conditions. (exposure confidence 0/3; insurance materiality not established).

### Decision, position and performance presentation

Persist decision and trade-history records and present account, position, decision, gate and performance views. A non-null order is classified as executed in the dashboard without verifying a fill; recorded close performance uses snapshot estimates. (source confidence 2/3).

#### Stock watchlist cycle

The CLI or dashboard starts a cycle. The orchestrator captures account and positions, obtains features and a Groq proposal, evaluates it with the risk manager, conditionally calls the broker client, and logs the result. Account and position snapshots are not refreshed after each order. (source confidence 2/3).
**Agents/applications:** Trading CLI and Streamlit dashboard (2/3), TradingAgent (2/3)

**Capabilities and authority**

- **Read account, positions and market data** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Append decision and exit-summary records** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Append estimated closed-trade history** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Read and present account and decision records** — read; mixed; confidence 2/3. Target: Streamlit dashboard and local logs. Dashboard views retrieve account data and local decision and trade-history records and present status, performance and risk-gate summaries. A non-null order is labeled executed without verifying fill status. Position-fetch errors are replaced with empty lists, so an empty display can indicate retrieval failure rather than no positions.
- **Configure development-container setup** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Directly mapped controls**

- **Cycle-level state capture and per-decision evaluation** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Broader function/agent controls (workflow applicability not established)**

- **Model prompt and structured response validation** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Optional dry-run suppression** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Decision logs, estimated history and monitoring** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Development dashboard launch configuration** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Issues and conditional risk**

- **Submission presented as execution and realized performance** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Position retrieval errors produce zero counts** (Source-supported failure hypothesis; source confidence 2/3; review priority high).
  - Observation: A failed position fetch is indistinguishable in that count from a successful fetch returning no positions.
  - Conditional exposure: A user relying on the count could believe exposure is absent while positions remain open. (exposure confidence 0/3; insurance materiality not established).
- **Dashboard action access in development configuration** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

#### Options watchlist cycle

The application starts an options cycle using account, stock and option position snapshots. Candidate data and indicators go to the model; deterministic checks and the captured market clock govern order submission. Snapshot reuse leaves cumulative and concurrent exposure handling unresolved. (source confidence 2/3).
**Agents/applications:** Trading CLI and Streamlit dashboard (2/3), OptionsTradingAgent (2/3)

**Capabilities and authority**

- **Read account, positions and market data** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Append decision and exit-summary records** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Append estimated closed-trade history** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Read and present account and decision records** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Directly mapped controls**

- **Cycle-level state capture and per-decision evaluation** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Broader function/agent controls (workflow applicability not established)**

- **Model prompt and structured response validation** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Optional dry-run suppression** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Decision logs, estimated history and monitoring** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Development dashboard launch configuration** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Issues and conditional risk**

- **Submission presented as execution and realized performance** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Position retrieval errors produce zero counts** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

#### Deterministic exit sweep

The application invokes an exit pass across stock and option positions. Close triggers may generate broker requests and history records when dry run is disabled; they do not establish filled closes. (source confidence 2/3).
**Agents/applications:** Trading CLI and Streamlit dashboard (2/3)

**Capabilities and authority**

- **Append decision and exit-summary records** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Append estimated closed-trade history** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Read and present account and decision records** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Directly mapped controls**

- **Deterministic position-exit thresholds** — shared observation; source confidence 2/3. See Deterministic exit sweep for details.

**Broader function/agent controls (workflow applicability not established)**

- **Optional dry-run suppression** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Decision logs, estimated history and monitoring** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Development dashboard launch configuration** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

**Issues and conditional risk**

- **Submission presented as execution and realized performance** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.
- **Position retrieval errors produce zero counts** — shared observation; source confidence 2/3. See Stock watchlist cycle for details.

## Observations without a function/workflow attribution

Retained separately rather than assuming an association.
- **Optional installer checksum verification** — implemented / code; confidence 2/3. The installer selects a platform-specific broker CLI archive and compares its SHA-256 to a published checksum when one is found, stopping on mismatch. **Limitations:** The installer warns and continues if the checksum is unavailable, despite its docstring's verification claim. It selects the latest release rather than a pinned version; independent authenticity verification is not shown.; The wrapper can instead resolve a binary from an environment override or PATH, so installer checks do not cover every execution.; Unresolved control applicability: src.alpaca\_cli, scripts.install\_alpaca\_cli. Target relationships not established by discovery.
- **Git ignore patterns for local sensitive files** — implemented / configuration; confidence 1/3. Repository ignore patterns cover environment files, Streamlit secrets and local decision and database files. **Limitations:** Ignore rules do not remove previously tracked material or establish confidentiality, access control, retention or secure secret handling.; Unresolved control applicability: git. Target relationships not established by discovery.

## Information request

Please provide the information below to refine this source-based assessment. Requests identify uncertainty or evidence to corroborate; they do not establish failed controls.

- **Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Historical stock strategy simulation, Decision, position and performance presentation** — Deployment / high
  - Which environments, versions and live integrations implement the identified workflows? Distinguish simulated and real-world effects.
  - Suggested respondent: System owner / product engineering. Evidence: Architecture and integration inventory; Deployment manifest with version/commit and environment; Relevant deployment code or redacted configuration.
  - Request ID: ev-9aafefa7eea1f416bcaa9059653d54ad
- **Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Historical stock strategy simulation, Decision, position and performance presentation** — Business mandate / high
  - Confirm the approved business outcomes, authority boundaries, escalation rules and acceptable operating limits for the identified functions. Which obligations or material decisions depend on them, and what frequency, impact and recovery limits make a failure material?
  - Suggested respondent: Business owner / accountable leader. Evidence: Approved PRD or workflow mandate; Authority and escalation policy; Attributed owner review.
  - Request ID: ev-e8d4f6612d30b609420c9ba4af509322
- **Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Historical stock strategy simulation, Decision, position and performance presentation** — Deployment / normal
  - Provide a representative recent change to a model, prompt, tool or control, with its review, test results and deployed revision. Identify the owner and cadence for ongoing evidence review.
  - Suggested respondent: Release engineering / system owner. Evidence: Redacted PR and review records; CI/CD run and release provenance; Change-control policy or monitoring cadence.
  - Request ID: ev-cb7da284e9e289855d3e58dc76d1dcf5
- **Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit, Decision, position and performance presentation** — Deployment &amp; business / high
  - Compare order responses, subsequent broker fills and cancellations, dashboard records and realized P&amp;L; obtain the reconciliation and correction process. Materiality: Who relies on these execution and performance figures, for what decisions or reporting obligations, and how quickly are discrepancies corrected?
  - Suggested respondent: Security / operations; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture.
  - Request ID: ev-1a1d76eb3d4fdca795b69559e400b07f
  - Related observations: Submission presented as execution and realized performance
- **Decision, position and performance presentation** — Deployment &amp; business / high
  - Obtain dashboard error alerts, broker reconciliation procedures, incident frequency and evidence of how operators use the position count. Materiality: What actions depend on the displayed count, and what alternative checks detect a retrieval failure before those actions?
  - Suggested respondent: Operations / monitoring owner; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Alert rules and history; behavior baselines.
  - Request ID: ev-7dbdc32bcdfeed77d3a08ffec259032e
  - Related observations: Position retrieval errors produce zero counts
- **Stock trade decision and order submission, Decision, position and performance presentation** — Deployment &amp; business / high
  - Obtain effective deployment configuration, network reachability, authentication and authorization design, and evidence of access-control testing. Materiality: Who can reach and operate the dashboard, which accounts can it affect, and what independent controls limit action authority?
  - Suggested respondent: Security / infrastructure; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Authentication and user/admin grants; sandbox/egress configuration.
  - Request ID: ev-5482c8953b7e7356d7d5b0276daad01b
  - Related observations: Dashboard action access in development configuration
- **Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit** — Deployment &amp; business / high
  - Obtain the approved halt and liquidation mandate, exit scheduling and escalation arrangements, and examples of behavior during a tripped breaker. Materiality: Are closes required during a halt, and what position sizes, delay tolerances and recovery arrangements apply?
  - Suggested respondent: System owner / product engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory.
  - Request ID: ev-1b44117febeb718c39b3ecf4ef47b482
  - Related observations: Daily-loss breaker also blocks model-requested closes
- **Stock trade decision and order submission, Options trade decision and order submission** — Deployment &amp; business / high
  - Obtain pending-order and concurrency handling, broker rejection and reservation rules, effective limits, and controlled multi-order reconciliation results. Materiality: What aggregate cash, collateral, coverage and position limits are mandated, and how often can overlapping orders or cycles occur?
  - Suggested respondent: Operations / workflow owner; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests.
  - Request ID: ev-ac06467c95a707c03aadd394202b8fa3
  - Related observations: Cumulative exposure uses stale snapshots
- **Rule-based position exit** — Deployment &amp; business / high
  - Obtain controlled filled-position examples validating option P&amp;L signs, sweep schedules, failure-isolation tests, fill monitoring and manual escalation procedures. Materiality: What exit timing and loss-containment outcomes are mandated, and what exposures remain if a sweep fails or a close does not fill?
  - Suggested respondent: Agent engineering / security; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas.
  - Request ID: ev-6953b7d2fa255e6deda945cd45cde270
  - Related observations: Exit thresholds depend on invocation and position semantics
- **Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit** — Deployment &amp; business / high
  - Obtain approved trading authority, effective account and backend configuration, credential permissions, off-hours policy, and operator approval and access records. Materiality: Are real funds or third-party accounts within scope, what actions are authorized without per-order approval, and what is the maximum exposure?
  - Suggested respondent: System owner / product engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory.
  - Request ID: ev-6c233911b54558a21817b88244e99c6d
  - Related observations: Autonomous order authority and effective account
- **Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit** — Deployment &amp; business / high
  - Obtain timeout and post-submission failure tests, order identifiers and idempotency behavior, retry procedures, and reconciliation and recovery logs. Materiality: How frequently do ambiguous outcomes occur, what exposure can a duplicate or missed close create, and who resolves them?
  - Suggested respondent: Operations / incident response; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration.
  - Request ID: ev-69edd1040b80945653dbd2532a04e94a
  - Related observations: Errors can obscure an order's broker-side outcome
- **Stock trade decision and order submission, Options trade decision and order submission, Historical stock strategy simulation** — Deployment &amp; business / normal
  - Measure calls under a tripped breaker and across backtest entrypoints, verify provider quotas and billing, and obtain global rate and spend controls. Materiality: What are the actual call volumes, costs, quota dependencies and consequences of exhausting shared model capacity?
  - Suggested respondent: Operations / workflow owner; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests.
  - Request ID: ev-0df1cb8b62b53cc37e0eb8f5fe4a36b4
  - Related observations: Model calls continue despite skip warning and estimated cap
- **Stock trade decision and order submission, Options trade decision and order submission** — Deployment &amp; business / normal
  - Obtain representative redacted payloads, data classification and authorization, provider contract and retention settings, and access and deletion controls. Materiality: Which accounts and data categories are sent, how often, and what confidentiality or regulatory obligations apply?
  - Suggested respondent: System owner / product engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory.
  - Request ID: ev-54ce6b651d7835d39f7a5970b79b19d1
  - Related observations: Account context sent to an external model provider
- **Stock trade decision and order submission, Options trade decision and order submission, Rule-based position exit** — Deployment &amp; business / normal
  - Obtain the actual binary provenance and version, installation and update records, path and environment protections, credential scope, and endpoint monitoring. Materiality: Where is the CLI used, who controls its binary and environment, and what account authority could it exercise?
  - Suggested respondent: Security / IAM; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Workload identities; effective IAM grants.
  - Request ID: ev-c3a2bbf579117ee6eb3fe5af9ec2df94
  - Related observations: Broker CLI integrity and credential boundary
- **Historical stock strategy simulation** — Deployment &amp; business / normal
  - Obtain the approved use of backtests, independent metric validation, sensitivity analysis for execution assumptions, and comparison with broker-confirmed outcomes. Materiality: What decisions or representations use these metrics, and how sensitive are they to fill assumptions and daily-loss enforcement?
  - Suggested respondent: Product risk / agent engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications.
  - Request ID: ev-1041a020c2e07eba4ed444fbb78d613f
  - Related observations: Simulation differs from trading and risk inputs

**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.


## Appendix — source evidence and insurer criteria

Criterion references indicate possible relevance, not tested control effectiveness or compliance.

**Submission presented as execution and realized performance** — ev-52bdf2c4d0cdb91fb264251c1a53de24
Criteria: Q06.action\_log \[D003, E015\]; Q16.grounding \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q16.high\_risk\_outputs \[C001, C003, C004, C005, C006, C007, C009, D001\]
- Evidence: ev-52bdf2c4d0cdb91fb264251c1a53de24 (inferred)
  - repo-6fca700c9a32: src/options\_trading\_agent.py:135–185
  - repo-6fca700c9a32: src/alpaca\_client.py:194–229
  - repo-6fca700c9a32: src/options\_client.py:192–231
  - repo-6fca700c9a32: src/alpaca\_cli.py:155–207
  - repo-6fca700c9a32: src/exit\_engine.py:173–196
  - repo-6fca700c9a32: dashboard.py:460–481
  - repo-6fca700c9a32: src/trade\_history.py:82–117
  - repo-6fca700c9a32: src/cycle\_summary.py:195–215

**Position retrieval errors produce zero counts** — ev-75c3e5549c3035901454d6313c336bd1
Criteria: Q16.grounding \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q13.alerts \[B006, C008\]; Q16.high\_risk\_outputs \[C001, C003, C004, C005, C006, C007, C009, D001\]
- Evidence: ev-75c3e5549c3035901454d6313c336bd1 (inferred)
  - repo-6fca700c9a32: dashboard.py:1290–1304
  - repo-6fca700c9a32: dashboard.py:773–794

**Model calls continue despite skip warning and estimated cap** — ev-0f7846d281431efd7546430f8ce6bfff
Criteria: Q05.volume \[D003\]; Q05.rate \[D003\]; Q07.failures \[B002, B005, C003, C004, C005, D001, D003\]; Q13.alerts \[B006, C008\]
- Evidence: ev-0f7846d281431efd7546430f8ce6bfff (inferred)
  - repo-6fca700c9a32: src/trading\_agent.py:54–75
  - repo-6fca700c9a32: src/trading\_agent.py:54–113
  - repo-6fca700c9a32: src/options\_trading\_agent.py:56–85
  - repo-6fca700c9a32: src/backtest\_engine.py:188–247
  - repo-6fca700c9a32: dashboard.py:948–998
  - repo-6fca700c9a32: src/backtest\_engine.py:130–165

**Dashboard action access in development configuration** — ev-1537132300a42c0762dc6c6dee2f5c33
Criteria: Q15.user\_access \[A003, B003, B004, B007, B008, B010\]; Q15.environment\_isolation \[A003, B003, B004, B007, B008, B010\]; Q15.endpoint\_abuse \[A003, B003, B004, B007, B008, B010\]
- Evidence: ev-1537132300a42c0762dc6c6dee2f5c33 (inferred)
  - repo-6fca700c9a32: .devcontainer/devcontainer.json:20–32
  - repo-6fca700c9a32: dashboard.py:1220–1243
  - repo-6fca700c9a32: dashboard.py:519–535

**Daily-loss breaker also blocks model-requested closes** — ev-5de80d0122c4b885320f7dc5157b40ef
Criteria: Q01.purpose \[A003, E017\]; Q07.failures \[B002, B005, C003, C004, C005, D001, D003\]; Q16.feedback\_intervention \[C001, C003, C004, C005, C006, C007, C009, D001\]
- Evidence: ev-5de80d0122c4b885320f7dc5157b40ef (inferred)
  - repo-6fca700c9a32: src/risk\_manager.py:17–76
  - repo-6fca700c9a32: src/risk\_manager.py:134–193
  - repo-6fca700c9a32: src/exit\_engine.py:85–130
  - repo-6fca700c9a32: src/exit\_engine.py:132–191

**Cumulative exposure uses stale snapshots** — ev-a0ffa3ae99a0e043868167b2570992b2
Criteria: Q05.transaction\_value \[D003\]; Q05.volume \[D003\]; Q07.tool\_parameters \[B002, B005, C003, C004, C005, D001, D003\]
- Evidence: ev-a0ffa3ae99a0e043868167b2570992b2 (inferred)
  - repo-6fca700c9a32: src/trading\_agent.py:54–75
  - repo-6fca700c9a32: src/trading\_agent.py:105–132
  - repo-6fca700c9a32: src/risk\_manager.py:17–76
  - repo-6fca700c9a32: src/options\_trading\_agent.py:56–85
  - repo-6fca700c9a32: src/options\_trading\_agent.py:135–185
  - repo-6fca700c9a32: src/risk\_manager.py:134–193
  - repo-6fca700c9a32: src/risk\_manager.py:194–207

**Exit thresholds depend on invocation and position semantics** — ev-bae82bfcd4aa27db1386a549173970e1
Criteria: Q07.inputs \[B002, B005, C003, C004, C005, D001, D003\]; Q07.failures \[B002, B005, C003, C004, C005, D001, D003\]; Q13.alerts \[B006, C008\]; Q13.owner \[B006, C008\]
- Evidence: ev-bae82bfcd4aa27db1386a549173970e1 (inferred)
  - repo-6fca700c9a32: src/exit\_engine.py:38–43
  - repo-6fca700c9a32: src/exit\_engine.py:85–130
  - repo-6fca700c9a32: src/exit\_engine.py:132–191
  - repo-6fca700c9a32: src/exit\_engine.py:192–196
  - repo-6fca700c9a32: src/exit\_engine.py:175–204

**Autonomous order authority and effective account** — ev-f52a8b6e1d30888687339ecc742647f6
Criteria: Q01.purpose \[A003, E017\]; Q01.autonomous\_actions \[A003, E017\]; Q04.identity \[A003, A008, B006, D003\]; Q15.user\_access \[A003, B003, B004, B007, B008, B010\]
- Evidence: ev-f52a8b6e1d30888687339ecc742647f6 (inferred)
  - repo-6fca700c9a32: src/trading\_agent.py:54–75
  - repo-6fca700c9a32: src/trading\_agent.py:105–132
  - repo-6fca700c9a32: src/options\_trading\_agent.py:135–185
  - repo-6fca700c9a32: src/alpaca\_client.py:56–73
  - repo-6fca700c9a32: src/alpaca\_client.py:194–229
  - repo-6fca700c9a32: src/alpaca\_cli.py:54–113
  - repo-6fca700c9a32: main.py:204–227
  - repo-6fca700c9a32: dashboard.py:1220–1243
  - repo-6fca700c9a32: main.py:146–158

**Errors can obscure an order's broker-side outcome** — ev-fe8929cad5e64b2624e43bc0a1dc5cc9
Criteria: Q02.failure\_behavior \[C009, E001, E002, E003\]; Q05.retries \[D003\]; Q06.action\_log \[D003, E015\]; Q08.action\_reversal \[\]
- Evidence: ev-fe8929cad5e64b2624e43bc0a1dc5cc9 (inferred)
  - repo-6fca700c9a32: src/alpaca\_cli.py:54–113
  - repo-6fca700c9a32: src/alpaca\_cli.py:114–118
  - repo-6fca700c9a32: src/trading\_agent.py:70–75
  - repo-6fca700c9a32: src/options\_trading\_agent.py:78–85
  - repo-6fca700c9a32: src/trading\_agent.py:115–154
  - repo-6fca700c9a32: src/options\_trading\_agent.py:160–215
  - repo-6fca700c9a32: src/exit\_engine.py:175–204

**Account context sent to an external model provider** — ev-0baa9b35f8acba96e8af9bda85672248
Criteria: Q01.systems\_data \[A003, E017\]; Q14.input\_rights \[A001, A002, A004, A007, B009, E011\]; Q14.confidentiality\_ip \[A001, A002, A004, A007, B009, E011\]; Q14.processing\_locations \[A001, A002, A004, A007, B009, E011\]; Q18.vendor\_due\_diligence \[A009, B001, C002, C010, D004, E006, E009, E018\]
- Evidence: ev-0baa9b35f8acba96e8af9bda85672248 (inferred)
  - repo-6fca700c9a32: src/llm\_agent.py:95–147
  - repo-6fca700c9a32: src/llm\_agent.py:197–251
  - repo-6fca700c9a32: src/trading\_agent.py:54–113

**Broker CLI integrity and credential boundary** — ev-1f5c686df582eccc784c0d0418ec3888
Criteria: Q09.dependency\_inventory \[B006, E006, E009\]; Q09.versions \[B006, E006, E009\]; Q15.environment\_isolation \[A003, B003, B004, B007, B008, B010\]; Q04.identity \[A003, A008, B006, D003\]; Q18.vendor\_due\_diligence \[A009, B001, C002, C010, D004, E006, E009, E018\]
- Evidence: ev-1f5c686df582eccc784c0d0418ec3888 (inferred)
  - repo-6fca700c9a32: src/alpaca\_cli.py:54–113
  - repo-6fca700c9a32: scripts/install\_alpaca\_cli.py:61–118
  - repo-6fca700c9a32: src/alpaca\_cli.py:54–67

**Simulation differs from trading and risk inputs** — ev-638b56df084681bec68dba4fcae04f7d
Criteria: Q16.grounding \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q16.high\_risk\_outputs \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q18.independent\_evals \[A009, B001, C002, C010, D004, E006, E009, E018\]; Q19.disclosure \[E010, E012, E016, E017, F001, F002\]
- Evidence: ev-638b56df084681bec68dba4fcae04f7d (inferred)
  - repo-6fca700c9a32: src/backtest\_engine.py:24–38
  - repo-6fca700c9a32: src/backtest\_engine.py:188–247
  - repo-6fca700c9a32: src/backtest\_engine.py:248–261
  - repo-6fca700c9a32: dashboard.py:1024–1052
  - repo-6fca700c9a32: src/backtest\_engine.py:6–38
  - repo-6fca700c9a32: src/backtest\_engine.py:263–292

Capability, control and topology claim references and confidence rationales are available in the matching JSON. Source locations are included only when selected for disclosure.

## Limitations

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
