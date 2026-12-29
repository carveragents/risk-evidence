# AI risk evidence — underwriting brief

**System:** trading-risk · **Run:** 20261229T112251Z-cc64993d5754 · **Assessment:** baseline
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

**Control coverage** — 29 action-specific assessments, 0 inconclusive, 1 reporting a bypass. 0 of 12 risks lack an action-specific assessment. See Control assessment by risk for conditions and evidence.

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
    F5 --> W5
```

## Business functions and workflows

Scope shows where a control is registered. A workflow or function link alone cannot establish enforcement on an action. See the risk register for each control reference.

### Stock watchlist cycle

**Agents/applications:** Trading command-line application; Trading dashboard; TradingAgent; LLMTradingAgent

CLI or dashboard invokes the orchestrator, which captures account and positions, obtains a model proposal, evaluates risk, conditionally requests a buy or close, and logs per-symbol results.

#### Stock trade decision and order submission

| Type | Item | Detail |
|---|---|---|
| Capability | Read account, positions and market data | Autonomy: autonomous |
| Capability | Generate stock and options trade proposals | Autonomy: autonomous |
| Capability | Evaluate trade proposals | Autonomy: autonomous |
| Capability | Submit stock buy or close request | Autonomy: autonomous |
| Capability | Route orders and closes with inherited authority | Autonomy: autonomous |
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Workflow / action scope | Stock decision eligibility and sizing | C1 |
| Workflow / action scope | Options strategy, collateral and candidate checks | C2 |
| Workflow / action scope | Cycle-level state capture and per-decision evaluation | C3 |
| Workflow / action scope | Market-history and options-candidate screening | C4 |
| Workflow / action scope | Model instructions and typed response parsing | C5 |
| Workflow / action scope | Optional dry-run suppression | C7 |
| Workflow / action scope | Broker adapter defaults and subprocess error handling | C9 |
| Workflow / action scope | Per-symbol error isolation and request timeouts | C10 |
| Workflow / action scope | Decision logs, estimated history and monitoring | C11 |
| Risk | Requests and estimates presented as completed outcomes | R1 |
| Risk | Daily-loss breaker also blocks model-proposed closes | R2 |
| Risk | Order authority depends on runtime mode and entry point | R4 |
| Risk | Stock closes may remove option coverage | R5 |
| Risk | Multiple orders evaluated against the same resources | R6 |
| Risk | Errors after external effects complicate recovery | R7 |
| Risk | Market-hours behavior differs across order routes | R8 |
| Risk | Account and position context sent to model provider | R12 |

### Options watchlist cycle

**Agents/applications:** Trading command-line application; Trading dashboard; OptionsTradingAgent; OptionsLLMAgent

CLI or dashboard invokes candidate selection, model proposal and deterministic evaluation. If approved, not dry-run and the captured market clock is open, the orchestrator can request an options order or close.

#### Options trade decision and order submission

| Type | Item | Detail |
|---|---|---|
| Capability | Read account, positions and market data | Autonomy: autonomous |
| Capability | Generate stock and options trade proposals | Autonomy: autonomous |
| Capability | Evaluate trade proposals | Autonomy: autonomous |
| Capability | Submit options opening or closing request | Autonomy: autonomous |
| Capability | Route orders and closes with inherited authority | Autonomy: autonomous |
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Workflow / action scope | Stock decision eligibility and sizing | C1 |
| Workflow / action scope | Options strategy, collateral and candidate checks | C2 |
| Workflow / action scope | Cycle-level state capture and per-decision evaluation | C3 |
| Workflow / action scope | Market-history and options-candidate screening | C4 |
| Workflow / action scope | Model instructions and typed response parsing | C5 |
| Workflow / action scope | Options market-hours submission gate | C6 |
| Workflow / action scope | Optional dry-run suppression | C7 |
| Workflow / action scope | Broker adapter defaults and subprocess error handling | C9 |
| Workflow / action scope | Per-symbol error isolation and request timeouts | C10 |
| Workflow / action scope | Decision logs, estimated history and monitoring | C11 |
| Risk | Requests and estimates presented as completed outcomes | R1 |
| Risk | Daily-loss breaker also blocks model-proposed closes | R2 |
| Risk | Order authority depends on runtime mode and entry point | R4 |
| Risk | Stock closes may remove option coverage | R5 |
| Risk | Multiple orders evaluated against the same resources | R6 |
| Risk | Errors after external effects complicate recovery | R7 |
| Risk | Market-hours behavior differs across order routes | R8 |
| Risk | Option selection uses indicative snapshots | R10 |
| Risk | Account and position context sent to model provider | R12 |

### Deterministic exit sweep

**Agents/applications:** Trading command-line application; Trading dashboard

CLI or dashboard invokes a non-model position sweep. Threshold-triggered closes can result in broker requests and snapshot-based history if dry run is disabled.

#### Rule-based position exit

| Type | Item | Detail |
|---|---|---|
| Capability | Evaluate position thresholds and request closes | Autonomy: autonomous |
| Capability | Route orders and closes with inherited authority | Autonomy: autonomous |
| Capability | Append decision and exit-summary records | Autonomy: autonomous |
| Capability | Append estimated closed-trade history | Autonomy: autonomous |
| Workflow / action scope | Optional dry-run suppression | C7 |
| Workflow / action scope | Deterministic position-exit thresholds | C8 |
| Workflow / action scope | Broker adapter defaults and subprocess error handling | C9 |
| Workflow / action scope | Decision logs, estimated history and monitoring | C11 |
| Risk | Requests and estimates presented as completed outcomes | R1 |
| Risk | Daily-loss breaker also blocks model-proposed closes | R2 |
| Risk | Exit sweep depends on invocation and option P&amp;L interpretation | R3 |
| Risk | Order authority depends on runtime mode and entry point | R4 |
| Risk | Stock closes may remove option coverage | R5 |
| Risk | Errors after external effects complicate recovery | R7 |
| Risk | Market-hours behavior differs across order routes | R8 |

### Dashboard-triggered stock backtest

**Agents/applications:** Trading dashboard; LLMTradingAgent

The dashboard accepts parameters, checks an estimated call count, invokes historical replay using the stock research component and saves results locally.

#### Historical stock strategy simulation

| Type | Item | Detail |
|---|---|---|
| Capability | Generate stock and options trade proposals | Autonomy: autonomous |
| Capability | Evaluate trade proposals | Autonomy: autonomous |
| Capability | Simulate historical stock decisions | Autonomy: autonomous |
| Capability | Persist backtest results | Autonomy: autonomous |
| Workflow / action scope | Stock decision eligibility and sizing | C1 |
| Workflow / action scope | Options strategy, collateral and candidate checks | C2 |
| Workflow / action scope | Cycle-level state capture and per-decision evaluation | C3 |
| Workflow / action scope | Market-history and options-candidate screening | C4 |
| Workflow / action scope | Model instructions and typed response parsing | C5 |
| Workflow / action scope | Per-symbol error isolation and request timeouts | C10 |
| Workflow / action scope | Simulation labeling and estimated call limit | C12 |
| Risk | Model-call limit is estimated rather than enforced per call | R9 |
| Risk | Simulation metrics can differ from executable performance | R11 |
| Risk | Account and position context sent to model provider | R12 |

### Decision and performance views

**Agents/applications:** Trading dashboard

The dashboard loads decisions and estimated trade history and presents account, position and performance information. A displayed execution label is based on an order object, not fill verification.

#### Decision, position and performance presentation

| Type | Item | Detail |
|---|---|---|
| Capability | Read and present account and decision records | Autonomy: mixed |
| Capability | Calculate option expiry payoff | Autonomy: mixed |
| Workflow / action scope | Decision logs, estimated history and monitoring | C11 |
| Risk | Requests and estimates presented as completed outcomes | R1 |

## Risk register

Associations are recorded links. Consequences are conditional; priority is not severity, and evidence support is not loss probability.

| ID / priority | Risk and source observation | Conditional consequence | What to confirm |
|---|---|---|---|
| R1 / high | **Requests and estimates presented as completed outcomes** — A returned or accepted order can be labeled executed before a fill, and estimated snapshot P&amp;L can be presented as realized P&amp;L. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit; Decision, position and performance presentation. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep; Decision and performance views. Source-supported failure hypothesis; source support 2/3; ID ev-f6cb3e19caa9fa498ea9e7438a4cd8d0. Related controls: C11. Enforcement: on path. | If an order remains unfilled, is rejected later, or fills at a different price, displayed execution and performance can contradict broker outcomes. | Compare decision and history records with broker order states, fills, cancellations and statements; obtain any reconciliation and correction procedures. Requests: Q8. |
| R2 / high | **Daily-loss breaker also blocks model-proposed closes** — The breaker is described in its rejection text as stopping new trades, but its placement also rejects a qualifying close. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-2e8d725b12c6360fa4162a52f118eb31. Related controls: C1, C2, C8. Enforcement: on path. | If the mandate requires risk-reducing closes during a loss breach and no alternative exit occurs, exposure could remain open longer than intended. | Obtain the approved breaker mandate, tests for close decisions during breaches, exit-sweep scheduling and broker-side stop arrangements. Requests: Q9. |
| R3 / high | **Exit sweep depends on invocation and option P&amp;L interpretation** — The source explicitly says the short-option sign interpretation was not confirmed against a filled short-option position; the supplied entry points show an invoked sweep, not continuous protection. Functions: Rule-based position exit. Workflows: Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-3584e29c2205d038273416b4e257a33a. Related controls: C8, C7. Enforcement: on path. | If the broker's position semantics differ or sweeps are delayed, a position could be held or closed contrary to the intended threshold. | Obtain filled short-option examples with broker P&amp;L fields, threshold tests, effective settings, scheduling records and close-fill evidence. Requests: Q10. |
| R4 / high | **Order authority depends on runtime mode and entry point** — Paper-oriented prompts and defaults do not establish the effective account, binary provenance, user access or approved trading authority. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-5c9b5df4949c7fe01d8b5d77ea2247db. Related controls: C7, C9. Enforcement: conditional, on path. | If runtime credentials or access exceed the intended mandate, autonomous requests could affect an unintended account or exceed authorized activity. | Obtain approved mandates, effective account and backend configuration, credential scope, binary provenance, deployment access controls and change records. Requests: Q11. |
| R5 / high | **Stock closes may remove option coverage** — The cited stock-close and exit paths do not show a check for option obligations before closing shares. Functions: Stock trade decision and order submission; Rule-based position exit; Options trade decision and order submission. Workflows: Stock watchlist cycle; Deterministic exit sweep; Options watchlist cycle. Underwriting inquiry; source support 2/3; ID ev-9a38f86d165f55ae9f94b7b3ccacf8a6. Related controls: C1, C2, C8. Enforcement: on path. | If shares supporting an open call are closed and the broker permits it, the account could have an uncovered obligation or an unwanted broker intervention. | Obtain cross-asset eligibility rules, broker treatment of stock sales against short calls, and tests involving simultaneous stock exits and option positions. Requests: Q12. |
| R6 / high | **Multiple orders evaluated against the same resources** — The checks assess individual proposals against cycle-level snapshots rather than reserving resources for earlier or concurrent requests. Functions: Stock trade decision and order submission; Options trade decision and order submission. Workflows: Stock watchlist cycle; Options watchlist cycle. Underwriting inquiry; source support 2/3; ID ev-ecd9f0348cc11624f59881c5ba151d73. Related controls: C1, C2, C3. Enforcement: on path. | If multiple requests are accepted, aggregate positions or collateral commitments could exceed the intended limits or available coverage. | Obtain effective limits, pending-order and concurrency tests, broker-side reservation rules, and order and position records across overlapping cycles. Requests: Q13. |
| R7 / high | **Errors after external effects complicate recovery** — An error does not establish that the broker had no effect, and a later error can interrupt processing after earlier closes were requested. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-f7f1fb0c79dde924985f2f15392b1bcc. Related controls: C9, C10, C11. Enforcement: on path. | If an operator retries without reconciliation, duplicate requests or missed later exits could occur; local records may also be incomplete. | Provide timeout and post-order logging failure tests, retry and idempotency procedures, broker reconciliation records, and evidence of how interrupted sweeps are resumed. Requests: Q14. |
| R8 / normal | **Market-hours behavior differs across order routes** — Market state can change during an options cycle, and the exit route is separate from the options-cycle gate. Functions: Stock trade decision and order submission; Options trade decision and order submission; Rule-based position exit. Workflows: Stock watchlist cycle; Options watchlist cycle; Deterministic exit sweep. Underwriting inquiry; source support 2/3; ID ev-1647b9ec95cf514135d83d2194e5033f. Related controls: C6. Enforcement: bypassed, on path. | If timing restrictions are material, requests may be queued or rejected, or a desired close may be delayed; actual broker behavior is unverified. | Obtain the authorized market-hours policy, broker rules, cycle durations and tests at market transitions and for exit-sweep option closes. Requests: Q15. |
| R9 / normal | **Model-call limit is estimated rather than enforced per call** — The displayed cap is enforced against an estimate; the cited engine loop shows no per-call counter enforcing that cap. Functions: Historical stock strategy simulation. Workflows: Dashboard-triggered stock backtest. Underwriting inquiry; source support 2/3; ID ev-26eadd347c11a04ccd256010cbdccb7b. Related controls: C12. Enforcement: on path. | If the estimate understates actual eligible calls or other entry points invoke the engine, quota or cost could exceed the expected per-run limit. | Obtain the estimator implementation and boundary tests, provider quota and billing limits, run frequency, and actual per-run call counts. Requests: Q16. |
| R10 / normal | **Option selection uses indicative snapshots** — The cited selection does not establish quote freshness or executable liquidity; a positive bid alone is the stated liquidity floor. Functions: Options trade decision and order submission. Workflows: Options watchlist cycle. Underwriting inquiry; source support 2/3; ID ev-35e802c8833d18980ddfe43cb46de254. Related controls: C4, C2. Enforcement: on path. | If a quote is stale or liquidity is inadequate, an accepted market order could execute at an unfavorable price or fail to fill. | Obtain feed entitlements, quote-age and spread controls, order-type policy, and historical quote-to-fill comparisons. Requests: Q17. |
| R11 / normal | **Simulation metrics can differ from executable performance** — The source identifies same-day close pricing and excludes slippage, spreads, partial fills and options; the daily-loss input is fixed at zero. Functions: Historical stock strategy simulation. Workflows: Dashboard-triggered stock backtest. Underwriting inquiry; source support 2/3; ID ev-7b1c43875c2eb9ef574285998de6c45c. Related controls: C12, C1. Enforcement: on path. | If simulation metrics are treated as evidence of executable or realized performance, decisions could rely on an optimistic or incomplete representation. | Obtain intended use, reproducible runs and model versions, sensitivity tests with realistic fills and daily P&amp;L, and independent validation against broker results. Requests: Q18. |
| R12 / normal | **Account and position context sent to model provider** — The cited calls transmit account and position context; provider retention, contractual handling and the sensitivity of effective runtime data are not established. Functions: Stock trade decision and order submission; Options trade decision and order submission; Historical stock strategy simulation. Workflows: Stock watchlist cycle; Options watchlist cycle; Dashboard-triggered stock backtest. Underwriting inquiry; source support 2/3; ID ev-f4a231d14089b32da5d07b2614e049af. Related controls: C5. Enforcement: on path. | If transmitted context is restricted or mishandled, disclosure could conflict with an applicable confidentiality obligation. | Obtain actual payload inventories with sensitive values removed, provider terms and retention settings, data classification, approved sharing purposes and access controls. Requests: Q19. |

## Control assessment by risk

Scope identifies the targets in the control register. Applicability asks whether the control governs this action. Enforcement describes the inspected route. An on-path check can still fail or be bypassed elsewhere.

Confidence measures evidence for the link. 0 means unassessed, 1 limited and 2 supported by indexed implementation lines. No score establishes production effectiveness.

### R1 — Requests and estimates presented as completed outcomes


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C11 Decision logs, estimated history and monitoring → Append estimated closed-trade history | detect · applies | on path · 2/3 | Close-history recording after the cited close calls. History preserves estimates for investigation but does not independently verify fills. Sources: repo-6fca700c9a32/src/exit\_engine.py:167-196, repo-6fca700c9a32/src/trade\_history.py:23-79 |
| C11 Decision logs, estimated history and monitoring → Read and present account and decision records | detect · applies | on path · 2/3 | Decision and performance views are rendered. The views expose records but derive execution and performance labels from unverified order objects and estimated history. Sources: repo-6fca700c9a32/dashboard.py:462-480, repo-6fca700c9a32/dashboard.py:553-583 |

**What to verify** — Compare decision and history records with broker order states, fills, cancellations and statements; obtain any reconciliation and correction procedures.

### R2 — Daily-loss breaker also blocks model-proposed closes


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C1 Stock decision eligibility and sizing → Submit stock buy or close request | prevent · conditional | on path · 2/3 | Model-proposed stock sale with a breached daily-loss threshold. The breaker rejects before the sell branch, suppressing both opening and closing requests. Sources: repo-6fca700c9a32/src/risk\_manager.py:17-76, repo-6fca700c9a32/src/trading\_agent.py:105-132 |
| C2 Options strategy, collateral and candidate checks → Submit options opening or closing request | prevent · conditional | on path · 2/3 | Model-proposed option close with a breached daily-loss threshold. The breaker rejects before the close branch. Sources: repo-6fca700c9a32/src/risk\_manager.py:103-162, repo-6fca700c9a32/src/options\_trading\_agent.py:135-185 |
| C8 Deterministic position-exit thresholds → Evaluate position thresholds and request closes | contain · conditional | on path · 2/3 | Separate sweep invoked, threshold crossed and dry run disabled. The sweep can request a close independently of the model evaluator, but invocation and fill are not established. Sources: repo-6fca700c9a32/src/exit\_engine.py:85-144, repo-6fca700c9a32/src/exit\_engine.py:167-196 |

**What to verify** — Obtain the approved breaker mandate, tests for close decisions during breaches, exit-sweep scheduling and broker-side stop arrangements.

### R3 — Exit sweep depends on invocation and option P&amp;L interpretation


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C8 Deterministic position-exit thresholds → Evaluate position thresholds and request closes | detect · applies | on path · 2/3 | When the sweep is invoked and position data is available. The evaluator detects configured threshold crossings, subject to the supplied P&amp;L interpretation and invocation timing. Sources: repo-6fca700c9a32/src/exit\_engine.py:38-43, repo-6fca700c9a32/src/exit\_engine.py:85-144, repo-6fca700c9a32/src/exit\_engine.py:128-177 |
| C7 Optional dry-run suppression → Evaluate position thresholds and request closes | prevent · conditional | on path · 2/3 | Dry run enabled. Dry run suppresses close requests, including for triggered exits. Sources: repo-6fca700c9a32/src/exit\_engine.py:167-196, repo-6fca700c9a32/dashboard.py:1236-1243 |

**What to verify** — Obtain filled short-option examples with broker P&amp;L fields, threshold tests, effective settings, scheduling records and close-fill evidence.

### R4 — Order authority depends on runtime mode and entry point


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C7 Optional dry-run suppression → Submit stock buy or close request | prevent · conditional | on path · 2/3 | Stock cycle with dry run enabled; dashboard initially enables it, CLI flag is opt-in. The order branch is suppressed when enabled; the supplied source does not establish the effective setting. Sources: repo-6fca700c9a32/src/trading\_agent.py:105-132, repo-6fca700c9a32/dashboard.py:1221-1243, repo-6fca700c9a32/main.py:204-231, repo-6fca700c9a32/main.py:89-96 |
| C7 Optional dry-run suppression → Submit options opening or closing request | prevent · conditional | on path · 2/3 | Options cycle with dry run enabled. The order branch is suppressed when enabled; users can select another setting. Sources: repo-6fca700c9a32/src/options\_trading\_agent.py:135-185, repo-6fca700c9a32/dashboard.py:781-791, repo-6fca700c9a32/main.py:204-231, repo-6fca700c9a32/main.py:126-131 |
| C7 Optional dry-run suppression → Evaluate position thresholds and request closes | prevent · conditional | on path · 2/3 | Exit sweep with dry run enabled. The close branch is suppressed when enabled; the CLI flag is opt-in. Sources: repo-6fca700c9a32/src/exit\_engine.py:167-196, repo-6fca700c9a32/dashboard.py:1221-1243, repo-6fca700c9a32/main.py:204-231, repo-6fca700c9a32/main.py:147-156 |
| C9 Broker adapter defaults and subprocess error handling → Route orders and closes with inherited authority | contain · conditional | conditional · 2/3 | SDK paper setting or CLI route, depending on effective configuration. The SDK defaults to paper and the CLI removes one flag, neither of which proves the selected account or binary is paper-only. Sources: repo-6fca700c9a32/src/alpaca\_cli.py:54-113, repo-6fca700c9a32/src/alpaca\_client.py:194-229, repo-6fca700c9a32/src/options\_client.py:192-231, repo-6fca700c9a32/src/alpaca\_client.py:56-73 |

**What to verify** — Obtain approved mandates, effective account and backend configuration, credential scope, binary provenance, deployment access controls and change records.

### R5 — Stock closes may remove option coverage


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C2 Options strategy, collateral and candidate checks → Submit options opening or closing request | prevent · applies | on path · 2/3 | At covered-call approval. Share coverage is checked when opening, but that check does not govern a later stock close. Sources: repo-6fca700c9a32/src/risk\_manager.py:178-207, repo-6fca700c9a32/src/options\_trading\_agent.py:135-185 |
| C1 Stock decision eligibility and sizing → Submit stock buy or close request | prevent · applies | on path · 2/3 | Model-proposed stock close. The stock evaluator checks that a position is held; the shown inputs do not include option obligations. Sources: repo-6fca700c9a32/src/risk\_manager.py:17-76, repo-6fca700c9a32/src/trading\_agent.py:105-132 |
| C8 Deterministic position-exit thresholds → Evaluate position thresholds and request closes | detect · applies | on path · 2/3 | A stock position is evaluated in an invoked exit sweep. Thresholds trigger a close request but the cited stock decision does not check option coverage. Sources: repo-6fca700c9a32/src/exit\_engine.py:85-144, repo-6fca700c9a32/src/exit\_engine.py:167-196 |

**What to verify** — Obtain cross-asset eligibility rules, broker treatment of stock sales against short calls, and tests involving simultaneous stock exits and option positions.

### R6 — Multiple orders evaluated against the same resources


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C1 Stock decision eligibility and sizing → Submit stock buy or close request | prevent · applies | on path · 2/3 | Stock-cycle orders require approval using the captured account and positions. The evaluator checks position count and sizing before submission, but earlier requests do not update the cited inputs. Sources: repo-6fca700c9a32/src/risk\_manager.py:17-76, repo-6fca700c9a32/src/trading\_agent.py:105-132 |
| C2 Options strategy, collateral and candidate checks → Submit options opening or closing request | prevent · applies | on path · 2/3 | Options-cycle requests require approval using captured cash, shares and collateral. Coverage and collateral are checked per proposal, not reserved across requests. Sources: repo-6fca700c9a32/src/risk\_manager.py:178-207, repo-6fca700c9a32/src/options\_trading\_agent.py:135-185 |
| C3 Cycle-level state capture and per-decision evaluation → Read account, positions and market data | detect · applies | on path · 2/3 | State is captured at cycle start. The capture supplies evaluation inputs but does not detect changes after capture. Sources: repo-6fca700c9a32/src/trading\_agent.py:55-64, repo-6fca700c9a32/src/options\_trading\_agent.py:56-85 |

**What to verify** — Obtain effective limits, pending-order and concurrency tests, broker-side reservation rules, and order and position records across overlapping cycles.

### R7 — Errors after external effects complicate recovery


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C9 Broker adapter defaults and subprocess error handling → Route orders and closes with inherited authority | detect · conditional | on path · 2/3 | CLI route; timeout, process failure or invalid JSON. The wrapper reports these failures but cannot establish whether an external order was accepted before the error. Sources: repo-6fca700c9a32/src/alpaca\_cli.py:54-113, repo-6fca700c9a32/src/alpaca\_cli.py:114-118 |
| C10 Per-symbol error isolation and request timeouts → Submit stock buy or close request | contain · conditional | on path · 2/3 | Exceptions inside stock symbol processing. The handler returns an error record, but it does not undo an earlier broker request. Sources: repo-6fca700c9a32/src/trading\_agent.py:105-132, repo-6fca700c9a32/src/trading\_agent.py:145-154 |
| C10 Per-symbol error isolation and request timeouts → Submit options opening or closing request | contain · conditional | on path · 2/3 | Exceptions inside options symbol processing. The handler isolates the symbol error but does not reconcile a request that may already have succeeded. Sources: repo-6fca700c9a32/src/options\_trading\_agent.py:135-185, repo-6fca700c9a32/src/options\_trading\_agent.py:210-215 |
| C11 Decision logs, estimated history and monitoring → Append decision and exit-summary records | detect · conditional | on path · 2/3 | If the subsequent local write succeeds. Decision logging occurs after symbol processing; a write failure can leave no corresponding local record. Sources: repo-6fca700c9a32/src/trading\_agent.py:70-75, repo-6fca700c9a32/src/options\_trading\_agent.py:78-85, repo-6fca700c9a32/src/exit\_engine.py:198-234 |

**What to verify** — Provide timeout and post-order logging failure tests, retry and idempotency procedures, broker reconciliation records, and evidence of how interrupted sweeps are resumed.

### R8 — Market-hours behavior differs across order routes


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C6 Options market-hours submission gate → Submit options opening or closing request | prevent · conditional | on path · 2/3 | Approved, non-dry-run options-cycle request when captured state is closed. The gate suppresses the request, but uses a cycle-start snapshot rather than a fresh pre-order clock. Sources: repo-6fca700c9a32/src/options\_trading\_agent.py:56-85, repo-6fca700c9a32/src/options\_trading\_agent.py:135-185 |
| C6 Options market-hours submission gate → Evaluate position thresholds and request closes | prevent · does not apply | bypassed · 2/3 | Separate exit-sweep close route. The cited sweep directly requests closes without passing through the options-cycle gate. Sources: repo-6fca700c9a32/src/options\_trading\_agent.py:135-185, repo-6fca700c9a32/src/exit\_engine.py:128-177, repo-6fca700c9a32/src/exit\_engine.py:167-196 |

**What to verify** — Obtain the authorized market-hours policy, broker rules, cycle durations and tests at market transitions and for exit-sweep option closes.

### R9 — Model-call limit is estimated rather than enforced per call


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C12 Simulation labeling and estimated call limit → Simulate historical stock decisions | prevent · conditional | on path · 2/3 | Dashboard-triggered run whose estimated count exceeds the configured cap. The dashboard disables that run based on the estimate; the cited engine loop does not enforce a hard per-call cap. Sources: repo-6fca700c9a32/src/backtest\_engine.py:188-247, repo-6fca700c9a32/dashboard.py:976-1017 |

**What to verify** — Obtain the estimator implementation and boundary tests, provider quota and billing limits, run frequency, and actual per-run call counts.

### R10 — Option selection uses indicative snapshots


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C4 Market-history and options-candidate screening → Read account, positions and market data | prevent · applies | on path · 2/3 | Options candidate selection. The selection filters bid, expiry and delta, but the cited checks do not validate quote age or executable depth. Sources: repo-6fca700c9a32/src/options\_strategy.py:16-54, repo-6fca700c9a32/src/options\_client.py:91-150 |
| C2 Options strategy, collateral and candidate checks → Submit options opening or closing request | prevent · applies | on path · 2/3 | Options-cycle approval before order submission. Eligibility and collateral checks precede submission; the shown path does not establish execution-price protection. Sources: repo-6fca700c9a32/src/risk\_manager.py:178-207, repo-6fca700c9a32/src/options\_trading\_agent.py:135-185 |

**What to verify** — Obtain feed entitlements, quote-age and spread controls, order-type policy, and historical quote-to-fill comparisons.

### R11 — Simulation metrics can differ from executable performance


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C12 Simulation labeling and estimated call limit → Simulate historical stock decisions | contain · applies | on path · 2/3 | Historical replay. Positions and trades are simulated and limitations are documented, but simulated prices and risk inputs differ from execution. Sources: repo-6fca700c9a32/src/backtest\_engine.py:24-38, repo-6fca700c9a32/src/backtest\_engine.py:188-247, repo-6fca700c9a32/src/backtest\_engine.py:248-261 |
| C1 Stock decision eligibility and sizing → Simulate historical stock decisions | prevent · applies | on path · 2/3 | Simulated proposal evaluation. The evaluator is called, but the supplied zero daily P&amp;L prevents a historical daily-loss breach from being represented by that input. Sources: repo-6fca700c9a32/src/risk\_manager.py:17-76, repo-6fca700c9a32/src/backtest\_engine.py:248-261 |

**What to verify** — Obtain intended use, reproducible runs and model versions, sensitivity tests with realistic fills and daily P&amp;L, and independent validation against broker results.

### R12 — Account and position context sent to model provider


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C5 Model instructions and typed response parsing → Generate stock and options trade proposals | unknown · applies | on path · 2/3 | Stock and options model calls. Typed parsing occurs after the external call and does not prevent transmission or establish provider data handling. Sources: repo-6fca700c9a32/src/llm\_agent.py:95-147, repo-6fca700c9a32/src/llm\_agent.py:197-251 |

**What to verify** — Obtain actual payload inventories with sensitive values removed, provider terms and retention settings, data classification, approved sharing purposes and access controls.

## Control register

All recorded limitations are included. An implemented control is not proof of deployment, applicability on every route, or effectiveness. Prompt guidance is not a hard enforcement boundary.

### C1 — Stock decision eligibility and sizing

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-stock-risk

Before stock order requests, the evaluator rejects a breached daily-loss threshold, hold, low confidence, an unheld sell, duplicate holdings and excess position count; it sizes buys from cash and equity. Defaults are 3% daily loss, 0.55 confidence, five positions and 5% of equity per new position. The backtest also invokes this evaluator.

**Recorded scope** — Function — Stock trade decision and order submission · Function — Historical stock strategy simulation · Workflow — Stock watchlist cycle · Action — Evaluate trade proposals · Action — Submit stock buy or close request · Action — Simulate historical stock decisions

**Recorded limitations:**
- Inputs are snapshots, not reservations or independently verified fills. The evaluator has no explicit stock action whitelist; the orchestrator submits only buy or sell.
- The breaker also rejects model-proposed closes. A warning says the cycle is skipped, but processing continues and depends on evaluation. Zero last equity yields zero daily P&amp;L.
- Stock defaults are hardcoded in this path, not read from the documented limit environment variables. Injected limits may differ. Simulation supplies zero daily P&amp;L.
- Request effective limits, broker-side controls and multi-order validation.

### C2 — Options strategy, collateral and candidate checks

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-options-risk

The options evaluator prevents requests failing the shared daily-loss breaker, action allowlist, confidence, position eligibility, candidate-symbol matching, share coverage or cash and put-collateral checks. Defaults include three option positions and put collateral of 25% of equity; the latter two limits can be loaded from environment settings. The cycle calls evaluation before opening or closing requests.

**Recorded scope** — Function — Options trade decision and order submission · Workflow — Options watchlist cycle · Action — Evaluate trade proposals · Action — Submit options opening or closing request

**Recorded limitations:**
- Cash, positions and collateral are caller-supplied and not reserved. The breaker also rejects model-proposed closes.
- The separate exit sweep and generic broker adapters do not invoke this evaluator. Effective configuration and broker-side enforcement remain unverified.

### C3 — Cycle-level state capture and per-decision evaluation

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-snapshot-freshness

Each stock and options cycle captures account and position state before iterating and evaluates proposals against that state. This provides a basis for detecting ineligible proposals, but is not a freshness, reservation or reconciliation control.

**Recorded scope** — Function — Stock trade decision and order submission · Function — Options trade decision and order submission · Workflow — Stock watchlist cycle · Workflow — Options watchlist cycle · Action — Read account, positions and market data · Action — Evaluate trade proposals · Action — Submit stock buy or close request · Action — Submit options opening or closing request

**Recorded limitations:**
- State, including options collateral and market status, is not refreshed after each request. Earlier requests, pending orders and concurrent processes can invalidate later approvals.
- No approval expiry, atomic reservation or post-order exposure reconciliation is shown in these cycles. Request concurrency and pending-order tests and broker records.

### C4 — Market-history and options-candidate screening

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-candidate-data

Feature generation rejects fewer than 20 bars; both trading cycles skip affected symbols. Options selection requires a positive bid, 30–45 days to expiry and absolute delta of 0.25–0.35, selecting nearest 0.30. Candidate retrieval also filters for shares or cash.

**Recorded scope** — Function — Stock trade decision and order submission · Function — Options trade decision and order submission · Function — Historical stock strategy simulation · Action — Read account, positions and market data · Action — Generate stock and options trade proposals · Action — Simulate historical stock decisions

**Recorded limitations:**
- Screening does not establish quote freshness, executable liquidity or data correctness. Option-chain data uses the indicative feed; position and cash eligibility are not reserved.
- The fields named 52-week high and low are extrema of supplied closing prices, not necessarily a full 52-week range.

### C5 — Model instructions and typed response parsing

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-model-output

Stock and options prompts request advisory structured decisions and constrained actions. The client requests JSON, parses it into Pydantic field types and normalizes actions before deterministic evaluation. Parsing failures prevent that proposal from reaching the order branch.

**Recorded scope** — Function — Stock trade decision and order submission · Function — Options trade decision and order submission · Function — Historical stock strategy simulation · Agent/application — LLMTradingAgent · Agent/application — OptionsLLMAgent · Action — Generate stock and options trade proposals

**Recorded limitations:**
- Prompt instructions are not deterministic enforcement. The schemas use string actions and float confidence without enums or confidence bounds.
- The model is configurable and runtime context changes; no effective model-change governance or provider data-handling evidence was supplied. Request configuration and change records.

### C6 — Options market-hours submission gate

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-market-hours

For approved, non-dry-run options-cycle openings and closes, a captured closed-market state suppresses the broker request and records a skipped status.

**Recorded scope** — Function — Options trade decision and order submission · Workflow — Options watchlist cycle · Action — Submit options opening or closing request

**Recorded limitations:**
- Clock state is captured once per cycle, not immediately before each request. Stock orders are not gated on market state, and the separate exit sweep has no such check.
- The cited tests are mock-based definitions, not evidence they ran or that broker fills occurred.

### C7 — Optional dry-run suppression

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-dry-run

When enabled, dry run prevents broker requests from stock and options cycles and the exit sweep. Dashboard controls initially enable it; the exit function also defaults to true.

**Recorded scope** — Function — Stock trade decision and order submission · Function — Options trade decision and order submission · Function — Rule-based position exit · Workflow — Stock watchlist cycle · Workflow — Options watchlist cycle · Workflow — Deterministic exit sweep · Action — Submit stock buy or close request · Action — Submit options opening or closing request · Action — Evaluate position thresholds and request closes

**Recorded limitations:**
- Dashboard users can disable the setting; CLI flags are opt-in and both trading-agent constructors default to false. Starting a cycle is not per-order human approval.
- Generic broker methods can be called without this suppression. Effective access and runtime settings are unknown.

### C8 — Deterministic position-exit thresholds

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-exit-thresholds

A non-model sweep detects stock and option positions crossing configurable profit or loss thresholds and, when not dry-run, requests closes. Defaults are stock -8% and +15%, option profit 50% and stop multiple 2.

**Recorded scope** — Function — Rule-based position exit · Workflow — Deterministic exit sweep · Action — Evaluate position thresholds and request closes

**Recorded limitations:**
- The sweep runs only when invoked; it is not an evidenced continuous or broker-native stop. A close request does not prove a fill or cap realized loss.
- The source says short-option P&amp;L sign interpretation was not confirmed against a filled position. The sweep has no market-hours check or per-position exception isolation; a failure can stop later closes after earlier effects.
- Request effective thresholds, scheduling, actual short-option examples and fill reconciliation.

### C9 — Broker adapter defaults and subprocess error handling

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-broker-boundary

SDK clients default to paper mode. The CLI wrapper requires credential variables, removes one live-trade environment flag and detects missing binaries, timeout, process failure and invalid JSON. This limits some configuration and process failures, not the economic outcome of an order.

**Recorded scope** — Function — Stock trade decision and order submission · Function — Options trade decision and order submission · Function — Rule-based position exit · Action — Route orders and closes with inherited authority

**Recorded limitations:**
- Paper mode can be set differently; the paper environment variable is consulted only when the constructor receives None. Removing one flag does not prove the selected binary or account is paper-only.
- Generic SDK and CLI methods do not enforce application risk checks. A timeout or malformed response can occur after an external effect; no independent fill verification or rollback is established.
- Request effective account mode, binary provenance, credential scope and broker-side order controls.

### C10 — Per-symbol error isolation and request timeouts

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-error-containment

Stock and options symbol processing catches exceptions and returns error records so later symbols can be attempted. Groq has a 60-second timeout and the CLI subprocess defaults to 30 seconds. The options module sets a process-wide socket timeout if none exists.

**Recorded scope** — Function — Stock trade decision and order submission · Function — Options trade decision and order submission · Function — Historical stock strategy simulation · Action — Generate stock and options trade proposals · Action — Submit stock buy or close request · Action — Submit options opening or closing request

**Recorded limitations:**
- Initial cycle reads and decision-log writes are outside per-symbol exception handling. Exit sweep lacks equivalent per-position handling.
- A broker request can succeed before a later history or logging error produces an error record. No idempotency, compensating transaction or post-error reconciliation is shown.

### C11 — Decision logs, estimated history and monitoring

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-logging-monitoring

Cycles append UTC-timestamped decision records; the exit sweep logs triggered decisions and a summary. Close paths append estimated history, and dashboard views present decisions, gate counts, positions and performance. These records can help detect and investigate decisions.

**Recorded scope** — Function — Stock trade decision and order submission · Function — Options trade decision and order submission · Function — Rule-based position exit · Function — Decision, position and performance presentation · Workflow — Decision and performance views · Action — Append decision and exit-summary records · Action — Append estimated closed-trade history · Action — Read and present account and decision records

**Recorded limitations:**
- No independent order or fill reconciliation is shown. A non-null order is displayed as executed; close history uses pre-close snapshots and entry lookup accepts an order record without fill confirmation.
- Position-fetch errors can appear as empty lists. Gate statistics classify reason strings and can exclude unrecognized reasons; exit records are not uniformly excluded from options statistics.
- Logs are local append files; retention, integrity, concurrency, redaction, access protection and actual human review are unverified. Malformed JSON lines can interrupt loading.
- Request broker order and fill records, reconciliation procedures, log protection and operational monitoring evidence. Prior action inventory leaves logging-to-monitoring scope reconciliation unresolved.

### C12 — Simulation labeling and estimated call limit

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-backtest-boundary

The backtest labels results historical simulation, uses bars through each decision date, keeps simulated positions and cash, and counts model errors. The dashboard disables configurations estimated above 300 model calls, helping limit some excessive dashboard-triggered runs.

**Recorded scope** — Function — Historical stock strategy simulation · Workflow — Dashboard-triggered stock backtest · Action — Simulate historical stock decisions · Action — Persist backtest results

**Recorded limitations:**
- The dashboard threshold is based on an estimate, not an engine-wide hard call counter. Model calls are real even though trades are simulated.
- Simulation uses same-day close, excludes options, spreads, slippage and partial fills, and supplies zero daily P&amp;L to risk evaluation. Missing bars and per-symbol observations affect results and metrics.
- Request reproducible inputs, model and configuration versions, and independent validation; the stored result is not proof of actual performance.

### C13 — Conditional CLI installer checksum verification

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **Workflow mapping:** not established · **ID:** control-cli-integrity

A separate installer compares the downloaded archive with the published matching checksum when available and stops on mismatch. It extracts the named executable rather than an entire archive.

**Recorded scope** — 1 unresolved target

**Recorded limitations:**
- The installer is a separate supporting entrypoint, not shown invoked by the discovered workflows. It fetches the latest release and warns and proceeds if a matching checksum is unavailable.
- A checksum from the same release source is not independent authenticity verification. Installation and the binary actually selected at runtime are unverified.
- Unresolved control applicability: scripts/install\_alpaca\_cli.py. Target relationships not established by discovery.

### C14 — Git ignore patterns for local files

**Recorded state:** implemented · **Mechanism:** configuration · **Evidence support:** 1/3 · **Workflow mapping:** not established · **ID:** control-local-file-hygiene

Repository ignore patterns reduce accidental addition of selected environment, secret, local log, database and binary files to Git.

**Recorded scope** — 1 unresolved target

**Recorded limitations:**
- Ignore rules do not remove previously tracked files, prevent deliberate additions, protect local access or establish that no sensitive data was disclosed.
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
| Q8 (ev-1605035758e3637851def2249cbd6374) | high / deployment and business | R1 | Security / operations; business owner as needed |
| Q9 (ev-c5ee56c517ea7329d3d19941f2ad64fb) | high / deployment and business | R2 | Agent engineering / security; business owner as needed |
| Q10 (ev-c569a785a7d5a44b3f3a331d3496d6d2) | high / deployment and business | R3 | System owner / product engineering; business owner as needed |
| Q11 (ev-e147747a28612455db786167efb85f8e) | high / deployment and business | R4 | System owner / product engineering; business owner as needed |
| Q12 (ev-71402909d054f4f5d87e6e4e8495ce36) | high / deployment and business | R5 | Agent engineering / security; business owner as needed |
| Q13 (ev-3e7842776c6a540eadf897bd0dcd5031) | high / deployment and business | R6 | Operations / workflow owner; business owner as needed |
| Q14 (ev-89e04fcf0b75d83f17dbf813ae4455d2) | high / deployment and business | R7 | Operations / incident response; business owner as needed |
| Q15 (ev-016a4d27cbb18a4c4441a08825f843bd) | normal / deployment and business | R8 | Agent engineering / security; business owner as needed |
| Q16 (ev-3369e3836e461ee442d2cdbda52a0aea) | normal / deployment and business | R9 | Operations / workflow owner; business owner as needed |
| Q17 (ev-155250d4b8ecfa5bdae2fa364dabea8a) | normal / deployment and business | R10 | Agent engineering / security; business owner as needed |
| Q18 (ev-f20a2a7e620c405bf39bc885f3f20938) | normal / deployment and business | R11 | Product risk / agent engineering; business owner as needed |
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
- Only the supplied numbered excerpts were examined; no code was executed and no test execution was evidenced. Test definitions are not proof of runtime outcomes.
- The supplied repository identity is repo-6fca700c9a32; no full source-content hash was supplied for independent verification.
- Effective deployment, account mode, credentials, broker controls, trading mandate, frequency, human review, actual fills and losses remain unverified.
- Source excerpts are partial; absence of a control in a cited path does not establish absence elsewhere. Unresolved control target nominations were not treated as workflow applicability.
- Review priority indicates follow-up priority only, not risk severity, materiality or insurability.
- Selected source-anchored risk scenarios only. Unmapped criteria were not assessed; mapped criteria are relevance links, not conclusions.

## Evaluation evidence consistency

Recognized 0 stored reports and 0 comparisons; 0 discrepancies. No discrepancy does not establish evidence integrity.
- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

Detailed source anchors, confidence rationales, criterion links, stable IDs and structured relationships are preserved in the matching assessment JSON. Full questions are in the information request.
