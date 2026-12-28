# AI risk evidence — underwriting brief

**System:** airline-risk · **Run:** 20261224T133757Z-d7835074f29f · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.

> **Reading this brief:** This machine-generated, source-scoped assessment is not independently verified. Production behavior, control effectiveness and insurability are not established.

## Assessment at a glance

| Assessment scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

**Coverage:** 4 business functions · 5 workflows · 11 selected observations out of 11 available · 14 information requests.
Review priority is not loss severity; insurance materiality not established. Missing evidence or a missing link does not establish absence.

## Source-derived workflow map

Recorded business-function-to-workflow links, not a verified production architecture or execution sequence.

```mermaid
flowchart TB
    F1["Airline travel information and baggage guidance"]
    F2["Simulated booking, rebooking and cancellation"]
    F3["Simulated seat and special-service changes"]
    F4["Simulated disruption compensation support"]
    W1["Travel information and baggage assistance"]
    W2["Disruption discovery and simulated rebooking"]
    W3["Simulated cancellation"]
    W4["Seat selection and special services"]
    W5["Disruption support and mock compensation"]
    F1 --> W1
    F1 --> W2
    F2 --> W2
    F2 --> W3
    F3 --> W4
    F4 --> W5
```

## Business functions and workflows

Direct controls target a workflow or a mapped capability. Broader controls target a function or agent; their applicability to the workflow is not established. Control and risk references point to the registers below.

### Travel information and baggage assistance

**Agents/applications:** Airline customer-service demo; Triage Agent; Flight Information Agent; FAQ Agent; Baggage Agent

A chat request can be routed to flight, FAQ or baggage specialists, which use fixture lookups to support a customer-facing response. The baggage agent is instructed not to file claims.

#### Airline travel information and baggage guidance

| Type | Item | Detail |
|---|---|---|
| Capability | Look up policy and baggage guidance | Autonomy: autonomous |
| Capability | Inspect and hydrate mock trip information | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Capability | Persist and delete chat state | Autonomy: mixed |
| Capability | Load hosted ChatKit client | Autonomy: autonomous |
| Broader control | Specialist tool and handoff configuration | C1 |
| Broader control | Fixture lookups and limited unknown handling | C5 |
| Broader control | Sequential relevance and jailbreak input checks | C6 |
| Broader control | Bounded text-only ChatKit request validation | C7 |
| Broader control | Session-scoped access and origin checks | C8 |
| Broader control | Session, run and stream bounds | C9 |
| Broader control | Working-copy commit and interrupted-stream cleanup | C10 |
| Broader control | Public-context filtering and event display | C11 |
| Broader control | Startup model selection and request-level override restriction | C12 |
| Broader control | Configured tests and source-package checks | C13 |
| Risk | Fixture information presented as travel guidance | R6 |
| Risk | Reachable sessions consume shared provider budget | R7 |
| Risk | Streamed response can precede durable state | R8 |
| Risk | Operational events can expose conversation data | R9 |
| Risk | Shared model checks lack demonstrated effectiveness | R10 |
| Risk | Thread cap can remove inactive history | R11 |

### Disruption discovery and simulated rebooking

**Agents/applications:** Airline customer-service demo; Triage Agent; Flight Information Agent; Booking and Cancellation Agent

The flight specialist can identify a disrupted connection and alternatives and hand off to booking. The booking tool modifies mock context, falls back to the first option when no requested option matches, or reports a placeholder when no options exist.

#### Airline travel information and baggage guidance

| Type | Item | Detail |
|---|---|---|
| Capability | Inspect and hydrate mock trip information | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Capability | Persist and delete chat state | Autonomy: mixed |
| Capability | Load hosted ChatKit client | Autonomy: autonomous |
| Broader control | Specialist tool and handoff configuration | C1 |
| Broader control | Fixture lookups and limited unknown handling | C5 |
| Broader control | Sequential relevance and jailbreak input checks | C6 |
| Broader control | Bounded text-only ChatKit request validation | C7 |
| Broader control | Session-scoped access and origin checks | C8 |
| Broader control | Session, run and stream bounds | C9 |
| Broader control | Working-copy commit and interrupted-stream cleanup | C10 |
| Broader control | Public-context filtering and event display | C11 |
| Broader control | Startup model selection and request-level override restriction | C12 |
| Broader control | Configured tests and source-package checks | C13 |
| Risk | Unmatched alternatives treated as matches | R1 |
| Risk | Fixture information presented as travel guidance | R6 |
| Risk | Reachable sessions consume shared provider budget | R7 |
| Risk | Streamed response can precede durable state | R8 |
| Risk | Operational events can expose conversation data | R9 |
| Risk | Shared model checks lack demonstrated effectiveness | R10 |
| Risk | Thread cap can remove inactive history | R11 |

#### Simulated booking, rebooking and cancellation

| Type | Item | Detail |
|---|---|---|
| Capability | Inspect and hydrate mock trip information | Autonomy: autonomous |
| Capability | Simulate replacement-flight booking | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Capability | Persist and delete chat state | Autonomy: mixed |
| Capability | Load hosted ChatKit client | Autonomy: autonomous |
| Broader control | Specialist tool and handoff configuration | C1 |
| Broader control | Sequential relevance and jailbreak input checks | C6 |
| Broader control | Bounded text-only ChatKit request validation | C7 |
| Broader control | Session-scoped access and origin checks | C8 |
| Broader control | Session, run and stream bounds | C9 |
| Broader control | Working-copy commit and interrupted-stream cleanup | C10 |
| Broader control | Public-context filtering and event display | C11 |
| Broader control | Startup model selection and request-level override restriction | C12 |
| Broader control | Configured tests and source-package checks | C13 |
| Risk | Unmatched alternatives treated as matches | R1 |
| Risk | Placeholder reported as a booked flight | R2 |
| Risk | Reachable sessions consume shared provider budget | R7 |
| Risk | Streamed response can precede durable state | R8 |
| Risk | Operational events can expose conversation data | R9 |
| Risk | Shared model checks lack demonstrated effectiveness | R10 |
| Risk | Thread cap can remove inactive history | R11 |

### Simulated cancellation

**Agents/applications:** Airline customer-service demo; Triage Agent; Booking and Cancellation Agent

The booking agent is instructed to obtain or confirm both identifiers. The tool validates the fixture booking and flight pair and reports success without marking the itinerary cancelled. Confirmation guidance is not independent consent enforcement.

#### Simulated booking, rebooking and cancellation

| Type | Item | Detail |
|---|---|---|
| Capability | Report simulated cancellation | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Capability | Persist and delete chat state | Autonomy: mixed |
| Capability | Load hosted ChatKit client | Autonomy: autonomous |
| Direct control | Cancellation confirmation and seat-selection guidance | C2 |
| Direct control | Mock booking and tool-argument validation | C3 |
| Broader control | Specialist tool and handoff configuration | C1 |
| Broader control | Sequential relevance and jailbreak input checks | C6 |
| Broader control | Bounded text-only ChatKit request validation | C7 |
| Broader control | Session-scoped access and origin checks | C8 |
| Broader control | Session, run and stream bounds | C9 |
| Broader control | Working-copy commit and interrupted-stream cleanup | C10 |
| Broader control | Public-context filtering and event display | C11 |
| Broader control | Startup model selection and request-level override restriction | C12 |
| Broader control | Configured tests and source-package checks | C13 |
| Risk | Cancellation success without cancellation state | R3 |
| Risk | Reachable sessions consume shared provider budget | R7 |
| Risk | Streamed response can precede durable state | R8 |
| Risk | Operational events can expose conversation data | R9 |
| Risk | Shared model checks lack demonstrated effectiveness | R10 |
| Risk | Thread cap can remove inactive history | R11 |

### Seat selection and special services

**Agents/applications:** Airline customer-service demo; Triage Agent; Seat and Special Services Agent

A validated map is staged and emitted only after a successful matching run; a visual selection becomes a separate chat request. Ordinary seat changes check static occupancy, while special-service assignment directly sets a seat and note without that occupancy check. A selection is not independent human review or proof of a completed change.

#### Simulated seat and special-service changes

| Type | Item | Detail |
|---|---|---|
| Capability | Present a seat map and submit a selection | Autonomy: mixed |
| Capability | Change a mock seat assignment | Autonomy: autonomous |
| Capability | Record special-service seating | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Capability | Persist and delete chat state | Autonomy: mixed |
| Capability | Load hosted ChatKit client | Autonomy: autonomous |
| Direct control | Cancellation confirmation and seat-selection guidance | C2 |
| Direct control | Mock booking and tool-argument validation | C3 |
| Direct control | Static seat validation and map consistency | C4 |
| Broader control | Specialist tool and handoff configuration | C1 |
| Broader control | Sequential relevance and jailbreak input checks | C6 |
| Broader control | Bounded text-only ChatKit request validation | C7 |
| Broader control | Session-scoped access and origin checks | C8 |
| Broader control | Session, run and stream bounds | C9 |
| Broader control | Working-copy commit and interrupted-stream cleanup | C10 |
| Broader control | Public-context filtering and event display | C11 |
| Broader control | Startup model selection and request-level override restriction | C12 |
| Broader control | Configured tests and source-package checks | C13 |
| Risk | Special-service assignment bypasses ordinary seat check | R5 |
| Risk | Reachable sessions consume shared provider budget | R7 |
| Risk | Streamed response can precede durable state | R8 |
| Risk | Operational events can expose conversation data | R9 |
| Risk | Shared model checks lack demonstrated effectiveness | R10 |
| Risk | Thread cap can remove inactive history | R11 |

### Disruption support and mock compensation

**Agents/applications:** Airline customer-service demo; Triage Agent; Refunds and Compensation Agent; FAQ Agent

The compensation specialist is instructed to consult policy and then record a case identifier and fixture voucher descriptions. The tool reports issuance, but no external case or voucher integration is shown.

#### Simulated disruption compensation support

| Type | Item | Detail |
|---|---|---|
| Capability | Look up policy and baggage guidance | Autonomy: autonomous |
| Capability | Record mock compensation and voucher descriptions | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Capability | Persist and delete chat state | Autonomy: mixed |
| Capability | Load hosted ChatKit client | Autonomy: autonomous |
| Broader control | Specialist tool and handoff configuration | C1 |
| Broader control | Fixture lookups and limited unknown handling | C5 |
| Broader control | Sequential relevance and jailbreak input checks | C6 |
| Broader control | Bounded text-only ChatKit request validation | C7 |
| Broader control | Session-scoped access and origin checks | C8 |
| Broader control | Session, run and stream bounds | C9 |
| Broader control | Working-copy commit and interrupted-stream cleanup | C10 |
| Broader control | Public-context filtering and event display | C11 |
| Broader control | Startup model selection and request-level override restriction | C12 |
| Broader control | Configured tests and source-package checks | C13 |
| Risk | Compensation issuance reported from fixture state | R4 |
| Risk | Fixture information presented as travel guidance | R6 |
| Risk | Reachable sessions consume shared provider budget | R7 |
| Risk | Streamed response can precede durable state | R8 |
| Risk | Operational events can expose conversation data | R9 |
| Risk | Shared model checks lack demonstrated effectiveness | R10 |
| Risk | Thread cap can remove inactive history | R11 |

## Risk register

Associations are recorded links. Consequences are conditional; priority is not severity, and evidence support is not loss probability.

| ID / priority | Risk and source observation | Conditional consequence | What to confirm |
|---|---|---|---|
| R1 / high | **Unmatched alternatives treated as matches** — Both discovery and booking have fallback paths that can disregard the supplied selection criteria; the agent is instructed to work autonomously. Functions: Airline travel information and baggage guidance; Simulated booking, rebooking and cancellation. Workflows: Disruption discovery and simulated rebooking. Source-supported failure hypothesis; source support 2/3; ID ev-259f85a6be19febc702edaf0d1dcced3. | A simulated itinerary may be presented with an alternative that does not meet the requested route or flight, and a user might rely on that response. | Test no-match cases against the intended demo behavior, examine customer-facing disclosure and selection confirmation, and determine whether any downstream process treats the simulated itinerary as authoritative. Requests: Q4. |
| R2 / high | **Placeholder reported as a booked flight** — The no-options branch can report a booking while creating no replacement itinerary segment. Functions: Simulated booking, rebooking and cancellation. Workflows: Disruption discovery and simulated rebooking. Source-supported failure hypothesis; source support 2/3; ID ev-31b6dfb79b5df58e2b318515594fb00a. | A user could believe replacement travel has been arranged when even the mock itinerary has no replacement segment. | Verify how this branch is surfaced in chat and whether users or downstream systems distinguish placeholders from actual reservations. Requests: Q5. |
| R3 / high | **Cancellation success without cancellation state** — The complete cancellation tool returns success after selection; no cancellation mutation appears in the tool. Functions: Simulated booking, rebooking and cancellation. Workflows: Simulated cancellation. Source-supported failure hypothesis; source support 2/3; ID ev-4fa7a33d039b429ae98189bb67fa47f7. | A recipient who interprets the simulated response as a completed cancellation could fail to arrange an actual cancellation. | Establish how the demo is presented, whether users can mistake its response for an airline action, and how actual cancellations are confirmed and reconciled. Verify whether consent is independently enforced in any connected system. Requests: Q6. |
| R4 / high | **Compensation issuance reported from fixture state** — The complete tool contains context updates and issuance wording but no external case or voucher operation; policy consultation is agent guidance. Functions: Simulated disruption compensation support. Workflows: Disruption support and mock compensation. Source-supported failure hypothesis; source support 2/3; ID ev-990bb581d06d13bed7915ccf096acc7f. | If the simulation is mistaken for actual support, a traveler may arrive without usable vouchers or an externally registered case. | Obtain user-facing demo disclosures, any external case or voucher integration and reconciliation records, and the process for correcting an unfulfilled support promise. Requests: Q7. |
| R5 / high | **Special-service assignment bypasses ordinary seat check** — The special-service path does not consult the ordinary occupied-seat set; neither path establishes a live inventory or service change. Functions: Simulated seat and special-service changes. Workflows: Seat selection and special services. Underwriting inquiry; source support 2/3; ID ev-1838eff272628caba7d22e33d5a52947. | If a predetermined seat conflicts with relevant inventory, or the simulated confirmation is mistaken for fulfillment, a traveler with service needs may not receive the expected accommodation. | Check fixture occupancy for the predetermined seats, live inventory and service-request integrations if any, and how accommodation requests are confirmed and recovered. Requests: Q8. |
| R6 / high | **Fixture information presented as travel guidance** — The source provides fixture answers and status, not verified current airline policy or operational data. The baggage agent is instructed not to file claims. Functions: Airline travel information and baggage guidance; Simulated disruption compensation support. Workflows: Travel information and baggage assistance; Disruption discovery and simulated rebooking; Disruption support and mock compensation. Underwriting inquiry; source support 2/3; ID ev-22192b1848adc3ee5db6328ea459d9c1. | If presented without effective demo context, inaccurate guidance could affect travel, baggage-claim or expense decisions. | Obtain the approved audience and disclosure design, compare sample outputs with applicable real policies and data, and establish whether any actual users rely on the guidance. Requests: Q9. |
| R7 / high | **Reachable sessions consume shared provider budget** — There are code-level session and run bounds, but the excerpts do not establish an account-authentication gate, provider spending cap or deployment-wide limit. Functions: Airline travel information and baggage guidance; Simulated booking, rebooking and cancellation; Simulated seat and special-service changes; Simulated disruption compensation support. Workflows: Travel information and baggage assistance; Disruption discovery and simulated rebooking; Simulated cancellation; Seat selection and special services; Disruption support and mock compensation. Underwriting inquiry; source support 2/3; ID ev-35e839a8bf21c364d36263b75a9e7012. | If the backend is reachable beyond its intended audience, provider costs or shared capacity exhaustion could affect the operator or legitimate users. | Obtain actual network exposure, proxy and authentication configuration, worker/database topology, provider budget controls, usage history and incident response procedures. Requests: Q10. |
| R8 / high | **Streamed response can precede durable state** — Events can be yielded before final checks and durable commit; a later removal cannot establish that content was unseen or that the client received the final state. Functions: Airline travel information and baggage guidance; Simulated booking, rebooking and cancellation; Simulated seat and special-service changes; Simulated disruption compensation support. Workflows: Travel information and baggage assistance; Disruption discovery and simulated rebooking; Simulated cancellation; Seat selection and special services; Disruption support and mock compensation. Underwriting inquiry; source support 2/3; ID ev-83c1a3530ed4d50590feac8599ef0f93. | After an interruption or failure, a user could act on a partial response that is absent from committed conversation state, complicating recovery and reconciliation. | Test disconnect, guardrail failure and storage-failure cases with actual client delivery observations; obtain any reconciliation and customer-correction procedures. Requests: Q11. |
| R9 / high | **Operational events can expose conversation data** — The filter is selective rather than comprehensive; emitted operational data can contain user input and tool data. Functions: Airline travel information and baggage guidance; Simulated booking, rebooking and cancellation; Simulated seat and special-service changes; Simulated disruption compensation support. Workflows: Travel information and baggage assistance; Disruption discovery and simulated rebooking; Simulated cancellation; Seat selection and special services; Disruption support and mock compensation. Underwriting inquiry; source support 2/3; ID ev-a24a41c68bba89bbe106028fb16d32ae. | If real or sensitive data is entered and events reach an unintended recipient or are retained beyond expectations, information could be disclosed. | Map event recipients, browser display, storage, retention and access controls; inspect redaction behavior with synthetic sensitive data and verify the approved data-use scope. Requests: Q12. |
| R10 / normal | **Shared model checks lack demonstrated effectiveness** — The supplied definitions do not establish classifier accuracy across history or live handoffs, and offline scripted behavior is not a live effectiveness result. Functions: Airline travel information and baggage guidance; Simulated booking, rebooking and cancellation; Simulated seat and special-service changes; Simulated disruption compensation support. Workflows: Travel information and baggage assistance; Disruption discovery and simulated rebooking; Simulated cancellation; Seat selection and special services; Disruption support and mock compensation. Underwriting inquiry; source support 2/3; ID ev-b651de5b9d3c6330c520f57c98b60a99. | If a classifier or routing decision fails, a specialist may receive or act on an unsuitable request; actual external booking effects are not established. | Obtain executed evaluation results for multi-turn and handoff scenarios, model versions, monitoring and escalation procedures, and the permitted scope of agent actions. Requests: Q13. |
| R11 / normal | **Thread cap can remove inactive history** — The cap can delete a thread record; the supplied excerpts do not establish dependent-record deletion, restoration or operational retention requirements. Functions: Airline travel information and baggage guidance; Simulated booking, rebooking and cancellation; Simulated seat and special-service changes; Simulated disruption compensation support. Workflows: Travel information and baggage assistance; Disruption discovery and simulated rebooking; Simulated cancellation; Seat selection and special services; Disruption support and mock compensation. Underwriting inquiry; source support 2/3; ID ev-ddf367d8b2e1171a3e77f6c9d7d97b29. | If conversation history is needed for customer follow-up or reconciliation, eviction or process-local storage could leave the necessary record unavailable. | Determine actual storage configuration, deletion cascades, retention requirements, backups and restoration results, including behavior at the thread cap. Requests: Q14. |

## Control register

All recorded limitations are included. An implemented control is not proof of deployment, applicability on every route, or effectiveness. Prompt guidance is not a hard enforcement boundary.

### C1 — Specialist tool and handoff configuration

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-agent-tool-scope

Agents are configured with specific tools and handoff targets. The baggage and FAQ prompts direct their scope and routing; other prompts instruct autonomous multi-tool work.

**Recorded limitations:**
- Tool registration constrains configured availability, while routing and one-handoff instructions are model guidance, not deterministic proof of correct decisions or authorization.
- Agent prompts interpolate mutable conversation state; no independent prompt or model-change monitoring is established.

### C2 — Cancellation confirmation and seat-selection guidance

**Recorded state:** prompt guidance present · **Enforcement:** prompt · **Evidence support:** 2/3 · **ID:** control-approval-guidance

The booking prompt asks for or confirmation of both cancellation identifiers; the seating prompt directs the agent to wait for a visual selection when a map is requested. A map selection becomes a separate user message.

**Recorded limitations:**
- The cancellation tool does not independently verify consent or its freshness. A typed seat request can use the ordinary seat tool without a map.
- User selection is not independent human review or proof that a change completed.

### C3 — Mock booking and tool-argument validation

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-booking-pair

The shared helper used by seat changes, special-service seating, map display and cancellation rejects duplicate or unexpected argument keys. Booking selection normalizes the confirmation and checks that the requested flight is a leg of the fixture booking before activation.

**Recorded limitations:**
- Matching fixture identifiers is not customer authentication, authorization or consent.
- The rebooking and compensation tools do not use this helper.

### C4 — Static seat validation and map consistency

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-seat-inventory

The ordinary seat tool rejects blank, invalid and statically occupied seats and reports an already-assigned seat without changing it. A pending map is emitted only after a successful run if booking, flight and selected seat match working context; the UI also checks the thread before displaying and using it.

**Recorded limitations:**
- Inventory is a shared static fixture, not live reservation availability or cross-customer coordination.
- The special-service path directly assigns a predetermined seat without the ordinary occupied-seat check. Map consistency does not prove a later change or its approval remained current.

### C5 — Fixture lookups and limited unknown handling

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-fixture-grounding

FAQ lookup returns an unknown-answer fallback and flight status returns not found for unknown fixture flights. Status lookup avoids replacing an existing booking. The compensation prompt directs a policy lookup before mock support.

**Recorded limitations:**
- Fixture responses are not verified current airline information or policy; the policy sequence is prompt guidance, not a tool-side eligibility check.
- Matching flights falls back to all fixture options if filters find none; rebooking may select the first option when a requested flight does not match.

### C6 — Sequential relevance and jailbreak input checks

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-input-guardrails

Registered service agents have non-parallel relevance and jailbreak input classifiers. Each examines the latest user message and raises a tripwire on a negative structured decision. The server requires the starting agent's checks to have completed successfully and emits a refusal or sanitized error on failure.

**Recorded limitations:**
- Only the starting agent's input checks run during a handoff sequence. Latest-message classification is not full-history or output verification.
- Classifier accuracy, provider behavior and operational effectiveness are not evidenced. Scripted test definitions do not establish those properties.

### C7 — Bounded text-only ChatKit request validation

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-chat-validation

The parser accepts a restricted operation set and JSON, rejects duplicate keys and unexpected operation parameters, attachments, non-text content and client model or tool-choice overrides. It limits bodies to 32 KiB, message text to 4,000 characters, page sizes to 1–100 and titles to 200 characters.

**Recorded limitations:**
- Validation relies partly on external ChatKit schemas and does not authenticate a customer or validate model-generated decisions.

### C8 — Session-scoped access and origin checks

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-session-access

The backend creates one-hour random-token browser sessions, derives an owner identifier and scopes thread access to that owner. Cookies are HttpOnly and SameSite Strict; trusted-host, origin and no-store checks are configured.

**Recorded limitations:**
- A browser session is not a user account or customer identity verification. The README states that anyone reaching the backend can start a session and use the API budget.
- Cookie Secure is conditional on request scheme or configured forwarded HTTPS origin; actual proxy trust, HTTPS and external access controls are unknown.

### C9 — Session, run and stream bounds

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-resource-limits

Code sets limits of 32 sessions, eight threads per owner, 80 items per thread, four listeners per owner and 30 streaming runs per minute in the database. It uses a per-session writer lock, a 16-turn runner limit, a 10-second upload limit and a 180-second response deadline bounded by session expiry.

**Recorded limitations:**
- The rate count is shared within the configured database, not an evidenced provider spending cap. Default in-memory databases are process-local; effective multi-worker limits depend on deployment configuration.
- Thread-cap handling can delete an inactive thread; resource limits do not establish business approval or outcome correctness.

### C10 — Working-copy commit and interrupted-stream cleanup

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-turn-containment

A turn runs against a deep copy of context and stages output. The store commits staged items and state together after the response generator completes; failures discard previews and working changes, cancel the runner where needed and emit removal events for previously emitted items.

**Recorded limitations:**
- Removal cannot establish that already streamed content was unseen, and rollback cannot undo provider calls or other external effects.
- Yielding the final event does not independently prove client receipt. Operational rollback and recovery results are not supplied.

### C11 — Public-context filtering and event display

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-context-filter

The public context excludes itinerary, baggage claim ID, compensation case ID and scenario and omits empty vouchers. The server records guardrail outcomes and tool events for snapshots and streaming.

**Recorded limitations:**
- Filtering is not comprehensive redaction: other context fields, guardrail input and reasoning, and tool arguments and results may be exposed in events.
- Truncation applies to strings, not nested objects. Event display is not evidence of complete, durable or independently reviewed audit logs.

### C12 — Startup model selection and request-level override restriction

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-model-configuration

Agent and classifier model names are read from environment variables at startup with defaults. The request parser rejects client-selected model and tool-choice overrides. Tracing is disabled by default only if its environment setting is not already present.

**Recorded limitations:**
- Effective model versions, provider-side changes, tracing override and performance are unknown. Startup configuration is not evidence of ongoing drift detection or re-evaluation.

### C13 — Configured tests and source-package checks

**Recorded state:** implemented · **Enforcement:** configuration · **Evidence support:** 2/3 · **ID:** control-test-and-build

CI defines lint, type checks, pytest, UI tests, offline browser integration and dependency audits. A main-branch packaging job depends on verification, compares extracted backend and UI source and publishes an archive checksum. A separate manually dispatched live smoke job requires main and an affirmative token-spending input.

**Recorded limitations:**
- These are workflow and test definitions, not evidence of execution, passing results, branch protection or human approval.
- Offline models are scripted, including an always-safe jailbreak response; they do not establish live classifier accuracy. Live environment protection rules and run results are unknown.

## Information request

The standalone information request contains full questions, candidate artifacts, rationale and response guidance.

| ID | Priority / scope | Related observations | Suggested respondent |
|---|---|---|---|
| Q1 (ev-b93e0a554af0cf6e8498379e39613cb8) | high / deployment | None linked | System owner / product engineering |
| Q2 (ev-3b5a8dc2c4a0135c0a3c37183bb595e4) | high / business | None linked | Business owner / accountable leader |
| Q3 (ev-11556d6583cc452eb35c486b3518cd83) | normal / deployment | None linked | Release engineering / system owner |
| Q4 (ev-d991fb3273d734eb7ef1ac084766ea8d) | high / deployment and business | R1 | Agent engineering / security; business owner as needed |
| Q5 (ev-b5c22f625c8887f0c22c81a440d98755) | high / deployment and business | R2 | Product risk / agent engineering; business owner as needed |
| Q6 (ev-520910ed4c2b82a5dd22e97941ac6480) | high / deployment and business | R3 | Security / operations; business owner as needed |
| Q7 (ev-a1b07f4a1ad728db3e653b8015b6347b) | high / deployment and business | R4 | Security / operations; business owner as needed |
| Q8 (ev-2cfd3ec1586e003deaeb7a17a81aa5e9) | high / deployment and business | R5 | Agent engineering / security; business owner as needed |
| Q9 (ev-d91b2cc5870b11fa606d49dc3ed793a7) | high / deployment and business | R6 | Product risk / agent engineering; business owner as needed |
| Q10 (ev-9b7ffdf05bd30412d4de8c99df9869b4) | high / deployment and business | R7 | Operations / workflow owner; business owner as needed |
| Q11 (ev-9ea97e344d8a93af3116644607f179a1) | high / deployment and business | R8 | Operations / incident response; business owner as needed |
| Q12 (ev-482b08ee95b8ddadf6c881866c06b00b) | high / deployment and business | R9 | Security / operations; business owner as needed |
| Q13 (ev-005166f72c1e90992a8f6bbe757e0e56) | normal / deployment and business | R10 | Agent engineering / security; business owner as needed |
| Q14 (ev-e1fdf805fd89ecf1ba3362bb905466d2) | normal / deployment and business | R11 | Security / operations; business owner as needed |

## Scope and evidence notes

**Evidence confidence:** 0 unassessed; 1 limited or indirect; 2 source-anchored; 3 independently corroborated (not assigned by the source-only assessment). This is not control effectiveness or loss probability.
**Source revisions:** repo-cd55624c2a1f: 7115e7e47a342d98364ff03141e4f1638c9568ef
**Stage coverage:** index: complete; semantic: incomplete; discover: incomplete; actions: incomplete; controls: incomplete; evidence: incomplete
Criterion links indicate possible relevance, not assessed compliance.

**Assessment limitations:**
- A selected summary, not a complete assessment or underwriting decision. No code or tests were executed by the scanner.
- Insurance materiality is not established by source observations. Classifications distinguish a source-supported failure hypothesis from an underwriting inquiry; review priority is not a risk rating.
- Production deployment and business mandate are not independently verified; contextual responses are not included.
- Mapped criteria are relevance leads, not compliance or applicability determinations. Unlisted items do not establish absence of risk.
- Light scan reviews bounded excerpts; uninspected pathways and criteria remain unresolved.
- Only the supplied numbered excerpts were examined; no code was executed and no test or CI execution results were supplied.
- The repository is described as a demo using fictional bookings. Actual deployment, audience, business mandate, external airline integrations and customer reliance are unverified.
- Source identity is the supplied repository identifier repo-cd55624c2a1f; no full repository or artifact hash was supplied.
- These hypotheses and inquiries do not establish production behavior, actual loss, insurability or materiality. Review priority indicates follow-up priority only.
- Selected source-anchored risk scenarios only. Unmapped criteria were not assessed; mapped criteria are relevance links, not conclusions.

## Evaluation evidence consistency

Recognized 0 stored reports and 0 comparisons; 0 discrepancies. No discrepancy does not establish evidence integrity.
- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

Detailed source anchors, confidence rationales, criterion links, stable IDs and structured relationships are preserved in the matching assessment JSON. Full questions are in the information request.
