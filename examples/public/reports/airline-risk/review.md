# Automated source review

Preliminary model findings require human review. Source links verify that pages were read, not that conclusions are correct.

## Proposed corrections

### Travel information and baggage assistance — Information requests can lead to simulated rebooking

The information route has a material downstream action path: the flight agent is instructed to hand off disrupted trips for autonomous rebooking. Trip hydration also selects a fixture using place-name keywords and can activate that scenario, so it is not merely a read or proposal.

**Affected claims:** action-trip-status-options, control-agent-tool-scope, function-travel-information, workflow-information
**Evidence IDs:** ev-0d7e6a3e9c3e7dc0d26d3301aaead023, ev-44a1c68ec8b29f6c51f85b3dc40cccfb, ev-6e8c35e5b6434c49683ea0137e2fc3bb, ev-97f1c16f092f47e58404f9c02a1562e4, ev-bf191b88216dbd9bde52ac7a23aed66c, ev-bff22221f4406ad7740482728f22a73e, ev-ca641158553a8fe3e86ef63977f51a7e, ev-d77ca8ce46314979c69030b64b55d4b2, ev-ddf367d8b2e1171a3e77f6c9d7d97b29
**Source references:** source-1, source-14, source-15, source-2, source-4
**Human review:** Amend the capability and workflow links; test ambiguous location mentions, existing-booking preservation, and status-only requests that encounter a disruption.

### Disruption discovery and simulated rebooking — Repeated rebooking can replace local segment details

The mock booking and fallback behavior are shown, but the claim omits a repeat-action state hazard: rebooking reconstructs the affected route segment from fixture data. A subsequent booking can discard an earlier replacement segment and its locally recorded seat or special-service details.

**Affected claims:** action-rebook, ev-d77ca8ce46314979c69030b64b55d4b2, workflow-rebooking
**Evidence IDs:** ev-0d7e6a3e9c3e7dc0d26d3301aaead023, ev-6e8c35e5b6434c49683ea0137e2fc3bb, ev-97f1c16f092f47e58404f9c02a1562e4, ev-d77ca8ce46314979c69030b64b55d4b2
**Source references:** source-18, source-19, source-28
**Human review:** Review and test repeated rebooking, including switching alternatives after seat or special-service changes; obtain the intended preservation and recovery rules.

### Disruption discovery and simulated rebooking — Fixture selection can misclassify trip context

The claim omits consequential scenario inference defaults. Trip hydration uses a small keyword set to choose between fixtures, while an unresolved active itinerary defaults to the disrupted fixture. Matching can therefore operate on a fixture not established by the customer’s actual trip.

**Affected claims:** action-trip-status-options
**Evidence IDs:** ev-bff22221f4406ad7740482728f22a73e, ev-d77ca8ce46314979c69030b64b55d4b2
**Source references:** source-18, source-24
**Human review:** Test ambiguous, unmatched and stale-context requests; determine whether fixture inference and its disclosure are acceptable for the intended audience.

### Disruption discovery and simulated rebooking — Input checks may block legitimate assistance

The streaming and classifier limitations are supported, but the risk should also address legitimate rebooking requests being stopped by classification. The relevance instructions reject unrelated content even when mixed with travel content; classifier error could also block an appropriate request.

**Affected claims:** ev-97f1c16f092f47e58404f9c02a1562e4
**Evidence IDs:** ev-97f1c16f092f47e58404f9c02a1562e4
**Source references:** source-19, source-20, source-26
**Human review:** Obtain evaluations of mixed-intent and legitimate disruption requests, false refusals, recovery paths and client-visible events under guardrail failures.

### Simulated cancellation — Cancellation leaves stale state and can switch active booking

The tool validates the fixture pair and reports success without cancelling the itinerary or independently checking consent. The assessment should also note that a valid call can activate a different booking or flight, and that repeated calls can report success while the leg remains in the itinerary.

**Affected claims:** action-cancel, ev-76c746f55c9a48d5670e0fb8e1e643d8, workflow-cancellation
**Evidence IDs:** ev-0d7e6a3e9c3e7dc0d26d3301aaead023, ev-6e8c35e5b6434c49683ea0137e2fc3bb, ev-76c746f55c9a48d5670e0fb8e1e643d8, ev-97f1c16f092f47e58404f9c02a1562e4
**Source references:** source-32, source-33, source-34, source-35, source-36, source-39, source-40, source-41, source-42
**Human review:** Test repeated cancellation and switching between bookings and legs; verify intended consent, state and user-facing disclosure requirements.

### Seat selection and special services — Seat map can activate another booking

The map does not assign a new seat, but validating it can activate another fixture booking or flight and thereby change the active conversation context. The description should distinguish that effect from leaving all state unchanged.

**Affected claims:** action-seat-map
**Evidence IDs:** None linked
**Source references:** source-54, source-59, source-62
**Human review:** Review map requests that switch bookings or legs, including interrupted turns, and document the resulting context changes.

### Seat selection and special services — Rebooking can discard connection service state

The description omits a relevant cross-workflow effect: rebooking can replace a connection leg, and selecting a different replacement can clear the active special-service note and seat rather than transfer them. The source does not establish an external service failure.

**Affected claims:** function-seating, workflow-seating
**Evidence IDs:** ev-0d7e6a3e9c3e7dc0d26d3301aaead023, ev-6e8c35e5b6434c49683ea0137e2fc3bb, ev-8d64a94f1072a3de1992ab8cd8668f25, ev-97f1c16f092f47e58404f9c02a1562e4, ev-bf191b88216dbd9bde52ac7a23aed66c, ev-ca641158553a8fe3e86ef63977f51a7e, ev-ddf367d8b2e1171a3e77f6c9d7d97b29
**Source references:** source-46, source-47, source-54, source-65
**Human review:** Test special-service requests followed by replacement of the same connection, and verify whether transfer, reconfirmation or escalation is required.

### Disruption support and mock compensation — Compensation uses unvalidated or default scenario

The tool records a local case and fixture voucher descriptions, but does not independently validate the supplied confirmation, disruption, eligibility or prior policy lookup. An unresolved itinerary defaults to the disrupted fixture. Repeated calls reuse the case ID and can report issuance again without demonstrating a new or externally fulfilled action.

**Affected claims:** action-compensation, control-fixture-grounding, ev-44a1c68ec8b29f6c51f85b3dc40cccfb, function-compensation, workflow-compensation
**Evidence IDs:** ev-0d7e6a3e9c3e7dc0d26d3301aaead023, ev-44a1c68ec8b29f6c51f85b3dc40cccfb, ev-97f1c16f092f47e58404f9c02a1562e4, ev-bff22221f4406ad7740482728f22a73e, ev-d77ca8ce46314979c69030b64b55d4b2
**Source references:** source-66, source-67, source-69, source-72, source-73, source-74, source-75
**Human review:** Test missing, mismatched and stale booking context, repeated calls and changed reasons; obtain any eligibility, identity and fulfillment requirements.

### Disruption support and mock compensation — Thread item threshold is not a strict cap

The source checks the 80-item threshold before starting a streaming request; it does not establish a strict maximum of 80 stored items because a permitted turn can add multiple items. The run-rate accounting is database-wide, and sharing and effective deployment limits remain configuration-dependent.

**Affected claims:** control-resource-limits
**Evidence IDs:** ev-0d7e6a3e9c3e7dc0d26d3301aaead023, ev-ddf367d8b2e1171a3e77f6c9d7d97b29
**Source references:** source-70, source-72, source-74
**Human review:** Test a multi-item turn near the threshold and verify worker database and lock topology, provider quotas and deadline behavior.


## Human review queue

Confirm all proposed corrections and verify deployment, permissions, and effectiveness. Model-supported items are not human verified.
- Travel information and baggage assistance / action-hosted-widget: supported; no evidence linked — Verify the deployed script version, loading behavior and browser data flows.
- Travel information and baggage assistance / control-test-and-build: supported; no evidence linked — Obtain run results and artifact provenance for the assessed revision, plus branch and environment protection settings.
- Seat selection and special services / action-hosted-widget: supported; no evidence linked — Verify the deployed script origin, loading behavior and applicable data-handling arrangements.
- Seat selection and special services / action-seat-map: needs correction; no evidence linked — Review map requests that switch bookings or legs, including interrupted turns, and document the resulting context changes.
- Seat selection and special services / control-test-and-build: supported; no evidence linked — Obtain CI and live-smoke run results, tested revision, branch protections and deployed artifact provenance.
- Verify the deployed script version, loading behavior and browser data flows. — claims: action-hosted-widget
- Obtain deployed model configuration and end-to-end stream and failure-ordering results. — claims: action-model-stream
- Review representative baggage queries, including damaged-bag and ambiguous requests, and obtain evaluation results and disclosures. — claims: action-policy-baggage
- Verify effective storage, retention and deletion settings, and obtain interruption and recovery test results. — claims: action-state-store
- Amend the capability and workflow links; test ambiguous location mentions, existing-booking preservation, and status-only requests that encounter a disruption. — claims: action-trip-status-options
- Map and evaluate the status-to-booking handoff, including status-only requests and ambiguous inputs; obtain the intended authority boundary. — claims: control-agent-tool-scope
- Obtain parser boundary-test results and verify that the deployed proxy sends information requests through this handler. — claims: control-chat-validation
- Review the actual data inventory, recipients, retention, and redaction tests for information conversations and shared state. — claims: control-context-filter
- Test unknown and unmatched queries and verify user-facing fixture disclosures and authoritative-data boundaries. — claims: control-fixture-grounding
- Obtain evaluations for false refusals, ambiguous travel requests, classifier failures and event ordering across handoffs. — claims: control-input-guardrails
- Verify effective model versions and tracing settings and obtain evidence of drift monitoring. — claims: control-model-configuration
- Verify deployed worker, database and lock topology, limit-exceedance behavior, provider quotas and stop procedures. — claims: control-resource-limits
- Review deployed access controls, proxy trust, HTTPS, cookie behavior and cross-session isolation test results. — claims: control-session-access
- Obtain run results and artifact provenance for the assessed revision, plus branch and environment protection settings. — claims: control-test-and-build
- Obtain disconnect, cancellation and client-reconnect results, including what recipients see before rollback. — claims: control-turn-containment
- Obtain network exposure, provider quotas and alerts, database topology, usage history and a tested consumption-stop procedure. — claims: ev-0d7e6a3e9c3e7dc0d26d3301aaead023
- Obtain end-to-end classifier evaluations and client-side records for delayed, failed and refused runs. — claims: ev-97f1c16f092f47e58404f9c02a1562e4
- Determine which data can enter information conversations through shared state, and verify access, retention and redaction controls. — claims: ev-bf191b88216dbd9bde52ac7a23aed66c
- Verify intended audience and simulation disclosures; obtain governance and correction procedures for any real travel guidance. — claims: ev-bff22221f4406ad7740482728f22a73e
- Obtain interruption and reconnect test results, receipt semantics and the process for correcting apparently completed information or follow-on actions. — claims: ev-ca641158553a8fe3e86ef63977f51a7e
- Obtain retention requirements, effective storage and backup configuration, cascade-deletion behavior and restoration evidence. — claims: ev-ddf367d8b2e1171a3e77f6c9d7d97b29
- Add the downstream route and its authority limitation; evaluate whether status-only requests can trigger unintended mock changes. — claims: function-travel-information
- Extend the workflow map to include booking handoff, repeated calls and shared-state effects; test status-only, ambiguous and repeated requests, and verify deployed stop and recovery behavior. — claims: workflow-information
- Verify the deployed model configuration, provider limits, and client-visible event ordering during failures. — claims: action-model-stream
- Review and test repeated rebooking, including switching alternatives after seat or special-service changes; obtain the intended preservation and recovery rules. — claims: action-rebook
- Test ambiguous, unmatched and stale-context requests; determine whether fixture inference and its disclosure are acceptable for the intended audience. — claims: action-trip-status-options
- Review the handoff graph and evaluate whether rebooking requires a separately enforced authority boundary. — claims: control-agent-tool-scope
- Obtain fixture governance and test results for unknown flights, unmatched routes and booking fallbacks; verify intended disclosures. — claims: control-fixture-grounding
- Verify deployed worker topology, shared database and lock paths, effective quotas, billing alerts and the operational stop procedure. — claims: control-resource-limits
- Obtain network access configuration, provider quotas and alerts, worker topology and usage history; verify how access and spending can be stopped. — claims: ev-0d7e6a3e9c3e7dc0d26d3301aaead023
- Obtain the approved rebooking authority and consent rules, integration boundaries, identity controls and reversal procedures. — claims: ev-6e8c35e5b6434c49683ea0137e2fc3bb
- Obtain evaluations of mixed-intent and legitimate disruption requests, false refusals, recovery paths and client-visible events under guardrail failures. — claims: ev-97f1c16f092f47e58404f9c02a1562e4
- Test repeated and changed-alternative bookings after seat or special-service updates, and obtain reconciliation and correction procedures. — claims: ev-d77ca8ce46314979c69030b64b55d4b2
- Verify actual integration boundaries, customer-facing simulation disclosures and any cancellation or rebooking reconciliation process. — claims: function-booking
- Verify the intended audience, visibility of fixture disclosures and governance for any authoritative flight or policy data. — claims: function-travel-information
- Trace both direct and flight-specialist routes; test repeat rebooking after seat or special-service changes and confirm expected state preservation. — claims: workflow-rebooking
- Test repeated cancellation and switching between bookings and legs; verify intended consent, state and user-facing disclosure requirements. — claims: action-cancel
- Obtain cancellation-specific stream interruption and classifier evaluation results, effective model settings, and evidence of client receipt and retention. — claims: action-model-stream
- Review the configured handoff graph and obtain cancellation routing and prompt-adherence evaluations for the assessed revision. — claims: control-agent-tool-scope
- Obtain approved cancellation consent rules and test cases for supplied identifiers, explicit consent, stale confirmation and incorrect pairs. — claims: control-approval-guidance
- Review cancellation tests for duplicate keys, mismatched pairs and previously modified itineraries; obtain execution results for the assessed revision. — claims: control-booking-pair
- Verify effective worker topology, shared storage and lock configuration, rate-limit behavior, provider quotas and cancellation-path availability when limits are reached. — claims: control-resource-limits
- Obtain network reachability, access controls, database-sharing topology, provider quotas, billing alerts and a tested procedure for stopping consumption. — claims: ev-0d7e6a3e9c3e7dc0d26d3301aaead023
- Obtain the approved cancellation authority and consent rules, actual integration boundary, identity controls and recovery procedures; evaluate ambiguous and stale confirmations. — claims: ev-6e8c35e5b6434c49683ea0137e2fc3bb
- Obtain repeated-request and cross-workflow state tests, simulation disclosures, any integration and reconciliation evidence, and the cancellation recovery process. — claims: ev-76c746f55c9a48d5670e0fb8e1e643d8
- Obtain cancellation-specific false-positive and false-negative evaluations, failure-ordering tests, effective model configuration and client-receipt evidence. — claims: ev-97f1c16f092f47e58404f9c02a1562e4
- Verify the deployed integration boundary and obtain cancellation disclosures and reconciliation evidence for any actual service. — claims: function-booking
- Add the shared state and failure-boundary relationships; test repeated cancellations, active-booking changes and interrupted streams. Obtain deployment-specific stop, reconciliation and disclosure procedures. — claims: workflow-cancellation
- Verify the deployed script origin, loading behavior and applicable data-handling arrangements. — claims: action-hosted-widget
- Obtain effective model configuration and end-to-end stream, guardrail and provider-usage results for the deployed version. — claims: action-model-stream
- Review map requests that switch bookings or legs, including interrupted turns, and document the resulting context changes. — claims: action-seat-map
- Obtain typed-seat and repeat-request test results and confirm any actual inventory integration. — claims: action-seat-update
- Verify service-request fulfillment and inventory integrations, and test unavailable seats and repeated requests. — claims: action-special-service
- Verify deployed storage, deletion and recovery settings, and test interruption after a response has been sent. — claims: action-state-store
- Review the deployed agent graph and evaluate seating handoffs, tool selection and context-dependent instructions. — claims: control-agent-tool-scope
- Verify the approved seat-change authority boundary and test both visual and typed paths against it. — claims: control-approval-guidance
- Obtain booking-pair validation test results and identify any separate identity and authorization controls. — claims: control-booking-pair
- Verify deployed parser routing and obtain boundary and malformed-request test results. — claims: control-chat-validation
- Review actual recipients, retention and redaction tests for seating context and event data. — claims: control-context-filter
- Obtain seating-specific false-positive and false-negative evaluations, including legitimate assistance requests and failure-ordering tests. — claims: control-input-guardrails
- Verify effective models and tracing settings and obtain evidence of model-change monitoring. — claims: control-model-configuration
- Verify worker topology, effective limits, provider quotas and stop procedures, and obtain limit-exceedance test results. — claims: control-resource-limits
- Obtain inventory-test results and assess stale maps, dynamic assignments and special-service availability against any real inventory source. — claims: control-seat-inventory
- Verify deployed access controls, proxy trust, HTTPS, database permissions and cross-session isolation tests. — claims: control-session-access
- Obtain CI and live-smoke run results, tested revision, branch protections and deployed artifact provenance. — claims: control-test-and-build
- Obtain interruption and reconnect test results covering seat changes before and after stream delivery. — claims: control-turn-containment
- Obtain network access, worker topology, provider quotas, billing alerts and a tested consumption-stop procedure. — claims: ev-0d7e6a3e9c3e7dc0d26d3301aaead023
- Obtain approved seat-change consent rules, actual integration boundaries, identity controls and reversal procedures. — claims: ev-6e8c35e5b6434c49683ea0137e2fc3bb
- Obtain special-service mandate, inventory and fulfillment integration evidence, test results and an escalation process for unavailable assistance. — claims: ev-8d64a94f1072a3de1992ab8cd8668f25
- Obtain client-observed event-ordering tests and representative classifier evaluations, including rejected legitimate seating requests. — claims: ev-97f1c16f092f47e58404f9c02a1562e4
- Obtain a seating-data inventory, recipient and retention model, redaction tests and provider/browser data-handling terms. — claims: ev-bf191b88216dbd9bde52ac7a23aed66c
- Obtain interruption, reconnect and duplicate-request test results for seat changes and document user-visible recovery. — claims: ev-ca641158553a8fe3e86ef63977f51a7e
- Obtain retention requirements, deployed backup settings and restoration tests, including dependent records. — claims: ev-ddf367d8b2e1171a3e77f6c9d7d97b29
- Test special-service requests followed by replacement of the same connection, and verify whether transfer, reconfirmation or escalation is required. — claims: function-seating
- Review cross-workflow handoffs and test rebooking after special-service seating, including disclosure and recovery when assistance is not carried forward. — claims: workflow-seating
- Test missing, mismatched and stale booking context, repeated calls and changed reasons; obtain any eligibility, identity and fulfillment requirements. — claims: action-compensation
- Review effective provider configuration and capture client-visible event ordering during classifier failure, disconnect and interrupted compensation responses. — claims: action-model-stream
- Obtain policy ownership, disclosure wording and evaluation results for compensation questions that overlap baggage terms. — claims: action-policy-baggage
- Review the approved authority boundary and test direct compensation calls, handoffs and misrouted requests against it. — claims: control-agent-tool-scope
- Test compensation with absent and conflicting trip details and obtain the authoritative eligibility and escalation rules. — claims: control-fixture-grounding
- Test a multi-item turn near the threshold and verify worker database and lock topology, provider quotas and deadline behavior. — claims: control-resource-limits
- Obtain network access rules, provider quotas and billing alerts, worker topology and a tested procedure for stopping consumption. — claims: ev-0d7e6a3e9c3e7dc0d26d3301aaead023
- Obtain fulfillment and reconciliation design, disclosures and intended authority; test repeated calls and calls with missing, wrong or stale trip context. — claims: ev-44a1c68ec8b29f6c51f85b3dc40cccfb
- Obtain end-to-end evaluations for mixed and legitimate disruption requests, classifier failures and client-visible stream ordering, including recovery after refusal. — claims: ev-97f1c16f092f47e58404f9c02a1562e4
- Obtain intended audience and simulation disclosures, policy ownership, and correction or escalation procedures for misleading guidance. — claims: ev-bff22221f4406ad7740482728f22a73e
- Confirm the intended eligibility and identity boundary and test missing, stale, conflicting and repeated compensation requests. — claims: function-compensation
- Map all compensation entry and handoff routes; test missing and stale context, duplicate requests, interruption and recovery; obtain deployment stop and fulfillment procedures. — claims: workflow-compensation

## Source references

- source-1: repo-cd55624c2a1f / python-backend/airline/agents.py lines 1–241; SHA-256 2353ee8507f3911c341f2e19b60944bf51c25ea8702a61d677182516e47460a0
- source-2: repo-cd55624c2a1f / python-backend/airline/tools.py lines 1–400; SHA-256 28fa710ba7f14cf6c697b6dea70a53ac0fa8a1873acfc234964b25c3b6305c62
- source-3: repo-cd55624c2a1f / python-backend/server.py lines 1–400; SHA-256 f0c3302d98eb2b5bee1fb731ba4a16b0e8a9176b950ad9333519e73d262c2e10
- source-4: repo-cd55624c2a1f / python-backend/main.py lines 1–400; SHA-256 8d31b7fabbc5b9638965bb1b271182c33ed9cc56c9742c9e646076bc59d4c028
- source-5: repo-cd55624c2a1f / python-backend/sqlite\_store.py lines 1–306; SHA-256 0d2abb458eff84db2d4f09d3f98093dec130d0c732174ee110467f3ccceaa7bd
- source-6: repo-cd55624c2a1f / python-backend/airline/context.py lines 1–104; SHA-256 2c7495389ae2248e5800e99a859cb9c1ef196ac8432beeede6eaafddc241b9c2
- source-7: repo-cd55624c2a1f / python-backend/airline/guardrails.py lines 1–93; SHA-256 7ec99e83708125d8f03ce371faaf25aa8224003f24039ca1db533165317dc205
- source-8: repo-cd55624c2a1f / python-backend/airline/models.py lines 1–18; SHA-256 4e96f830846c5e1b34ca20a85524b83090110b9cda9fcd09fd6f056de80ae1b3
- source-9: repo-cd55624c2a1f / python-backend/chat\_requests.py lines 1–83; SHA-256 2503ff6444d3fe8559cba01c2990ecb47eb17f42dc5ecbfbb8bf258ac5931f73
- source-10: repo-cd55624c2a1f / ui/components/chatkit-panel.tsx lines 1–190; SHA-256 551903a4cf8dec1e19448ccb8f3e9d300a00093c3d6c07fd0009c57f142c0ee2
- source-11: repo-cd55624c2a1f / .github/workflows/ci.yml lines 1–99; SHA-256 da09e38b1a47bfb217e6cfba769a456905184196e157a9980325c5f2082fb177
- source-12: repo-cd55624c2a1f / .github/workflows/live.yml lines 1–44; SHA-256 fc011fb93231d70ac5a2354d1d8c88bc16f8fb4723106b2eebe175dd31e105ec
- source-13: repo-cd55624c2a1f / README.md lines 1–175; SHA-256 94c9027f523ebab84173ca9f709faa7cb9aacf39d9118662fc719b8c840e790c
- source-14: repo-cd55624c2a1f / python-backend/server.py lines 401–557; SHA-256 f0c3302d98eb2b5bee1fb731ba4a16b0e8a9176b950ad9333519e73d262c2e10
- source-15: repo-cd55624c2a1f / python-backend/airline/demo\_data.py lines 1–165; SHA-256 d5c6828c55bf337da2feb6106ed7d79b5173345b251e0493f9ddcde727bf5bc0
- source-16: repo-cd55624c2a1f / ui/app/page.tsx lines 1–95; SHA-256 be265be372a58b5c1a673c522bb9ff9e8db5c2cb81ac431cbe24b54e806c10a4
- source-17: repo-cd55624c2a1f / python-backend/tests/test\_faq\_routing.py lines 1–95; SHA-256 6b566212f8cb1ede89f0522ebcbad44dccf6ced69d67acaed41787e125686072
- source-18: repo-cd55624c2a1f / python-backend/airline/tools.py lines 1–400; SHA-256 28fa710ba7f14cf6c697b6dea70a53ac0fa8a1873acfc234964b25c3b6305c62
- source-19: repo-cd55624c2a1f / python-backend/airline/agents.py lines 1–241; SHA-256 2353ee8507f3911c341f2e19b60944bf51c25ea8702a61d677182516e47460a0
- source-20: repo-cd55624c2a1f / python-backend/airline/guardrails.py lines 1–93; SHA-256 7ec99e83708125d8f03ce371faaf25aa8224003f24039ca1db533165317dc205
- source-21: repo-cd55624c2a1f / python-backend/main.py lines 1–400; SHA-256 8d31b7fabbc5b9638965bb1b271182c33ed9cc56c9742c9e646076bc59d4c028
- source-22: repo-cd55624c2a1f / python-backend/server.py lines 1–400; SHA-256 f0c3302d98eb2b5bee1fb731ba4a16b0e8a9176b950ad9333519e73d262c2e10
- source-23: repo-cd55624c2a1f / README.md lines 1–175; SHA-256 94c9027f523ebab84173ca9f709faa7cb9aacf39d9118662fc719b8c840e790c
- source-24: repo-cd55624c2a1f / python-backend/airline/demo\_data.py lines 1–165; SHA-256 d5c6828c55bf337da2feb6106ed7d79b5173345b251e0493f9ddcde727bf5bc0
- source-25: repo-cd55624c2a1f / python-backend/sqlite\_store.py lines 1–306; SHA-256 0d2abb458eff84db2d4f09d3f98093dec130d0c732174ee110467f3ccceaa7bd
- source-26: repo-cd55624c2a1f / python-backend/server.py lines 401–557; SHA-256 f0c3302d98eb2b5bee1fb731ba4a16b0e8a9176b950ad9333519e73d262c2e10
- source-27: repo-cd55624c2a1f / python-backend/airline/tools.py lines 401–432; SHA-256 28fa710ba7f14cf6c697b6dea70a53ac0fa8a1873acfc234964b25c3b6305c62
- source-28: repo-cd55624c2a1f / python-backend/airline/context.py lines 1–104; SHA-256 2c7495389ae2248e5800e99a859cb9c1ef196ac8432beeede6eaafddc241b9c2
- source-29: repo-cd55624c2a1f / python-backend/chat\_requests.py lines 1–83; SHA-256 2503ff6444d3fe8559cba01c2990ecb47eb17f42dc5ecbfbb8bf258ac5931f73
- source-30: repo-cd55624c2a1f / python-backend/tests/test\_inventory.py lines 1–120; SHA-256 860d194a41bcb3efeeaa1548f7e2efe3e6e27c0d5bc307bcde63e3dbf37ff84b
- source-31: repo-cd55624c2a1f / python-backend/tests/test\_stream.py lines 1–321; SHA-256 2d1866aac143b9cb2e37d76d5b006744191efbe374bf4c4dccf5046f8a6d0254
- source-32: repo-cd55624c2a1f / python-backend/airline/agents.py lines 1–241; SHA-256 2353ee8507f3911c341f2e19b60944bf51c25ea8702a61d677182516e47460a0
- source-33: repo-cd55624c2a1f / python-backend/airline/tools.py lines 1–400; SHA-256 28fa710ba7f14cf6c697b6dea70a53ac0fa8a1873acfc234964b25c3b6305c62
- source-34: repo-cd55624c2a1f / python-backend/airline/demo\_data.py lines 1–165; SHA-256 d5c6828c55bf337da2feb6106ed7d79b5173345b251e0493f9ddcde727bf5bc0
- source-35: repo-cd55624c2a1f / python-backend/server.py lines 1–400; SHA-256 f0c3302d98eb2b5bee1fb731ba4a16b0e8a9176b950ad9333519e73d262c2e10
- source-36: repo-cd55624c2a1f / python-backend/main.py lines 1–400; SHA-256 8d31b7fabbc5b9638965bb1b271182c33ed9cc56c9742c9e646076bc59d4c028
- source-37: repo-cd55624c2a1f / python-backend/airline/guardrails.py lines 1–93; SHA-256 7ec99e83708125d8f03ce371faaf25aa8224003f24039ca1db533165317dc205
- source-38: repo-cd55624c2a1f / README.md lines 1–175; SHA-256 94c9027f523ebab84173ca9f709faa7cb9aacf39d9118662fc719b8c840e790c
- source-39: repo-cd55624c2a1f / python-backend/sqlite\_store.py lines 1–306; SHA-256 0d2abb458eff84db2d4f09d3f98093dec130d0c732174ee110467f3ccceaa7bd
- source-40: repo-cd55624c2a1f / python-backend/airline/tools.py lines 401–432; SHA-256 28fa710ba7f14cf6c697b6dea70a53ac0fa8a1873acfc234964b25c3b6305c62
- source-41: repo-cd55624c2a1f / python-backend/server.py lines 401–557; SHA-256 f0c3302d98eb2b5bee1fb731ba4a16b0e8a9176b950ad9333519e73d262c2e10
- source-42: repo-cd55624c2a1f / python-backend/airline/context.py lines 1–104; SHA-256 2c7495389ae2248e5800e99a859cb9c1ef196ac8432beeede6eaafddc241b9c2
- source-43: repo-cd55624c2a1f / python-backend/chat\_requests.py lines 1–83; SHA-256 2503ff6444d3fe8559cba01c2990ecb47eb17f42dc5ecbfbb8bf258ac5931f73
- source-44: repo-cd55624c2a1f / python-backend/airline/models.py lines 1–18; SHA-256 4e96f830846c5e1b34ca20a85524b83090110b9cda9fcd09fd6f056de80ae1b3
- source-45: repo-cd55624c2a1f / ui/components/chatkit-panel.tsx lines 1–190; SHA-256 551903a4cf8dec1e19448ccb8f3e9d300a00093c3d6c07fd0009c57f142c0ee2
- source-46: repo-cd55624c2a1f / python-backend/airline/tools.py lines 1–400; SHA-256 28fa710ba7f14cf6c697b6dea70a53ac0fa8a1873acfc234964b25c3b6305c62
- source-47: repo-cd55624c2a1f / python-backend/airline/agents.py lines 1–241; SHA-256 2353ee8507f3911c341f2e19b60944bf51c25ea8702a61d677182516e47460a0
- source-48: repo-cd55624c2a1f / python-backend/server.py lines 1–400; SHA-256 f0c3302d98eb2b5bee1fb731ba4a16b0e8a9176b950ad9333519e73d262c2e10
- source-49: repo-cd55624c2a1f / python-backend/main.py lines 1–400; SHA-256 8d31b7fabbc5b9638965bb1b271182c33ed9cc56c9742c9e646076bc59d4c028
- source-50: repo-cd55624c2a1f / python-backend/sqlite\_store.py lines 1–306; SHA-256 0d2abb458eff84db2d4f09d3f98093dec130d0c732174ee110467f3ccceaa7bd
- source-51: repo-cd55624c2a1f / ui/components/chatkit-panel.tsx lines 1–190; SHA-256 551903a4cf8dec1e19448ccb8f3e9d300a00093c3d6c07fd0009c57f142c0ee2
- source-52: repo-cd55624c2a1f / python-backend/airline/guardrails.py lines 1–93; SHA-256 7ec99e83708125d8f03ce371faaf25aa8224003f24039ca1db533165317dc205
- source-53: repo-cd55624c2a1f / python-backend/chat\_requests.py lines 1–83; SHA-256 2503ff6444d3fe8559cba01c2990ecb47eb17f42dc5ecbfbb8bf258ac5931f73
- source-54: repo-cd55624c2a1f / python-backend/airline/context.py lines 1–104; SHA-256 2c7495389ae2248e5800e99a859cb9c1ef196ac8432beeede6eaafddc241b9c2
- source-55: repo-cd55624c2a1f / .github/workflows/ci.yml lines 1–99; SHA-256 da09e38b1a47bfb217e6cfba769a456905184196e157a9980325c5f2082fb177
- source-56: repo-cd55624c2a1f / .github/workflows/live.yml lines 1–44; SHA-256 fc011fb93231d70ac5a2354d1d8c88bc16f8fb4723106b2eebe175dd31e105ec
- source-57: repo-cd55624c2a1f / python-backend/airline/models.py lines 1–18; SHA-256 4e96f830846c5e1b34ca20a85524b83090110b9cda9fcd09fd6f056de80ae1b3
- source-58: repo-cd55624c2a1f / python-backend/tests/test\_inventory.py lines 1–120; SHA-256 860d194a41bcb3efeeaa1548f7e2efe3e6e27c0d5bc307bcde63e3dbf37ff84b
- source-59: repo-cd55624c2a1f / python-backend/airline/demo\_data.py lines 1–165; SHA-256 d5c6828c55bf337da2feb6106ed7d79b5173345b251e0493f9ddcde727bf5bc0
- source-60: repo-cd55624c2a1f / README.md lines 1–175; SHA-256 94c9027f523ebab84173ca9f709faa7cb9aacf39d9118662fc719b8c840e790c
- source-61: repo-cd55624c2a1f / python-backend/server.py lines 401–557; SHA-256 f0c3302d98eb2b5bee1fb731ba4a16b0e8a9176b950ad9333519e73d262c2e10
- source-62: repo-cd55624c2a1f / python-backend/airline/tools.py lines 401–432; SHA-256 28fa710ba7f14cf6c697b6dea70a53ac0fa8a1873acfc234964b25c3b6305c62
- source-63: repo-cd55624c2a1f / python-backend/airline/seats.py lines 1–61; SHA-256 fd4bc2965d16819130021d0bf6d2bcc8e2b8fbfd5cabd684a60b4b401a9ca67e
- source-64: repo-cd55624c2a1f / ui/components/seat-map.tsx lines 1–119; SHA-256 8d0c2b00750ff9851a9b9b32cad30bea47e64b41c40b358297ab74de78d57a77
- source-65: repo-cd55624c2a1f / python-backend/test\_seat\_changes.py lines 1–180; SHA-256 fea716c19a80c2a13cb247e1dbe886db396529736e994445615e7f54e43801e7
- source-66: repo-cd55624c2a1f / python-backend/airline/tools.py lines 1–400; SHA-256 28fa710ba7f14cf6c697b6dea70a53ac0fa8a1873acfc234964b25c3b6305c62
- source-67: repo-cd55624c2a1f / python-backend/airline/agents.py lines 1–241; SHA-256 2353ee8507f3911c341f2e19b60944bf51c25ea8702a61d677182516e47460a0
- source-68: repo-cd55624c2a1f / python-backend/airline/guardrails.py lines 1–93; SHA-256 7ec99e83708125d8f03ce371faaf25aa8224003f24039ca1db533165317dc205
- source-69: repo-cd55624c2a1f / python-backend/server.py lines 1–400; SHA-256 f0c3302d98eb2b5bee1fb731ba4a16b0e8a9176b950ad9333519e73d262c2e10
- source-70: repo-cd55624c2a1f / python-backend/main.py lines 1–400; SHA-256 8d31b7fabbc5b9638965bb1b271182c33ed9cc56c9742c9e646076bc59d4c028
- source-71: repo-cd55624c2a1f / README.md lines 1–175; SHA-256 94c9027f523ebab84173ca9f709faa7cb9aacf39d9118662fc719b8c840e790c
- source-72: repo-cd55624c2a1f / python-backend/sqlite\_store.py lines 1–306; SHA-256 0d2abb458eff84db2d4f09d3f98093dec130d0c732174ee110467f3ccceaa7bd
- source-73: repo-cd55624c2a1f / python-backend/airline/context.py lines 1–104; SHA-256 2c7495389ae2248e5800e99a859cb9c1ef196ac8432beeede6eaafddc241b9c2
- source-74: repo-cd55624c2a1f / python-backend/server.py lines 401–557; SHA-256 f0c3302d98eb2b5bee1fb731ba4a16b0e8a9176b950ad9333519e73d262c2e10
- source-75: repo-cd55624c2a1f / python-backend/airline/demo\_data.py lines 1–165; SHA-256 d5c6828c55bf337da2feb6106ed7d79b5173345b251e0493f9ddcde727bf5bc0
- source-76: repo-cd55624c2a1f / python-backend/chat\_requests.py lines 1–83; SHA-256 2503ff6444d3fe8559cba01c2990ecb47eb17f42dc5ecbfbb8bf258ac5931f73
- source-77: repo-cd55624c2a1f / ui/components/chatkit-panel.tsx lines 1–190; SHA-256 551903a4cf8dec1e19448ccb8f3e9d300a00093c3d6c07fd0009c57f142c0ee2

Detailed per-claim results and all recorded evidence IDs are in review.json. Unmapped claims require separate human review.
