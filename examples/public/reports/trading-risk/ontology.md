# trading-risk ontology

Version 1 · draft at scan time · 65 concepts · 92 relationships

Arrows show containment from domain to business function to workflow. A standalone node has no direct parent shown here.

```mermaid
flowchart TD
    n0["Domain · Securities trading"]
    n1["Business Function · Position exit management"]
    n2["Business Function · Trade decision and order management"]
    n3["Business Function · Trading performance analysis"]
    n4["Workflow · Historical stock backtest"]
    n5["Workflow · Options trading cycle"]
    n6["Workflow · Position exit sweep"]
    n7["Workflow · Stock trading cycle"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n1 --> n6
    n2 --> n5
    n2 --> n7
    n3 --> n4
```

Source commit 312f490eaa0b1b6cf2ee902c7f36971618eb205a · [Full evidence and identifiers](ontology.json) · [Schema](ontology.schema.json)

## Review questions

### Ambiguities (9)

- The operator role is inferred from interactive interfaces; no specific identity, authority, or human approval role is established.
- A non-null order, an 'executed' label, or a close request does not establish a broker fill. Effective CLI account selection is unresolved.
- Position and collateral inputs are captured once per cycle, so the effect of later orders or concurrent activity on subsequent evaluations is unresolved.
- The short-option P&amp;L sign assumption is explicitly described as unconfirmed against a filled short-option position in repo-6fca700c9a32:src/exit\_engine.py lines 38–43.
- The option-position display infers a strategy from option type; it does not independently establish that an existing position is covered or cash secured.
- The optional MCP example is separate from the application workflows; whether application risk checks apply to actions through another client is not established.
- repo-6fca700c9a32:mcp\_config.example.json describes a separate optional Alpaca MCP client configuration; no source establishes that this application's workflows use that server or that its risk gates govern separate-client actions.
- repo-6fca700c9a32:src/alpaca\_cli.py removes one live-trading environment variable from CLI subprocesses, but the external CLI's effective account selection is not established.
- repo-6fca700c9a32:src/exit\_engine.py lines 39–43 explicitly leave short-option P&amp;L sign assumptions unconfirmed against a filled position.

### Contradictions (11)

- repo-6fca700c9a32:README.md lines 211–220 describes stock risk limits as environment-configurable; repo-6fca700c9a32:src/risk\_manager.py lines 17–22 and repo-6fca700c9a32:dashboard.py lines 1157–1172 show defaults and state that those environment variables are not read by the stock manager.
- repo-6fca700c9a32:README.md lines 5–10 claims no real money is ever at risk; repo-6fca700c9a32:src/alpaca\_client.py lines 57–73 permits an SDK paper flag of false, while the effective CLI account is not independently established.
- repo-6fca700c9a32:src/trade\_history.py lines 1–7 describes trade-history entries as actual closures; repo-6fca700c9a32:src/exit\_engine.py lines 181–201 records snapshot-based values after a close request without fill confirmation.
- repo-6fca700c9a32:src/backtest\_engine.py lines 1–5 describes the backtest as the exact live decision pipeline; repo-6fca700c9a32:src/backtest\_engine.py lines 192–270 simulates fills and supplies zero daily P&amp;L, whereas repo-6fca700c9a32:src/trading\_agent.py lines 55–68 obtains account daily P&amp;L.
- repo-6fca700c9a32:src/risk\_gates.py lines 147–150 states that exit-engine records are excluded from both gate statistics; its options selection at lines 151–159 does not exclude them.
- repo-6fca700c9a32:src/trading\_agent.py lines 65–72 and repo-6fca700c9a32:src/options\_trading\_agent.py lines 74–84 log that a tripped breaker skips the cycle, but both continue their loops; per-proposal evaluation applies the breaker.
- repo-6fca700c9a32:README.md lines 211–220 describes stock limits as environment-configurable; repo-6fca700c9a32:src/risk\_manager.py lines 17–22 and 33–34 use dataclass defaults, and repo-6fca700c9a32:dashboard.py lines 1157–1172 says the stock manager does not read those variables.
- repo-6fca700c9a32:README.md lines 5–10 claims no real money is ever at risk; repo-6fca700c9a32:src/alpaca\_client.py lines 56–73 permits an SDK paper flag of false. Effective execution mode is unverified.
- repo-6fca700c9a32:src/backtest\_engine.py lines 1–5 calls the backtest the exact live pipeline, but lines 225–251 use zero daily P&amp;L and lines 25–33 describe simulated fills and exclusions; repo-6fca700c9a32:src/trading\_agent.py lines 55–68 obtains account daily P&amp;L.
- repo-6fca700c9a32:src/risk\_gates.py lines 145–150 says exit-engine records are excluded from both gate statistics; lines 151–157 filter them from stock records but select options records by asset class alone.
- repo-6fca700c9a32:src/trade\_history.py lines 1–7 describes history as populated when a position actually closes; repo-6fca700c9a32:src/exit\_engine.py lines 177–201 records snapshot values after a close request without verifying a fill. repo-6fca700c9a32:dashboard.py lines 464–474 also labels a non-null order executed.

### Limitations (18)

- First-pass output contains concepts and review notes only; relationships and unmapped reference IDs are deferred.
- Static source inspection and the supplied semantic inventory do not establish execution, deployment, effective configuration, actual broker fills, production use, or human review.
- Test files define expectations; no test execution or passing results were supplied.
- The dashboard and CLI expose entry points rather than evidence of a deployed HTTP API. No endpoint completeness or deployment exposure is established.
- The dashboard's 300-call backtest check is based on an estimate and is applied in the UI; an equivalent engine-level hard cap is not established.
- Decision and trade logs are local JSONL records; source inspection does not establish completeness, retention, access control, or reconciliation to broker fills.
- Some catalog material, including full dashboard presentation renderers, installer details, and individual test files, was reviewed through the semantic inventory rather than exhaustively read from source. Additional concepts or discrepancies may remain.
- Available evidence does not establish an insurance business function or underwriting workflow in this repository.
- The inventory lacks a distinct exit-engine application, backtest-engine application, reporting action, option-chain retrieval action and payoff-result entity. Their absent navigation links were not invented.
- The fixed inventory has no event concepts. No event-trigger edges or unsupported fill or closed-position transitions are asserted.
- The options market-hours constraint is evidenced for the options-cycle close branch only; the exit sweep does not show the same check.
- repo-6fca700c9a32:src/trading\_agent.py lines 55–73 and repo-6fca700c9a32:src/options\_trading\_agent.py lines 57–85 capture account and position inputs once per cycle. Subsequent orders or concurrent activity can make those inputs stale.
- repo-6fca700c9a32:src/llm\_agent.py lines 46–50 and 150–156 use strings and floats for model fields without action enums or confidence bounds. Prompt instructions are not independent enforcement.
- repo-6fca700c9a32:dashboard.py lines 1289–1296 converts position-fetch exceptions into empty lists. Empty displays therefore do not establish an absence of positions.
- Test definitions and the stored backtest artifact do not establish test execution, broker fills or realized performance. No repository code was executed.
- Static inspection does not establish deployment, authorization, actual operating configuration, provider retention, human review or an approved business mandate.
- Further evidence is needed for effective broker account mode, access controls, actual fills and reconciliation, operational scheduling, concurrent state handling, and executed test results.
- The semantic inventory covers one repository. Detailed source inspection prioritized decisive implementation paths; unmapped files were not independently read in this pass.

### Hierarchy Gaps (6)

- alpaca\_mcp\_server — isolated integration
- calculate\_option\_expiry\_payoff — missing target or effect
- option\_order\_deferred\_market\_closed — isolated state
- paper\_only\_execution — isolated constraint
- risk\_gate\_statistics — missing action
- trading\_watchlist — isolated entity

Unmapped evidence references in the JSON file — 22.

## How the assessment uses these concepts

| Assessment node | Ontology concepts | Reason |
| --- | --- | --- |
| Stock trade decision and order submission | Trade decision and order management | TradingAgent lines 89–132 implement proposal evaluation and conditional stock order requests, a stock-specific instance of the broader candidate business function. |
| Options trade decision and order submission | Trade decision and order management | OptionsTradingAgent lines 117–185 implement proposal evaluation and conditional options order requests; the shared concept does not erase the distinct options responsibility. |
| Rule-based position exit | Position exit management | Exit engine lines 85–196 evaluate thresholds and conditionally request position closes. |
| Historical stock strategy simulation | Historical trading simulation | Backtest engine lines 188–261 simulate stock decisions, cash and positions rather than submitting broker orders. |
| Decision, position and performance presentation | Trading activity reporting, Trading recordkeeping | Logger and trade-history sources append local records; dashboard lines 553–583 present statistics derived from those records. |
| TradingAgent | Stock trading orchestrator | TradingAgent constructs or accepts the model and risk components and coordinates stock decisions and broker calls. |
| OptionsTradingAgent | Options trading orchestrator | OptionsTradingAgent coordinates candidates, model decisions, risk evaluation and conditional broker calls. |
| LLMTradingAgent | Stock research agent | LLMTradingAgent lines 95–147 send stock context to Groq and parse a recommendation. |
| OptionsLLMAgent | Options research agent | OptionsLLMAgent lines 197–251 sends option candidates and account context to Groq and parses a recommendation. |
| Trading command-line application | Trading command-line application | main.py defines command-line cycle and exit commands and their dry-run flags. |
| Trading dashboard | Trading dashboard | Dashboard sources show Streamlit controls, backtest invocation and navigation among position and decision views. |
| Stock watchlist cycle | Stock trading cycle | TradingAgent lines 55–132 show account capture, per-symbol proposals, risk evaluation and conditional stock requests. |
| Options watchlist cycle | Options trading cycle | OptionsTradingAgent sources show cycle snapshots, candidate-based proposals and conditional options requests. |
| Deterministic exit sweep | Position exit sweep | Exit engine lines 128–196 show a position sweep and optional close requests. |
| Dashboard-triggered stock backtest | Historical stock backtest | Dashboard invokes the backtest and the engine replays stock decisions using simulated positions and cash. |
| Decision and performance views | Unmatched | Dashboard sources establish a distinct record and performance viewing workflow, but the supplied candidate vocabulary has no matching WORKFLOW concept; its reporting capability is not a workflow concept. |

## Domain

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Securities trading | Stock and options trading, position management, and historical simulation. | implemented | main.py:190-232 |

## Business Function

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Position exit management | Evaluate positions against exit thresholds and conditionally request closure. | implemented | src/exit\_engine.py:143-201 |
| Trade decision and order management | Generate and evaluate trade proposals and conditionally submit orders. | implemented | src/options\_trading\_agent.py:100-189, src/trading\_agent.py:83-134 |
| Trading performance analysis | Present recorded trading activity and historical simulation results. | implemented | dashboard.py:559-593, src/backtest\_engine.py:273-292 |

## Workflow

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Historical stock backtest | Replay stock decisions over historical bars with simulated positions and fills. | conflicting | src/backtest\_engine.py:1-5, src/backtest\_engine.py:192-270, src/trading\_agent.py:55-68 |
| Options trading cycle | Analyze underlying securities and option candidates, evaluate a proposal, and conditionally submit an order. | implemented | src/options\_trading\_agent.py:100-215, src/options\_trading\_agent.py:57-88 |
| Position exit sweep | Check current positions against deterministic exit rules and optionally request closes. | implemented | src/exit\_engine.py:143-236 |
| Stock trading cycle | Snapshot the account, analyze each watchlist symbol, evaluate a proposal, and conditionally submit an order. | implemented | src/trading\_agent.py:83-154, src/trading\_agent.py:55-76 |

## Agent

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Options research agent | Model-backed participant proposing options actions from candidates and account context. | implemented | src/llm\_agent.py:206-251 |
| Stock research agent | Model-backed participant proposing stock actions from market and account context. | implemented | src/llm\_agent.py:106-147 |

## Application

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Options trading orchestrator | Application component coordinating options candidates, model proposals, risk checks, and orders. | implemented | src/options\_trading\_agent.py:41-88 |
| Stock trading orchestrator | Application component coordinating stock data, model proposals, risk checks, and orders. | implemented | src/trading\_agent.py:42-76 |
| Trading command-line application | Command-line entry point for account status, trading cycles, and exit sweeps. | implemented | main.py:190-232 |
| Trading dashboard | Streamlit application for initiating cycles and viewing trading records and analysis. | implemented | dashboard.py:1265-1327 |

## Actor

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Trading operator | Person using the dashboard or command line to initiate available operations. | inferred | dashboard.py:1222-1243 |

## Capability

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Historical trading simulation | Simulate stock positions and fills over historical decision points without submitting orders. | implemented | src/backtest\_engine.py:178-292 |
| Market context analysis | Retrieve market data and derive features for trading decisions. | implemented | src/indicators.py:52-87, src/trading\_agent.py:83-99 |
| Option payoff modeling | Calculate modeled expiry payoff, breakeven, and maximum loss for supported strategies. | implemented | src/payoff.py:23-79 |
| Order submission | Submit stock or options orders and request position closures through a broker interface. | implemented | src/alpaca\_client.py:197-229, src/options\_client.py:195-231 |
| Position exit evaluation | Evaluate position P&amp;L against stock and options exit thresholds without an LLM call. | implemented | src/exit\_engine.py:89-140 |
| Trade proposal generation | Request structured model recommendations with reasoning and a risk note. | implemented | src/llm\_agent.py:206-251, src/llm\_agent.py:106-147 |
| Trade risk evaluation | Apply deterministic eligibility, exposure, confidence, and sizing checks to proposals. | implemented | src/risk\_manager.py:126-207, src/risk\_manager.py:38-81 |
| Trading activity reporting | Display account, positions, decisions, gate statistics, and performance derived from supplied records. | implemented | dashboard.py:1303-1327 |
| Trading recordkeeping | Persist decision and snapshot-based trade-history records locally. | implemented | src/logger.py:19-23, src/trade\_history.py:41-77 |

## Sub Capability

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Option candidate selection | Select eligible option contracts from chain data using expiry, delta, bid, and collateral inputs. | implemented | src/options\_client.py:136-158, src/options\_strategy.py:32-52 |
| Risk gate statistics | Classify logged reasons and aggregate gate statistics. | conflicting | src/risk\_gates.py:147-150, src/risk\_gates.py:151-159 |

## Action

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Calculate indicator snapshot | Derive technical indicators from supplied price bars. | implemented | src/indicators.py:52-87 |
| Calculate option expiry payoff | Calculate modeled option strategy P&amp;L across underlying prices. | implemented | src/payoff.py:82-123 |
| Evaluate position exit | Compare a position's unrealized P&amp;L percentage with exit thresholds. | implemented | src/exit\_engine.py:89-140 |
| Evaluate trade proposal | Return a deterministic approval or rejection and an allowed quantity for a proposal. | implemented | src/risk\_manager.py:126-207, src/risk\_manager.py:38-81 |
| Generate trade proposal | Send decision context to a model provider and parse the returned recommendation. | implemented | src/llm\_agent.py:114-147, src/llm\_agent.py:216-251 |
| Record trade history | Append a trade-history record using caller-supplied close and P&amp;L values. | implemented | src/trade\_history.py:41-77 |
| Record trading decision | Append a timestamped decision record to the local decision log. | implemented | src/logger.py:19-23 |
| Request position close | Send a broker request to close a stock or option position. | implemented | src/exit\_engine.py:177-186, src/options\_trading\_agent.py:174-189 |
| Retrieve market and account data | Request broker account, position, market-clock, and market-data snapshots. | implemented | src/alpaca\_client.py:78-148, src/alpaca\_client.py:171-191 |
| Select option candidate | Choose a qualifying contract from an option chain. | implemented | src/options\_strategy.py:32-52 |
| Simulate stock trade | Update simulated stock holdings and cash at a historical decision price. | implemented | src/backtest\_engine.py:210-270 |
| Submit option opening order | Request a sell-to-open options order after approval when the market is open and dry run is disabled. | implemented | src/options\_trading\_agent.py:156-173 |
| Submit stock buy order | Request a stock market buy after an approved proposal when dry run is disabled. | implemented | src/trading\_agent.py:117-122 |

## Constraint

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Daily loss circuit breaker | Risk evaluation rejects proposals when supplied daily P&amp;L reaches the configured loss threshold. | implemented | src/risk\_manager.py:18-22, src/risk\_manager.py:123-143, src/risk\_manager.py:35-53 |
| Dry-run order suppression | When enabled on supported cycles or exit sweeps, suppress broker order requests. | implemented | src/exit\_engine.py:177-186, src/trading\_agent.py:117-124 |
| Option candidate filter | Candidate selection requires expiry and delta within configured bands and a positive bid. | implemented | src/options\_strategy.py:32-52, src/options\_strategy.py:17-18 |
| Options market-hours gate | The options cycle defers eligible order requests when its captured market-clock value is closed. | implemented | src/options\_trading\_agent.py:156-173, tests/test\_market\_hours\_gate.py:84-105 |
| Options strategy and collateral limits | Restrict options actions and check candidate identity, positions, shares, cash, and collateral. | implemented | src/risk\_manager.py:145-207 |
| Paper-only execution | Claim that execution is restricted to paper trading. | conflicting | README.md:5-10, src/alpaca\_cli.py:85-96, src/alpaca\_client.py:57-73 |
| Position exit thresholds | Stock and option stop and profit thresholds governing exit decisions. | implemented | src/exit\_engine.py:89-135, src/exit\_engine.py:56-69 |
| Stock risk limits | Stock confidence, position-count, eligibility, equity sizing, and cash checks. | conflicting | README.md:211-220, src/risk\_manager.py:17-22, dashboard.py:1157-1172 |

## Entity

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Backtest result | Historical simulation output containing simulated trades, equity observations, and summary metrics. | implemented | src/backtest\_engine.py:83-100 |
| Broker order | Order request or broker-returned order data for a trade or position close. | implemented | src/alpaca\_client.py:197-229 |
| Brokerage account snapshot | Account equity, cash, buying power, and related values captured for decisions. | implemented | src/alpaca\_client.py:28-50 |
| Closed-trade record | Local trade-history entry with caller-supplied, potentially snapshot-based close and P&amp;L values. | conflicting | src/trade\_history.py:1-7, src/exit\_engine.py:181-201 |
| Decision record | Timestamped local record of a trading or exit decision and associated outcome fields. | implemented | src/logger.py:19-23, src/trading\_agent.py:136-154 |
| Market data snapshot | Price bars, quotes, or derived indicator values used in analysis. | implemented | src/indicators.py:52-87 |
| Option contract candidate | A selected option contract with symbol, strike, expiration, quote, and Greek information. | implemented | src/options\_client.py:67-134 |
| Trade proposal | Model-supplied action, confidence, reasoning, and risk note before deterministic evaluation. | implemented | src/llm\_agent.py:184-193, src/llm\_agent.py:86-94 |
| Trade risk decision | Deterministic proposal verdict with approved quantity and reason. | implemented | src/risk\_manager.py:26-30, src/risk\_manager.py:99-103 |
| Trading position | Broker-reported stock or option holding with quantity and valuation information. | implemented | src/options\_client.py:163-190, src/alpaca\_client.py:122-135 |
| Trading watchlist | Symbols selected for a stock or options cycle. | implemented | main.py:35-45 |

## State

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Option order deferred for closed market | An otherwise order-eligible options decision is marked as not submitted because the market is closed. | implemented | src/options\_trading\_agent.py:156-165 |
| Risk approved | A proposal has received a positive deterministic risk verdict. | implemented | src/risk\_manager.py:26-30 |
| Risk rejected | A proposal has received a negative deterministic risk verdict. | implemented | src/risk\_manager.py:51-77 |

## Integration

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Alpaca MCP server | Optional external interface described by an example configuration for a separate client. | implemented | mcp\_config.example.json:1-13 |
| Alpaca market data API | External boundary for stock bars and quotes and options chain snapshots. | implemented | src/options\_client.py:97-104, src/alpaca\_client.py:171-191 |
| Alpaca trading API | External brokerage boundary for account, position, contract, clock, and order operations. | implemented | src/alpaca\_client.py:71-79, src/alpaca\_cli.py:154-168 |
| Groq chat completions | External model-provider boundary used for stock and options recommendations. | implemented | src/llm\_agent.py:216-242, src/llm\_agent.py:114-138 |

## Relationships

| From | Relationship | To | Sources |
| --- | --- | --- | --- |
| Calculate indicator snapshot | acts on | Market data snapshot | src/indicators.py:52-67 |
| Calculate indicator snapshot | produces | Market data snapshot | src/indicators.py:69-87 |
| Daily loss circuit breaker | constrains | Evaluate trade proposal | src/risk\_manager.py:141-143, src/risk\_manager.py:51-53 |
| Dry-run order suppression | constrains | Request position close | src/exit\_engine.py:173-182 |
| Dry-run order suppression | constrains | Submit option opening order | src/options\_trading\_agent.py:153-171 |
| Dry-run order suppression | constrains | Submit stock buy order | src/trading\_agent.py:117-120 |
| Evaluate position exit | acts on | Trading position | src/exit\_engine.py:137-140 |
| Evaluate trade proposal | acts on | Trade proposal | src/trading\_agent.py:93-117 |
| Evaluate trade proposal | produces | Trade risk decision | src/risk\_manager.py:51-81 |
| Evaluate trade proposal | transitions to | Risk approved | src/risk\_manager.py:62-81 |
| Evaluate trade proposal | transitions to | Risk rejected | src/risk\_manager.py:51-61 |
| Generate trade proposal | acts on | Brokerage account snapshot | src/llm\_agent.py:106-121 |
| Generate trade proposal | acts on | Market data snapshot | src/llm\_agent.py:106-121 |
| Generate trade proposal | acts on | Option contract candidate | src/llm\_agent.py:206-224 |
| Generate trade proposal | integrates with | Groq chat completions | src/llm\_agent.py:216-242, src/llm\_agent.py:114-138 |
| Generate trade proposal | produces | Trade proposal | src/llm\_agent.py:137-147 |
| Historical stock backtest | contains | Stock research agent | src/backtest\_engine.py:225-237, src/backtest\_engine.py:150-152 |
| Historical stock backtest | contains | Trading dashboard | dashboard.py:991-1008 |
| Historical trading simulation | contains | Simulate stock trade | src/backtest\_engine.py:252-267 |
| Market context analysis | contains | Calculate indicator snapshot | src/trading\_agent.py:83-85 |
| Market context analysis | contains | Option candidate selection | src/options\_client.py:136-158, src/options\_trading\_agent.py:105-113 |
| Market context analysis | contains | Retrieve market and account data | src/trading\_agent.py:55-63, src/trading\_agent.py:83-85 |
| Option candidate filter | constrains | Select option candidate | src/options\_strategy.py:32-52 |
| Option candidate selection | contains | Select option candidate | src/options\_strategy.py:32-52 |
| Option payoff modeling | contains | Calculate option expiry payoff | src/payoff.py:82-123 |
| Options market-hours gate | constrains | Request position close | src/options\_trading\_agent.py:153-177 |
| Options market-hours gate | constrains | Submit option opening order | src/options\_trading\_agent.py:156-173 |
| Options research agent | performs | Trade proposal generation | src/llm\_agent.py:206-251 |
| Options strategy and collateral limits | constrains | Evaluate trade proposal | src/risk\_manager.py:145-207 |
| Options trading cycle | contains | Options research agent | src/options\_trading\_agent.py:120-133, src/options\_trading\_agent.py:41-55 |
| Options trading cycle | contains | Options trading orchestrator | src/options\_trading\_agent.py:57-88 |
| Options trading cycle | contains | Trading command-line application | main.py:125-130 |
| Options trading cycle | contains | Trading dashboard | dashboard.py:783-793 |
| Options trading orchestrator | performs | Market context analysis | src/options\_trading\_agent.py:105-113 |
| Options trading orchestrator | performs | Order submission | src/options\_trading\_agent.py:153-177 |
| Options trading orchestrator | performs | Trade risk evaluation | src/options\_trading\_agent.py:135-151 |
| Options trading orchestrator | performs | Trading recordkeeping | src/options\_trading\_agent.py:174-189, src/options\_trading\_agent.py:79-85 |
| Order submission | contains | Request position close | src/exit\_engine.py:177-182 |
| Order submission | contains | Submit option opening order | src/options\_trading\_agent.py:163-173 |
| Order submission | contains | Submit stock buy order | src/trading\_agent.py:117-120 |
| Position exit evaluation | contains | Evaluate position exit | src/exit\_engine.py:89-140 |
| Position exit management | contains | Position exit sweep | src/exit\_engine.py:143-201 |
| Position exit sweep | contains | Trading command-line application | main.py:145-153 |
| Position exit sweep | contains | Trading dashboard | dashboard.py:1234-1243 |
| Position exit thresholds | constrains | Evaluate position exit | src/exit\_engine.py:89-135 |
| Record trade history | produces | Closed-trade record | src/trade\_history.py:62-77 |
| Record trading decision | produces | Decision record | src/logger.py:19-23 |
| Request position close | acts on | Trading position | src/exit\_engine.py:173-182 |
| Request position close | integrates with | Alpaca trading API | src/options\_client.py:227-231, src/alpaca\_client.py:225-229 |
| Request position close | produces | Broker order | src/alpaca\_client.py:225-229 |
| Retrieve market and account data | integrates with | Alpaca market data API | src/alpaca\_client.py:171-177 |
| Retrieve market and account data | integrates with | Alpaca trading API | src/alpaca\_client.py:78-80, src/alpaca\_client.py:122-135 |
| Retrieve market and account data | produces | Brokerage account snapshot | src/alpaca\_client.py:78-84 |
| Retrieve market and account data | produces | Market data snapshot | src/alpaca\_client.py:171-183 |
| Retrieve market and account data | produces | Trading position | src/alpaca\_client.py:122-135 |
| Securities trading | contains | Position exit management | src/exit\_engine.py:143-186 |
| Securities trading | contains | Trade decision and order management | src/trading\_agent.py:83-134 |
| Securities trading | contains | Trading performance analysis | src/backtest\_engine.py:273-292, dashboard.py:559-593 |
| Select option candidate | produces | Option contract candidate | src/options\_strategy.py:44-52 |
| Simulate stock trade | produces | Backtest result | src/backtest\_engine.py:252-267, src/backtest\_engine.py:283-292 |
| Stock research agent | performs | Trade proposal generation | src/llm\_agent.py:106-147 |
| Stock risk limits | constrains | Evaluate trade proposal | src/risk\_manager.py:55-81 |
| Stock trading cycle | contains | Stock research agent | src/trading\_agent.py:93-105, src/trading\_agent.py:42-53 |
| Stock trading cycle | contains | Stock trading orchestrator | src/trading\_agent.py:55-76 |
| Stock trading cycle | contains | Trading command-line application | main.py:91-96 |
| Stock trading cycle | contains | Trading dashboard | dashboard.py:1222-1231 |
| Stock trading orchestrator | performs | Market context analysis | src/trading\_agent.py:83-85 |
| Stock trading orchestrator | performs | Order submission | src/trading\_agent.py:117-124 |
| Stock trading orchestrator | performs | Trade risk evaluation | src/trading\_agent.py:107-117 |
| Stock trading orchestrator | performs | Trading recordkeeping | src/trading\_agent.py:121-134, src/trading\_agent.py:70-73 |
| Submit option opening order | acts on | Option contract candidate | src/options\_trading\_agent.py:163-171, src/options\_trading\_agent.py:135-141 |
| Submit option opening order | integrates with | Alpaca trading API | src/options\_client.py:195-224 |
| Submit option opening order | produces | Broker order | src/options\_client.py:207-224 |
| Submit stock buy order | integrates with | Alpaca trading API | src/alpaca\_client.py:197-222, src/trading\_agent.py:117-120 |
| Submit stock buy order | produces | Broker order | src/alpaca\_client.py:206-222 |
| Trade decision and order management | contains | Options trading cycle | src/options\_trading\_agent.py:112-189 |
| Trade decision and order management | contains | Stock trading cycle | src/trading\_agent.py:83-134 |
| Trade proposal generation | contains | Generate trade proposal | src/llm\_agent.py:114-147 |
| Trade risk evaluation | contains | Evaluate trade proposal | src/risk\_manager.py:38-81 |
| Trading activity reporting | contains | Risk gate statistics | dashboard.py:910-930 |
| Trading command-line application | performs | Position exit evaluation | main.py:145-153 |
| Trading dashboard | performs | Historical trading simulation | dashboard.py:991-1000 |
| Trading dashboard | performs | Option payoff modeling | dashboard.py:445-454 |
| Trading dashboard | performs | Position exit evaluation | dashboard.py:1234-1243 |
| Trading dashboard | performs | Trading activity reporting | dashboard.py:1303-1325 |
| Trading operator | triggers | Historical stock backtest | dashboard.py:981-1000 |
| Trading operator | triggers | Options trading cycle | dashboard.py:783-793 |
| Trading operator | triggers | Position exit sweep | dashboard.py:1234-1243 |
| Trading operator | triggers | Stock trading cycle | dashboard.py:1222-1231 |
| Trading performance analysis | contains | Historical stock backtest | src/backtest\_engine.py:192-292 |
| Trading recordkeeping | contains | Record trade history | src/trade\_history.py:41-77 |
| Trading recordkeeping | contains | Record trading decision | src/logger.py:19-23 |
