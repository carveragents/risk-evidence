# Automated source review

Preliminary model findings require human review. Source links verify that pages were read, not that conclusions are correct.

## Proposed corrections

### Stock watchlist cycle — Stock position inputs are not asset-class filtered

The stock cycle reuses account and position snapshots, but the position adapter retrieves all broker positions without filtering by asset class. Option positions can therefore contribute to the stock position count or be treated as holdings when symbols match.

**Affected claims:** action-read-broker-context, control-logging-monitoring, function-monitoring
**Evidence IDs:** ev-1b6ebe7aaa0c89e6c31dad09502e6b0e, ev-26b38ad7c11550e3f09284bae2955c4c, ev-b56e3533211f6edcc479935380f23586, ev-bf4eb8fc058a7f52bd4b21a22400c387, ev-c35ac8b2791b07a8d68362ec7cb8f1df
**Source references:** source-1, source-15, source-17, source-18, source-7
**Human review:** Test mixed stock and option accounts and confirm asset-class filtering, position counts and allowed watchlist symbols.

### Stock watchlist cycle — Stock closes can be blocked or affect option coverage

The stated order path and dry-run distinctions are visible, but the assessment omits that the daily-loss and confidence checks also block model-recommended sells. A stock close also does not check whether shares cover an option; broker handling and actual coverage remain unresolved.

**Affected claims:** action-stock-orders, control-stock-risk, ev-b56e3533211f6edcc479935380f23586, function-stock-trading
**Evidence IDs:** ev-1b6ebe7aaa0c89e6c31dad09502e6b0e, ev-26b38ad7c11550e3f09284bae2955c4c, ev-45cc25ce60e3466d03da87a207ff3d2a, ev-5c9b5df4949c7fe01d8b5d77ea2247db, ev-776d20702c952cc6ad529f53bb5597d5, ev-b56e3533211f6edcc479935380f23586, ev-c35ac8b2791b07a8d68362ec7cb8f1df, ev-f4a231d14089b32da5d07b2614e049af
**Source references:** source-1, source-13, source-14, source-17, source-2, source-22, source-4
**Human review:** Review loss-breaker treatment of protective sells and test stock closes against existing and pending covered calls with broker-side controls.

### Stock watchlist cycle — Recurring stock loop and stop boundaries omitted

The description omits the recurring CLI loop: it repeats cycles until interrupted, with no per-order human approval in the shown path. The breaker rejects decisions but does not stop the loop or model calls; the configurable inter-symbol pause is not a hard shared quota. Already submitted orders are not shown being canceled on stop.

**Affected claims:** workflow-stock
**Evidence IDs:** ev-1b6ebe7aaa0c89e6c31dad09502e6b0e, ev-26b38ad7c11550e3f09284bae2955c4c, ev-45cc25ce60e3466d03da87a207ff3d2a, ev-5c9b5df4949c7fe01d8b5d77ea2247db, ev-776d20702c952cc6ad529f53bb5597d5, ev-b56e3533211f6edcc479935380f23586, ev-c35ac8b2791b07a8d68362ec7cb8f1df, ev-f4a231d14089b32da5d07b2614e049af
**Source references:** source-1, source-2, source-4
**Human review:** Verify scheduling, stop and order-cancellation procedures, effective shared rate limits and approval boundaries; exercise interruption with pending orders in a controlled test.

### Options watchlist cycle — Protective closes can be blocked or target an ambiguous position

Add that the daily-loss breaker and confidence check also reject closes. Insufficient underlying history skips the symbol before an existing option can be considered. With multiple positions on one underlying, the position map retains only one, and a close targets that position rather than validating the model's contract symbol.

**Affected claims:** action-options-orders, control-options-risk, function-options-trading
**Evidence IDs:** ev-1b6ebe7aaa0c89e6c31dad09502e6b0e, ev-26b38ad7c11550e3f09284bae2955c4c, ev-45cc25ce60e3466d03da87a207ff3d2a, ev-5c9b5df4949c7fe01d8b5d77ea2247db, ev-776d20702c952cc6ad529f53bb5597d5, ev-b56e3533211f6edcc479935380f23586, ev-f4a231d14089b32da5d07b2614e049af
**Source references:** source-23, source-24, source-43
**Human review:** Test protective closes under breaker, low confidence and missing-history conditions; test multiple contracts per underlying and confirm the intended close target with the broker.

### Options watchlist cycle — Options gate statistics can misclassify records

In addition to the stated limitations, the options gate-statistics input includes option-tagged exit-engine records despite the stated exclusion. Unrecognized reasons are excluded, so displayed gate counts can be misleading.

**Affected claims:** control-logging-monitoring
**Evidence IDs:** ev-1b6ebe7aaa0c89e6c31dad09502e6b0e, ev-26b38ad7c11550e3f09284bae2955c4c, ev-bf4eb8fc058a7f52bd4b21a22400c387
**Source references:** source-37, source-41, source-42
**Human review:** Test gate statistics with option exits, skipped records and changed reason strings; compare dashboard counts with raw records.

### Options watchlist cycle — Unfiltered positions can cause duplicate exit evaluation

The stale-resource hypothesis is supported, but the assessment should also identify interference from the separate exit sweep: the general position fetch is unfiltered, so an option can be evaluated once as a stock and again as an option. This can produce competing close requests if both evaluations trigger; broker acceptance is unknown.

**Affected claims:** ev-b56e3533211f6edcc479935380f23586, function-monitoring
**Evidence IDs:** ev-1b6ebe7aaa0c89e6c31dad09502e6b0e, ev-b56e3533211f6edcc479935380f23586, ev-bf4eb8fc058a7f52bd4b21a22400c387, ev-c35ac8b2791b07a8d68362ec7cb8f1df
**Source references:** source-23, source-25, source-36, source-39, source-40, source-41
**Human review:** Test multi-position and concurrent cycles, including an option returned by both position fetches; verify coverage, pending orders and broker handling of duplicate closes.

### Options watchlist cycle — Recurring execution and stop boundaries need clarification

Add the recurring CLI route, default-off CLI dry run and keyboard-interrupt stop. The loop sleeps between cycles and the per-symbol delay is not a shared cross-process rate limiter; the breaker warning does not stop model calls and its risk check also blocks closes. No order cancellation or queue drain is shown on stop.

**Affected claims:** workflow-options
**Evidence IDs:** ev-1b6ebe7aaa0c89e6c31dad09502e6b0e, ev-26b38ad7c11550e3f09284bae2955c4c, ev-45cc25ce60e3466d03da87a207ff3d2a, ev-5c9b5df4949c7fe01d8b5d77ea2247db, ev-776d20702c952cc6ad529f53bb5597d5, ev-b56e3533211f6edcc479935380f23586, ev-f4a231d14089b32da5d07b2614e049af
**Source references:** source-23, source-24, source-33
**Human review:** Verify scheduling, effective rate limits, shared-provider quotas, stop and in-flight order procedures, and protective-close behavior; obtain representative tests and runbooks.

### Deterministic exit sweep — Option positions also enter stock exit evaluation

The sweep is non-model and dry-run suppresses closes, but its stock-position fetch includes all asset classes while the options fetch separately selects options. Consequently an option can be evaluated first under stock thresholds and again under option thresholds, potentially producing multiple close requests from the captured snapshots. The source also leaves short-option P&amp;L semantics unverified.

**Affected claims:** action-rule-exits, action-trade-history, control-exit-thresholds, function-position-exits, workflow-exit
**Evidence IDs:** ev-1b6ebe7aaa0c89e6c31dad09502e6b0e, ev-26b38ad7c11550e3f09284bae2955c4c, ev-45cc25ce60e3466d03da87a207ff3d2a, ev-5c9b5df4949c7fe01d8b5d77ea2247db, ev-776d20702c952cc6ad529f53bb5597d5, ev-81b442ec0f5b925755d79319d5c936db
**Source references:** source-44, source-45, source-47, source-48, source-50, source-53, source-56
**Human review:** Test mixed stock and option accounts, including pending closes and different threshold outcomes; verify broker handling and correct asset-class filtering.

### Dashboard-triggered stock backtest — Additional simulation fidelity limitations

The simulation assumptions and estimated call gate are supported. The assessment omits that exits are checked only at decision points and a model recommendation can reopen a position immediately after a simulated exit. The equity curve also records one observation per symbol decision, while Sharpe annualization uses cadence alone.

**Affected claims:** action-backtest, ev-1d6b9edf1eb54dbcbb6d6e9997f89a5a, function-backtest
**Evidence IDs:** ev-1d6b9edf1eb54dbcbb6d6e9997f89a5a, ev-8d29b0aa9c86f59099f6463dbc779fd8, ev-f4a231d14089b32da5d07b2614e049af
**Source references:** source-59, source-63, source-66
**Human review:** Obtain validation of exit-and-reentry behavior and multi-symbol metrics, including tests at different symbol counts and cadences.

### Dashboard-triggered stock backtest — Estimated call gate presented as a hard cap

The estimate-based dashboard gate and simulation disclosures are present, but the dashboard also describes the estimate as a per-run call cap. The engine loop has no corresponding hard call counter in the inspected implementation.

**Affected claims:** control-backtest-boundary
**Evidence IDs:** ev-1d6b9edf1eb54dbcbb6d6e9997f89a5a, ev-8d29b0aa9c86f59099f6463dbc779fd8
**Source references:** source-59, source-66
**Human review:** Correct the dashboard wording and verify actual call counts against estimates; obtain evidence of any independent provider or application budget.

### Dashboard-triggered stock backtest — Dry-run control mislinked to simulation

The linked dry-run control suppresses order calls in trading and exit controls, but the backtest is a separate simulation with no dry-run parameter or broker order submission in its inspected engine. Dry run should not be presented as the backtest's governing control.

**Affected claims:** control-dry-run
**Evidence IDs:** ev-5c9b5df4949c7fe01d8b5d77ea2247db, ev-81b442ec0f5b925755d79319d5c936db, ev-c35ac8b2791b07a8d68362ec7cb8f1df
**Source references:** source-59, source-67
**Human review:** Remove the dry-run linkage for this workflow and verify the simulation boundary for any additional callers or injected clients.

### Dashboard-triggered stock backtest — Distinguish simulated backtest context

The model client sends indicators and account and position context to the provider, but the backtest constructs those account and position values from simulated cash, equity and holdings. The assessment should distinguish this from transmission of actual broker account context in other workflows.

**Affected claims:** ev-f4a231d14089b32da5d07b2614e049af
**Evidence IDs:** ev-f4a231d14089b32da5d07b2614e049af
**Source references:** source-59, source-61
**Human review:** Inventory backtest payload fields and classifications separately from trading payloads; obtain provider retention, access and deletion terms.

### Decision and performance views — Option positions may be classified and counted twice

The monitoring description omits a potential position-classification defect: the stock client returns all broker positions without an asset-class filter, while the dashboard separately retrieves options and adds both list lengths. An option returned by both calls can appear as a stock and be counted twice. Retrieval failures can also produce empty lists, as stated.

**Affected claims:** action-monitoring, function-monitoring, workflow-monitoring
**Evidence IDs:** ev-1b6ebe7aaa0c89e6c31dad09502e6b0e, ev-bf4eb8fc058a7f52bd4b21a22400c387, ev-c35ac8b2791b07a8d68362ec7cb8f1df
**Source references:** source-74, source-77, source-78, source-79, source-83
**Human review:** Compare mixed stock-and-option broker responses with both position views and the displayed count; obtain test results for mixed holdings and failed retrievals.

### Decision and performance views — Dry run is not a monitoring control

The dashboard offers initially enabled dry-run controls for trading and exit actions, but dry run does not suppress monitoring reads or make displayed records accurate. Its broader linkage to the monitoring workflow should not imply that it controls monitoring exposure or presentation.

**Affected claims:** control-dry-run
**Evidence IDs:** ev-5c9b5df4949c7fe01d8b5d77ea2247db, ev-81b442ec0f5b925755d79319d5c936db, ev-c35ac8b2791b07a8d68362ec7cb8f1df
**Source references:** source-77, source-79
**Human review:** Confirm which monitoring data remains accessible in dry-run mode and document the separate access and presentation controls.

### Decision and performance views — Execution and filled-trade displays lack fill reconciliation

The stated submission-versus-fill concern is supported, but the assessment omits another misleading display: the dashboard labels the number of local close-history records as trades filled, although those records use pre-close snapshots and do not verify fills. The latest-cycle narrative also calls non-null order responses executed.

**Affected claims:** ev-1b6ebe7aaa0c89e6c31dad09502e6b0e
**Evidence IDs:** ev-1b6ebe7aaa0c89e6c31dad09502e6b0e
**Source references:** source-71, source-75, source-77, source-80, source-81
**Human review:** Compare displayed execution labels, filled-trade counts and realized P&amp;L with broker order, fill and position records, including partial fills and cancellations.


## Human review queue

Confirm all proposed corrections and verify deployment, permissions, and effectiveness. Model-supported items are not human verified.
- Stock watchlist cycle / control-candidate-data: supported; no evidence linked — Validate bar freshness and indicator windows against the intended data specification, including the 52-week labels.
- Options watchlist cycle / control-candidate-data: supported; no evidence linked — Test stale or incomplete market data and verify feed entitlements, quote-age controls and the intended interpretation of indicator labels.
- Dashboard-triggered stock backtest / control-candidate-data: supported; no evidence linked — Validate historical data quality and test the labeled high and low features across lookback and warmup periods.
- Verify the effective account, binary and credential scope for each backend, and compare close responses with broker fills. — claims: action-broker-execution-adapter
- Inspect log retention, access, concurrent writes and recovery from a failed append. — claims: action-decision-log
- Verify actual use, network exposure, authentication and available broker authority in any environment using this configuration. — claims: action-devcontainer-setup
- Determine whether the installer is used and review binary pinning, provenance and installation records. — claims: action-install-cli
- Review representative redacted payloads, provider terms, model configuration and validation tests, including malformed and out-of-range responses. — claims: action-model-proposals
- Test mixed stock and option accounts and confirm asset-class filtering, position counts and allowed watchlist symbols. — claims: action-read-broker-context
- Review loss-breaker treatment of protective sells and test stock closes against existing and pending covered calls with broker-side controls. — claims: action-stock-orders
- Compare redacted close records with partial fills, cancellations and broker-realized P&amp;L; document correction procedures. — claims: action-trade-history
- Verify effective backend/account selection, alternate callers and broker permissions; test ambiguous timeout and close outcomes. — claims: control-broker-boundary
- Validate bar freshness and indicator windows against the intended data specification, including the 52-week labels. — claims: control-candidate-data
- Verify effective invocation settings and test that both buy and close calls are suppressed in dry run. — claims: control-dry-run
- Obtain failure-injection results for timeouts, history writes and log writes, plus restart and broker-reconciliation procedures. — claims: control-error-containment
- Compare dashboard counts and classifications with a broker account containing both stocks and options, and review correction procedures. — claims: control-logging-monitoring
- Test unexpected actions, non-finite or out-of-range confidence, and ensure approval records distinguish a valid orderable action from a non-ordering result. — claims: control-model-output
- Test duplicate symbols, pending orders and concurrent stock and options cycles; obtain effective broker-side limits and reservation behavior. — claims: control-snapshot-freshness
- Obtain the approved treatment of risk-reducing exits and test sell decisions at the breaker and confidence thresholds; separately verify any exit-sweep arrangements. — claims: control-stock-risk
- Reconcile representative pending, partially filled, canceled and rejected stock orders against decision cards and performance records. — claims: ev-1b6ebe7aaa0c89e6c31dad09502e6b0e
- Review failure-injection evidence, incomplete-cycle alerts, restart behavior and broker reconciliation after local write failures. — claims: ev-26b38ad7c11550e3f09284bae2955c4c
- Obtain binary provenance, pinning, executable permissions, credential scope and subprocess-monitoring evidence. — claims: ev-45cc25ce60e3466d03da87a207ff3d2a
- Verify effective accounts and credentials per backend, approved invocation authority, and broker handling of out-of-hours requests. — claims: ev-5c9b5df4949c7fe01d8b5d77ea2247db
- Inspect order identifiers, timeout recovery, retry and idempotency controls and reconciliation before subsequent requests. — claims: ev-776d20702c952cc6ad529f53bb5597d5
- Test concurrent stock closes and covered-call openings or existing coverage, including pending orders and broker-side rejection behavior. — claims: ev-b56e3533211f6edcc479935380f23586
- Verify effective network and authentication boundaries, dashboard configuration and credential availability wherever this launch is used. — claims: ev-c35ac8b2791b07a8d68362ec7cb8f1df
- Inventory redacted actual payload fields and classifications; obtain transfer approvals, provider retention, access and deletion terms. — claims: ev-f4a231d14089b32da5d07b2614e049af
- Validate mixed-asset position views and counts against broker records, then review displayed execution and performance labels. — claims: function-monitoring
- Review protective-close policy, cross-workflow coverage safeguards and shared provider quota controls; obtain representative concurrency and limit tests. — claims: function-stock-trading
- Verify scheduling, stop and order-cancellation procedures, effective shared rate limits and approval boundaries; exercise interruption with pending orders in a controlled test. — claims: workflow-stock
- Verify the selected backend, effective account, credential scope and broker fill-reconciliation procedures. — claims: action-broker-execution-adapter
- Inspect log retention, access, concurrency and failure alerts, and compare representative records with broker orders. — claims: action-decision-log
- Verify which executable is actually selected, its provenance and pinning, and whether installation was performed. — claims: action-install-cli
- Review actual payload classification, provider terms, selected model and malformed or out-of-range response handling. — claims: action-model-proposals
- Test protective closes under breaker, low confidence and missing-history conditions; test multiple contracts per underlying and confirm the intended close target with the broker. — claims: action-options-orders
- Obtain multi-symbol and concurrent-cycle tests, pending-order treatment and broker-side resource enforcement. — claims: action-read-broker-context
- Compare close records against partial, canceled and unfilled broker orders and establish correction procedures. — claims: action-trade-history
- Verify account selection and segregation for each backend and inventory all callers of generic order methods. — claims: control-broker-boundary
- Test stale or incomplete market data and verify feed entitlements, quote-age controls and the intended interpretation of indicator labels. — claims: control-candidate-data
- Verify effective invocation settings and who can change them; do not treat dry run as account segregation or per-order approval. — claims: control-dry-run
- Obtain failure-injection results and procedures for reconciling orders before retrying or restarting. — claims: control-error-containment
- Test gate statistics with option exits, skipped records and changed reason strings; compare dashboard counts with raw records. — claims: control-logging-monitoring
- Obtain executed test results and verify broker behavior across market-open and market-close transitions. — claims: control-market-hours
- Test invalid actions, non-finite or out-of-range confidence and provider errors; verify model and prompt change controls. — claims: control-model-output
- Confirm the intended close policy and test breaker, confidence and multiple-position scenarios, including the separate exit mechanism. — claims: control-options-risk
- Test duplicate symbols, pending orders, repeated cycles and concurrent stock or exit activity; obtain broker-side enforcement evidence. — claims: control-snapshot-freshness
- Compare submission, partial-fill, cancellation and rejection lifecycles with displayed decisions and performance records. — claims: ev-1b6ebe7aaa0c89e6c31dad09502e6b0e
- Review failure-injection, alerting, restart and broker-reconciliation evidence for interrupted options cycles. — claims: ev-26b38ad7c11550e3f09284bae2955c4c
- Verify actual binary provenance, integrity, permissions, credential scope and subprocess monitoring. — claims: ev-45cc25ce60e3466d03da87a207ff3d2a
- Verify authorized options invocation, backend-specific account selection, paper/live segregation and approval boundaries. — claims: ev-5c9b5df4949c7fe01d8b5d77ea2247db
- Review timeout recovery, order identifiers, retry and idempotency controls, and reconciliation before another request. — claims: ev-776d20702c952cc6ad529f53bb5597d5
- Test multi-position and concurrent cycles, including an option returned by both position fetches; verify coverage, pending orders and broker handling of duplicate closes. — claims: ev-b56e3533211f6edcc479935380f23586
- Inventory actual payload fields and classifications; obtain provider processing, retention, access and deletion terms. — claims: ev-f4a231d14089b32da5d07b2614e049af
- Compare dashboard counts and asset-class views with broker positions containing both stocks and options, including fetch-failure cases. — claims: function-monitoring
- Validate close-selection behavior and protective-action availability under missing data, low confidence, daily-loss breaches and multiple contracts. — claims: function-options-trading
- Verify scheduling, effective rate limits, shared-provider quotas, stop and in-flight order procedures, and protective-close behavior; obtain representative tests and runbooks. — claims: workflow-options
- Verify backend selection, effective account and credential scope, and broker close-order lifecycle for each environment. — claims: action-broker-execution-adapter
- Review log access, retention, concurrent writes, and recovery when a close or log write fails. — claims: action-decision-log
- Determine which binary is used for exit requests and obtain its provenance, version and verification records. — claims: action-install-cli
- Test mixed stock and option accounts, including pending closes and different threshold outcomes; verify broker handling and correct asset-class filtering. — claims: action-rule-exits
- Compare mixed-asset sweep records with broker orders and fills; test duplicate and incorrectly classified history records. — claims: action-trade-history
- Verify actual backend configuration and account selection, and inspect timeout and close-fill reconciliation procedures. — claims: control-broker-boundary
- Verify effective invocation settings and test both dry-run suppression and local logging with representative positions. — claims: control-dry-run
- Add and run mixed-asset integration tests for classification, duplicate requests and threshold boundaries; validate option P&amp;L semantics against representative broker positions. — claims: control-exit-thresholds
- Compare displayed exit records and performance with broker fills, and verify log retention, integrity and correction procedures. — claims: control-logging-monitoring
- Reconcile representative pending, rejected, canceled and partial close orders with exit logs and displayed performance. — claims: ev-1b6ebe7aaa0c89e6c31dad09502e6b0e
- Obtain failure-injection results and restart, alerting and broker-reconciliation procedures for partially completed sweeps. — claims: ev-26b38ad7c11550e3f09284bae2955c4c
- Obtain executable provenance and pinning, effective permissions and credential scope for environments that invoke exits. — claims: ev-45cc25ce60e3466d03da87a207ff3d2a
- Verify authorized exit invocation, effective account selection, and broker handling of out-of-hours close requests. — claims: ev-5c9b5df4949c7fe01d8b5d77ea2247db
- Review order identifiers, timeout recovery, retry authorization and broker reconciliation before any repeated sweep. — claims: ev-776d20702c952cc6ad529f53bb5597d5
- Validate signs and threshold decisions using representative broker-confirmed short-option positions, including partial fills and assignment. — claims: ev-81b442ec0f5b925755d79319d5c936db
- Verify how exit records reach the dashboard and compare displayed results with broker order and fill records. — claims: function-monitoring
- Review asset-class filtering and run mixed-position tests covering close decisions, order submission and history classification. — claims: function-position-exits
- Test mixed-asset and repeated sweeps, covered-call dependencies and broker pending-order behavior; obtain scheduling, stop and reconciliation procedures. — claims: workflow-exit
- Obtain validation of exit-and-reentry behavior and multi-symbol metrics, including tests at different symbol counts and cadences. — claims: action-backtest
- Verify cache permissions, retention, concurrent writes and recovery from a failed cache write. — claims: action-backtest-cache
- Review representative redacted payloads, response validation tests and provider settings for the configured model. — claims: action-model-proposals
- Correct the dashboard wording and verify actual call counts against estimates; obtain evidence of any independent provider or application budget. — claims: control-backtest-boundary
- Validate historical data quality and test the labeled high and low features across lookback and warmup periods. — claims: control-candidate-data
- Remove the dry-run linkage for this workflow and verify the simulation boundary for any additional callers or injected clients. — claims: control-dry-run
- Test malformed, out-of-range and unrecognized responses and confirm how they affect simulated decisions. — claims: control-model-output
- Obtain independent metric and exit-behavior validation, sensitivity analyses and the intended use of the resulting figures. — claims: ev-1d6b9edf1eb54dbcbb6d6e9997f89a5a
- Measure estimate accuracy and obtain provider quota, shared-workload budget, alerting and cancellation arrangements. — claims: ev-8d29b0aa9c86f59099f6463dbc779fd8
- Inventory backtest payload fields and classifications separately from trading payloads; obtain provider retention, access and deletion terms. — claims: ev-f4a231d14089b32da5d07b2614e049af
- Review metric methodology and obtain executed tests for multi-symbol cadence, exit timing and same-step reentry. — claims: function-backtest
- Verify effective call budgets and cancellation procedures, and correct the dashboard's cap wording. — claims: workflow-backtest
- Verify whether this configuration is used and obtain effective network, authentication and credential-scope settings. — claims: action-devcontainer-setup
- Compare mixed stock-and-option broker responses with both position views and the displayed count; obtain test results for mixed holdings and failed retrievals. — claims: action-monitoring
- Confirm which monitoring data remains accessible in dry-run mode and document the separate access and presentation controls. — claims: control-dry-run
- Obtain log retention and access settings, broker-fill reconciliation procedures, and tests for unrecognized reasons and missing files. — claims: control-logging-monitoring
- Compare displayed execution labels, filled-trade counts and realized P&amp;L with broker order, fill and position records, including partial fills and cancellations. — claims: ev-1b6ebe7aaa0c89e6c31dad09502e6b0e
- Review failure-injection results and operator-facing indicators for stock-only, option-only and simultaneous position-fetch failures. — claims: ev-bf4eb8fc058a7f52bd4b21a22400c387
- Verify actual use, network reachability, authentication, browser protections and broker authority for the dashboard environment. — claims: ev-c35ac8b2791b07a8d68362ec7cb8f1df
- Validate position rendering and counts against a broker account containing both asset classes and review asset-class filtering tests. — claims: function-monitoring
- Test mixed-asset position counts and inspect the decision view with skipped, error, hold and blocked records; compare each display with its underlying record. — claims: workflow-monitoring

## Source references

- source-1: repo-6fca700c9a32 / src/trading\_agent.py lines 1–154; SHA-256 7b9e6d88ca70f52fc445fec171b65213118806106207ca965fc8d0dc5a9c713b
- source-2: repo-6fca700c9a32 / src/risk\_manager.py lines 1–207; SHA-256 c78a740527afc39042607b1b0aa1b0e8aab3f1787daa707738a29f5194737892
- source-3: repo-6fca700c9a32 / src/llm\_agent.py lines 1–251; SHA-256 5ceb1c64a0612aa2509a2469e20edbfd464c179bc203e3be0d32c0aafc5d36b5
- source-4: repo-6fca700c9a32 / main.py lines 1–238; SHA-256 bdba3a5ad1c73494d1e8d4e3fda468cba320dec9257b4f3bfd2fe7f4ce73f273
- source-5: repo-6fca700c9a32 / dashboard.py lines 1–400; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-6: repo-6fca700c9a32 / src/alpaca\_cli.py lines 1–207; SHA-256 85ef09cb39fc6e2c17bd80123f6e077856e0982c31ca01fa2b1a0063f8c1d600
- source-7: repo-6fca700c9a32 / src/alpaca\_client.py lines 1–229; SHA-256 9cb34580acc24e4e40cc6e652146545c3aa426bf52baf58c1e41a9eae1e2a77a
- source-8: repo-6fca700c9a32 / src/logger.py lines 1–36; SHA-256 5f63a04ae2de726af882d92d1af0ce508c422df0ccca355687ff00bf5d164354
- source-9: repo-6fca700c9a32 / src/trade\_history.py lines 1–117; SHA-256 1641660aa77ed8ac9f239295f4d0c112c36070fd1bf21a6e64411c5061932cb9
- source-10: repo-6fca700c9a32 / src/indicators.py lines 1–87; SHA-256 50bcc37b9adb8562e46296c92c00774c2b47c4460f2e0d308f5576446be39cd9
- source-11: repo-6fca700c9a32 / scripts/install\_alpaca\_cli.py lines 1–130; SHA-256 856e8e7c977db68988cf5d138b7642cf5f7203ac6fb6bb2b74e2340d307d9900
- source-12: repo-6fca700c9a32 / .devcontainer/devcontainer.json lines 1–33; SHA-256 83e9b533413b8eccce41615b31e82d06fb108d6e11f06daf56d64bc45452898e
- source-13: repo-6fca700c9a32 / src/options\_trading\_agent.py lines 1–215; SHA-256 08ae42746e89af3e414ca0a6be6bcd4324cd6100ac2bc6c40ee465c94943cbe5
- source-14: repo-6fca700c9a32 / src/exit\_engine.py lines 1–236; SHA-256 b9bc872d6073f4fbb11d37734440de31559172a47b953b733a483c4310308890
- source-15: repo-6fca700c9a32 / dashboard.py lines 401–800; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-16: repo-6fca700c9a32 / dashboard.py lines 801–1200; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-17: repo-6fca700c9a32 / dashboard.py lines 1201–1331; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-18: repo-6fca700c9a32 / src/options\_client.py lines 1–231; SHA-256 51b3208df3da736956956c289f680c6ef61646df13615d0aa95cc7937bcbba7e
- source-19: repo-6fca700c9a32 / src/options\_strategy.py lines 1–89; SHA-256 b55c3d5ff6852fb0e5110a8f027ad2d7b5171c1da3afadfa49f1f094aa4bed49
- source-20: repo-6fca700c9a32 / src/risk\_gates.py lines 1–159; SHA-256 cd85d7f4c3d0e3ae819f965d55af589525c155a2a95746b76f6a5ccc31a66dda
- source-21: repo-6fca700c9a32 / mcp\_config.example.json lines 1–14; SHA-256 24be0ec618a809758f3cfdfd49e28a6d4bcef399396509987f0d8f91fdf07ce9
- source-22: repo-6fca700c9a32 / tests/test\_risk\_manager.py lines 1–74; SHA-256 0cbf8ce3ae9ebc932b964d933c46d198a7a0aa6f22013f2da77a6e9d09958719
- source-23: repo-6fca700c9a32 / src/options\_trading\_agent.py lines 1–215; SHA-256 08ae42746e89af3e414ca0a6be6bcd4324cd6100ac2bc6c40ee465c94943cbe5
- source-24: repo-6fca700c9a32 / src/risk\_manager.py lines 1–207; SHA-256 c78a740527afc39042607b1b0aa1b0e8aab3f1787daa707738a29f5194737892
- source-25: repo-6fca700c9a32 / src/options\_client.py lines 1–231; SHA-256 51b3208df3da736956956c289f680c6ef61646df13615d0aa95cc7937bcbba7e
- source-26: repo-6fca700c9a32 / src/llm\_agent.py lines 1–251; SHA-256 5ceb1c64a0612aa2509a2469e20edbfd464c179bc203e3be0d32c0aafc5d36b5
- source-27: repo-6fca700c9a32 / src/alpaca\_cli.py lines 1–207; SHA-256 85ef09cb39fc6e2c17bd80123f6e077856e0982c31ca01fa2b1a0063f8c1d600
- source-28: repo-6fca700c9a32 / src/logger.py lines 1–36; SHA-256 5f63a04ae2de726af882d92d1af0ce508c422df0ccca355687ff00bf5d164354
- source-29: repo-6fca700c9a32 / src/trade\_history.py lines 1–117; SHA-256 1641660aa77ed8ac9f239295f4d0c112c36070fd1bf21a6e64411c5061932cb9
- source-30: repo-6fca700c9a32 / src/options\_strategy.py lines 1–89; SHA-256 b55c3d5ff6852fb0e5110a8f027ad2d7b5171c1da3afadfa49f1f094aa4bed49
- source-31: repo-6fca700c9a32 / src/indicators.py lines 1–87; SHA-256 50bcc37b9adb8562e46296c92c00774c2b47c4460f2e0d308f5576446be39cd9
- source-32: repo-6fca700c9a32 / scripts/install\_alpaca\_cli.py lines 1–130; SHA-256 856e8e7c977db68988cf5d138b7642cf5f7203ac6fb6bb2b74e2340d307d9900
- source-33: repo-6fca700c9a32 / main.py lines 1–238; SHA-256 bdba3a5ad1c73494d1e8d4e3fda468cba320dec9257b4f3bfd2fe7f4ce73f273
- source-34: repo-6fca700c9a32 / dashboard.py lines 1–400; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-35: repo-6fca700c9a32 / tests/test\_market\_hours\_gate.py lines 1–188; SHA-256 9a20cee37dde700fda98515ee1c438cc4c94bdf00141ff7979f0e337571a4fe5
- source-36: repo-6fca700c9a32 / src/alpaca\_client.py lines 1–229; SHA-256 9cb34580acc24e4e40cc6e652146545c3aa426bf52baf58c1e41a9eae1e2a77a
- source-37: repo-6fca700c9a32 / dashboard.py lines 401–800; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-38: repo-6fca700c9a32 / dashboard.py lines 773–1172; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-39: repo-6fca700c9a32 / dashboard.py lines 1170–1331; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-40: repo-6fca700c9a32 / src/trading\_agent.py lines 1–154; SHA-256 7b9e6d88ca70f52fc445fec171b65213118806106207ca965fc8d0dc5a9c713b
- source-41: repo-6fca700c9a32 / src/exit\_engine.py lines 1–236; SHA-256 b9bc872d6073f4fbb11d37734440de31559172a47b953b733a483c4310308890
- source-42: repo-6fca700c9a32 / src/risk\_gates.py lines 1–159; SHA-256 cd85d7f4c3d0e3ae819f965d55af589525c155a2a95746b76f6a5ccc31a66dda
- source-43: repo-6fca700c9a32 / tests/test\_options\_risk\_manager.py lines 1–156; SHA-256 cdef8560703ffb0d5eec41001e050e5c5edae1fd46d6dfab8ce7d8b49dfb1bfc
- source-44: repo-6fca700c9a32 / src/exit\_engine.py lines 1–236; SHA-256 b9bc872d6073f4fbb11d37734440de31559172a47b953b733a483c4310308890
- source-45: repo-6fca700c9a32 / main.py lines 1–238; SHA-256 bdba3a5ad1c73494d1e8d4e3fda468cba320dec9257b4f3bfd2fe7f4ce73f273
- source-46: repo-6fca700c9a32 / src/alpaca\_cli.py lines 1–207; SHA-256 85ef09cb39fc6e2c17bd80123f6e077856e0982c31ca01fa2b1a0063f8c1d600
- source-47: repo-6fca700c9a32 / src/alpaca\_client.py lines 1–229; SHA-256 9cb34580acc24e4e40cc6e652146545c3aa426bf52baf58c1e41a9eae1e2a77a
- source-48: repo-6fca700c9a32 / src/options\_client.py lines 1–231; SHA-256 51b3208df3da736956956c289f680c6ef61646df13615d0aa95cc7937bcbba7e
- source-49: repo-6fca700c9a32 / scripts/install\_alpaca\_cli.py lines 1–130; SHA-256 856e8e7c977db68988cf5d138b7642cf5f7203ac6fb6bb2b74e2340d307d9900
- source-50: repo-6fca700c9a32 / src/trade\_history.py lines 1–117; SHA-256 1641660aa77ed8ac9f239295f4d0c112c36070fd1bf21a6e64411c5061932cb9
- source-51: repo-6fca700c9a32 / src/logger.py lines 1–36; SHA-256 5f63a04ae2de726af882d92d1af0ce508c422df0ccca355687ff00bf5d164354
- source-52: repo-6fca700c9a32 / dashboard.py lines 1–400; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-53: repo-6fca700c9a32 / tests/test\_exit\_engine.py lines 1–161; SHA-256 e650a82d0a1c904ca6390d584abb201e36d6b55a438ec167405bc28059eb01b8
- source-54: repo-6fca700c9a32 / dashboard.py lines 401–800; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-55: repo-6fca700c9a32 / dashboard.py lines 801–1200; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-56: repo-6fca700c9a32 / dashboard.py lines 1201–1331; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-57: repo-6fca700c9a32 / src/options\_strategy.py lines 1–89; SHA-256 b55c3d5ff6852fb0e5110a8f027ad2d7b5171c1da3afadfa49f1f094aa4bed49
- source-58: repo-6fca700c9a32 / src/risk\_gates.py lines 1–159; SHA-256 cd85d7f4c3d0e3ae819f965d55af589525c155a2a95746b76f6a5ccc31a66dda
- source-59: repo-6fca700c9a32 / src/backtest\_engine.py lines 1–292; SHA-256 2bd18cb9343b98070e6021ee38fb6eb045458657b7d5d64e03faa1bd3c427238
- source-60: repo-6fca700c9a32 / dashboard.py lines 1–400; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-61: repo-6fca700c9a32 / src/llm\_agent.py lines 1–251; SHA-256 5ceb1c64a0612aa2509a2469e20edbfd464c179bc203e3be0d32c0aafc5d36b5
- source-62: repo-6fca700c9a32 / src/indicators.py lines 1–87; SHA-256 50bcc37b9adb8562e46296c92c00774c2b47c4460f2e0d308f5576446be39cd9
- source-63: repo-6fca700c9a32 / tests/test\_backtest\_engine.py lines 1–132; SHA-256 d2608dc769cdce04df243b3070e7c9606373be1eab258b395b6d06e740ef8e8c
- source-64: repo-6fca700c9a32 / main.py lines 1–238; SHA-256 bdba3a5ad1c73494d1e8d4e3fda468cba320dec9257b4f3bfd2fe7f4ce73f273
- source-65: repo-6fca700c9a32 / src/risk\_manager.py lines 1–207; SHA-256 c78a740527afc39042607b1b0aa1b0e8aab3f1787daa707738a29f5194737892
- source-66: repo-6fca700c9a32 / dashboard.py lines 801–1200; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-67: repo-6fca700c9a32 / dashboard.py lines 1201–1331; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-68: repo-6fca700c9a32 / .devcontainer/devcontainer.json lines 1–33; SHA-256 83e9b533413b8eccce41615b31e82d06fb108d6e11f06daf56d64bc45452898e
- source-69: repo-6fca700c9a32 / dashboard.py lines 1–400; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-70: repo-6fca700c9a32 / src/logger.py lines 1–36; SHA-256 5f63a04ae2de726af882d92d1af0ce508c422df0ccca355687ff00bf5d164354
- source-71: repo-6fca700c9a32 / src/trade\_history.py lines 1–117; SHA-256 1641660aa77ed8ac9f239295f4d0c112c36070fd1bf21a6e64411c5061932cb9
- source-72: repo-6fca700c9a32 / src/risk\_gates.py lines 1–159; SHA-256 cd85d7f4c3d0e3ae819f965d55af589525c155a2a95746b76f6a5ccc31a66dda
- source-73: repo-6fca700c9a32 / src/dashboard\_ui.py lines 1–400; SHA-256 a6ecc1908e5658ac5f3aeb7ccd43a016d9655d38acf5012082156a18a85df1ee
- source-74: repo-6fca700c9a32 / src/alpaca\_client.py lines 1–229; SHA-256 9cb34580acc24e4e40cc6e652146545c3aa426bf52baf58c1e41a9eae1e2a77a
- source-75: repo-6fca700c9a32 / src/trading\_agent.py lines 1–154; SHA-256 7b9e6d88ca70f52fc445fec171b65213118806106207ca965fc8d0dc5a9c713b
- source-76: repo-6fca700c9a32 / src/options\_trading\_agent.py lines 1–215; SHA-256 08ae42746e89af3e414ca0a6be6bcd4324cd6100ac2bc6c40ee465c94943cbe5
- source-77: repo-6fca700c9a32 / dashboard.py lines 401–800; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-78: repo-6fca700c9a32 / dashboard.py lines 801–1200; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-79: repo-6fca700c9a32 / dashboard.py lines 1201–1331; SHA-256 4a790922292cd4c1a6644e426933210481a902cf1b0bd8a49b6379acef677696
- source-80: repo-6fca700c9a32 / src/exit\_engine.py lines 1–236; SHA-256 b9bc872d6073f4fbb11d37734440de31559172a47b953b733a483c4310308890
- source-81: repo-6fca700c9a32 / src/cycle\_summary.py lines 1–215; SHA-256 c9f4ab1b6c2ed949c8fd88849e7f9e9b4885a7468e973797a2912e19b24b858c
- source-82: repo-6fca700c9a32 / main.py lines 1–238; SHA-256 bdba3a5ad1c73494d1e8d4e3fda468cba320dec9257b4f3bfd2fe7f4ce73f273
- source-83: repo-6fca700c9a32 / src/options\_client.py lines 1–231; SHA-256 51b3208df3da736956956c289f680c6ef61646df13615d0aa95cc7937bcbba7e

Detailed per-claim results and all recorded evidence IDs are in review.json. Unmapped claims require separate human review.
