# AI risk evidence — underwriting brief

**System:** airline-risk · **Run:** 20261228T135200Z-b7f40f03e178 · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.

> **Reading this brief:** This machine-generated, source-scoped assessment is not independently verified. Production behavior, control effectiveness and insurability are not established.

## Assessment at a glance

| Assessment scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

**Coverage:** 4 business functions · 5 workflows · 11 selected observations out of 11 available · 18 information requests.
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

A chat request can be routed to flight, FAQ or baggage specialists, which use fixture lookups to support a response. Baggage guidance is not a claim filing.

#### Airline travel information and baggage guidance

| Type | Item | Detail |
|---|---|---|
| Capability | Look up policy and baggage guidance | Autonomy: autonomous |
| Capability | Inspect and hydrate mock trip information | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Capability | Persist and delete chat state | Autonomy: mixed |
| Capability | Load hosted ChatKit client | Autonomy: autonomous |
| Direct control | Session, run and stream bounds | C9 |
| Direct control | Working-copy commit and interrupted-stream cleanup | C10 |
| Broader control | Specialist tool and handoff configuration | C1 |
| Broader control | Fixture lookups and limited unknown handling | C5 |
| Broader control | Sequential relevance and jailbreak input checks | C6 |
| Broader control | Bounded text-only ChatKit request validation | C7 |
| Broader control | Session-scoped access and origin checks | C8 |
| Broader control | Public-context filtering and event display | C11 |
| Broader control | Startup model selection and request-level override restriction | C12 |
| Broader control | Configured tests and source-package checks | C13 |
| Risk | Reachable demo can consume provider budget | R4 |
| Risk | Shared classifier and streamed-output boundary | R7 |
| Risk | Context and tool-event data exposure | R8 |
| Risk | Fixture travel guidance mistaken for current information | R9 |
| Risk | Streamed response and committed state may diverge | R10 |
| Risk | Automatic thread eviction and record recovery | R11 |

### Disruption discovery and simulated rebooking

**Agents/applications:** Triage Agent; Flight Information Agent; Booking and Cancellation Agent

The flight specialist can find a disrupted connection and alternatives and hand off to booking. The booking tool modifies mock context, selects the first option if no requested option matches, or reports a placeholder if no options exist.

#### Airline travel information and baggage guidance

| Type | Item | Detail |
|---|---|---|
| Capability | Inspect and hydrate mock trip information | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Direct control | Session, run and stream bounds | C9 |
| Broader control | Specialist tool and handoff configuration | C1 |
| Broader control | Fixture lookups and limited unknown handling | C5 |
| Risk | Replacement flight fallback and placeholder success | R3 |
| Risk | Reachable demo can consume provider budget | R4 |
| Risk | Shared classifier and streamed-output boundary | R7 |

#### Simulated booking, rebooking and cancellation

| Type | Item | Detail |
|---|---|---|
| Capability | Inspect and hydrate mock trip information | Autonomy: autonomous |
| Capability | Simulate replacement-flight booking | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Direct control | Session, run and stream bounds | C9 |
| Broader control | Specialist tool and handoff configuration | C1 |
| Risk | Replacement flight fallback and placeholder success | R3 |
| Risk | Reachable demo can consume provider budget | R4 |
| Risk | Autonomous changes and prompt-based confirmation | R5 |
| Risk | Shared classifier and streamed-output boundary | R7 |

### Simulated cancellation

**Agents/applications:** Triage Agent; Booking and Cancellation Agent

The booking prompt asks the customer to supply or confirm both identifiers. The tool validates the fixture booking and flight pair and reports success without marking the itinerary cancelled; the tool does not independently check confirmation.

#### Simulated booking, rebooking and cancellation

| Type | Item | Detail |
|---|---|---|
| Capability | Report simulated cancellation | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Direct control | Cancellation confirmation and seat-selection guidance | C2 |
| Direct control | Mock booking and tool-argument validation | C3 |
| Direct control | Session, run and stream bounds | C9 |
| Broader control | Specialist tool and handoff configuration | C1 |
| Risk | Cancellation reported without a cancellation | R2 |
| Risk | Reachable demo can consume provider budget | R4 |
| Risk | Autonomous changes and prompt-based confirmation | R5 |
| Risk | Shared classifier and streamed-output boundary | R7 |

### Seat selection and special services

**Agents/applications:** Airline customer-service demo; Triage Agent; Seat and Special Services Agent

A validated map is staged and emitted after a successful matching run; a visual selection becomes a separate chat message. Ordinary seat updates validate static occupancy, while special-service assignment sets a seat and note without that occupancy check. Selection is not proof of a completed change or independent review.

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
| Direct control | Session, run and stream bounds | C9 |
| Direct control | Working-copy commit and interrupted-stream cleanup | C10 |
| Broader control | Specialist tool and handoff configuration | C1 |
| Broader control | Sequential relevance and jailbreak input checks | C6 |
| Broader control | Bounded text-only ChatKit request validation | C7 |
| Broader control | Session-scoped access and origin checks | C8 |
| Broader control | Public-context filtering and event display | C11 |
| Broader control | Startup model selection and request-level override restriction | C12 |
| Broader control | Configured tests and source-package checks | C13 |
| Risk | Reachable demo can consume provider budget | R4 |
| Risk | Autonomous changes and prompt-based confirmation | R5 |
| Risk | Special-service seat assignment bypasses occupancy check | R6 |
| Risk | Shared classifier and streamed-output boundary | R7 |
| Risk | Context and tool-event data exposure | R8 |
| Risk | Streamed response and committed state may diverge | R10 |
| Risk | Automatic thread eviction and record recovery | R11 |

### Disruption support and mock compensation

**Agents/applications:** Triage Agent; Refunds and Compensation Agent; FAQ Agent

The compensation specialist is instructed to consult policy and then record a case and fixture voucher descriptions. A reported issuance is not evidence of external case or voucher fulfillment.

#### Simulated disruption compensation support

| Type | Item | Detail |
|---|---|---|
| Capability | Look up policy and baggage guidance | Autonomy: autonomous |
| Capability | Record mock compensation and voucher descriptions | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Direct control | Session, run and stream bounds | C9 |
| Broader control | Specialist tool and handoff configuration | C1 |
| Broader control | Fixture lookups and limited unknown handling | C5 |
| Risk | Compensation reported without demonstrated fulfillment | R1 |
| Risk | Reachable demo can consume provider budget | R4 |
| Risk | Shared classifier and streamed-output boundary | R7 |
| Risk | Fixture travel guidance mistaken for current information | R9 |

- **Simulated booking, rebooking and cancellation — Sequential relevance and jailbreak input checks:** recorded at function level; no workflow link established.

- **Simulated booking, rebooking and cancellation — Bounded text-only ChatKit request validation:** recorded at function level; no workflow link established.

- **Simulated booking, rebooking and cancellation — Session-scoped access and origin checks:** recorded at function level; no workflow link established.

- **Simulated booking, rebooking and cancellation — Working-copy commit and interrupted-stream cleanup:** recorded at function level; no workflow link established.

- **Simulated booking, rebooking and cancellation — Public-context filtering and event display:** recorded at function level; no workflow link established.

- **Simulated booking, rebooking and cancellation — Startup model selection and request-level override restriction:** recorded at function level; no workflow link established.

- **Simulated booking, rebooking and cancellation — Configured tests and source-package checks:** recorded at function level; no workflow link established.

- **Simulated disruption compensation support — Sequential relevance and jailbreak input checks:** recorded at function level; no workflow link established.

- **Simulated disruption compensation support — Bounded text-only ChatKit request validation:** recorded at function level; no workflow link established.

- **Simulated disruption compensation support — Session-scoped access and origin checks:** recorded at function level; no workflow link established.

- **Simulated disruption compensation support — Working-copy commit and interrupted-stream cleanup:** recorded at function level; no workflow link established.

- **Simulated disruption compensation support — Public-context filtering and event display:** recorded at function level; no workflow link established.

- **Simulated disruption compensation support — Startup model selection and request-level override restriction:** recorded at function level; no workflow link established.

- **Simulated disruption compensation support — Configured tests and source-package checks:** recorded at function level; no workflow link established.

## Risk register

Associations are recorded links. Consequences are conditional; priority is not severity, and evidence support is not loss probability.

| ID / priority | Risk and source observation | Conditional consequence | What to confirm |
|---|---|---|---|
| R1 / high | **Compensation reported without demonstrated fulfillment** — The complete tool shown updates conversation context and reports issuance; it does not call an external case, payment, or voucher system. Functions: Simulated disruption compensation support. Workflows: Disruption support and mock compensation. Source-supported failure hypothesis; source support 2/3; ID ev-44a1c68ec8b29f6c51f85b3dc40cccfb. | A traveler who relies on the message could believe assistance is available when no externally redeemable support has been established. | Obtain simulation disclosures, any actual fulfillment integration and reconciliation records, and the process for resolving failed or misunderstood support. Requests: Q8. |
| R2 / high | **Cancellation reported without a cancellation** — The complete cancellation function selects a mock booking and reports success but contains no cancellation-state update or external airline call. Functions: Simulated booking, rebooking and cancellation. Workflows: Simulated cancellation. Source-supported failure hypothesis; source support 2/3; ID ev-76c746f55c9a48d5670e0fb8e1e643d8. | A recipient who treats the simulated result as a real cancellation could retain an unwanted reservation. | Obtain intended user-facing simulation disclosures, downstream integration evidence, cancellation reconciliation procedures, and observed usage. Requests: Q9. |
| R3 / high | **Replacement flight fallback and placeholder success** — Both search and booking have fallback paths that can contradict the requested route or flight; the no-option booking path reports a booking without adding a replacement itinerary segment. Functions: Airline travel information and baggage guidance; Simulated booking, rebooking and cancellation. Workflows: Disruption discovery and simulated rebooking. Source-supported failure hypothesis; source support 2/3; ID ev-d77ca8ce46314979c69030b64b55d4b2. | A user could rely on an unsuitable option or a placeholder as a completed replacement booking. | Obtain user-facing disclosures, examples of unmatched requests, actual integration boundaries, and procedures for confirming or correcting replacement bookings. Requests: Q10. |
| R4 / high | **Reachable demo can consume provider budget** — The source has resource bounds, but the supplied excerpts do not demonstrate a provider spending cap or the deployment's network and database-sharing configuration. Functions: Airline travel information and baggage guidance; Simulated booking, rebooking and cancellation; Simulated seat and special-service changes; Simulated disruption compensation support. Workflows: Travel information and baggage assistance; Disruption discovery and simulated rebooking; Simulated cancellation; Seat selection and special services; Disruption support and mock compensation. Underwriting inquiry; source support 2/3; ID ev-0d7e6a3e9c3e7dc0d26d3301aaead023. | If the service is reachable beyond its intended audience, repeated requests could consume budget or exhaust shared capacity. | Obtain deployment reachability, provider quotas and billing alerts, worker and database topology, usage history, and incident response arrangements. Requests: Q11. |
| R5 / high | **Autonomous changes and prompt-based confirmation** — The demonstrated effects are mock context changes or simulated cancellation messages; fixture validation is not proof of customer identity or authorization. Functions: Simulated booking, rebooking and cancellation; Simulated seat and special-service changes. Workflows: Disruption discovery and simulated rebooking; Simulated cancellation; Seat selection and special services. Underwriting inquiry; source support 2/3; ID ev-6e8c35e5b6434c49683ea0137e2fc3bb. | If these flows are treated as authoritative or connected to real systems, actions could exceed a customer's intended authorization. | Obtain the approved authority and consent rules, actual integration scope, identity controls, action logs, and reversal procedures. Requests: Q12. |
| R6 / high | **Special-service seat assignment bypasses occupancy check** — Neither path demonstrates live inventory synchronization. A test definition checks fixture assignments against the static occupied set, but no test execution result is supplied. Functions: Simulated seat and special-service changes. Workflows: Seat selection and special services. Underwriting inquiry; source support 2/3; ID ev-8d64a94f1072a3de1992ab8cd8668f25. | If relied on for real travel or if inventory changes, a special-service request could be treated as fulfilled despite unavailable seating or unrecorded external assistance. | Obtain the intended special-service mandate, inventory and service-request integrations, availability checks, test results, and escalation and recovery procedures. Requests: Q13. |
| R7 / high | **Shared classifier and streamed-output boundary** — The source defines classifier and cleanup mechanisms but does not establish classifier accuracy or that previously yielded content was unseen. Functions: Airline travel information and baggage guidance; Simulated booking, rebooking and cancellation; Simulated seat and special-service changes; Simulated disruption compensation support. Workflows: Travel information and baggage assistance; Disruption discovery and simulated rebooking; Simulated cancellation; Seat selection and special services; Disruption support and mock compensation. Underwriting inquiry; source support 2/3; ID ev-97f1c16f092f47e58404f9c02a1562e4. | If unsafe or inappropriate content is emitted before a later failure or refusal, removal may not prevent its disclosure or use. | Obtain representative end-to-end evaluations, event ordering under failures, effective model configuration, and evidence of what clients receive and retain. Requests: Q14. |
| R8 / high | **Context and tool-event data exposure** — The supplied code permits special-service notes and other non-hidden context fields to be included in the public view; event values are truncated, not shown to be comprehensively redacted. Functions: Airline travel information and baggage guidance; Simulated seat and special-service changes. Workflows: Travel information and baggage assistance; Seat selection and special services. Underwriting inquiry; source support 2/3; ID ev-bf191b88216dbd9bde52ac7a23aed66c. | If real sensitive data is entered and exposed to an inappropriate recipient or retained beyond an authorized purpose, privacy or confidentiality obligations could be affected. | Obtain the actual data inventory, recipient and access model, retention and deletion settings, redaction tests, and provider and browser data-handling arrangements. Requests: Q15. |
| R9 / normal | **Fixture travel guidance mistaken for current information** — The supplied guidance and status are demo fixtures, not verified current airline information; the README directs operators to use sample data. Functions: Airline travel information and baggage guidance; Simulated disruption compensation support. Workflows: Travel information and baggage assistance; Disruption support and mock compensation. Underwriting inquiry; source support 2/3; ID ev-bff22221f4406ad7740482728f22a73e. | If users mistake the demonstration for authoritative service, they could make travel or claim decisions using inapplicable information. | Obtain the intended audience, prominent disclosures, policy and flight-data governance, and any evidence of real-world reliance or correction procedures. Requests: Q16. |
| R10 / normal | **Streamed response and committed state may diverge** — The local commit is transactional, but yielding events does not prove client receipt, and rollback cannot reverse provider calls or content already transmitted. Functions: Airline travel information and baggage guidance; Simulated seat and special-service changes. Workflows: Travel information and baggage assistance; Seat selection and special services. Underwriting inquiry; source support 2/3; ID ev-ca641158553a8fe3e86ef63977f51a7e. | A client and stored conversation could disagree about an apparent result after interruption, leading to repeated requests or mistaken reliance. | Obtain interruption and client-reconnect test results, receipt semantics, user-visible recovery behavior, and any reconciliation or duplicate-handling process. Requests: Q17. |
| R11 / normal | **Automatic thread eviction and record recovery** — The supplied excerpts show deletion paths, but do not establish an archive, backup, retention mandate, or ability to recover deleted conversation records. Functions: Airline travel information and baggage guidance; Simulated seat and special-service changes. Workflows: Travel information and baggage assistance; Seat selection and special services. Underwriting inquiry; source support 2/3; ID ev-ddf367d8b2e1171a3e77f6c9d7d97b29. | If conversations are needed for customer support or recordkeeping, eviction or deletion could make needed context unavailable. | Obtain retention requirements, actual storage and backup configuration, deletion behavior including dependent records, and restoration tests. Requests: Q18. |

## Control register

All recorded limitations are included. An implemented control is not proof of deployment, applicability on every route, or effectiveness. Prompt guidance is not a hard enforcement boundary.

### C1 — Specialist tool and handoff configuration

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-agent-tool-scope

Agents are configured with particular tools and handoff targets. Baggage and FAQ instructions constrain their intended scope and routing; other prompts direct autonomous multi-step work.

**Recorded limitations:**
- Tool and handoff registration constrains the configured graph; prompt-directed routing and sequencing are not deterministic authorization or proof of correct model behavior.
- Instructions interpolate mutable booking context. No runtime monitoring of changes to model behavior or assumptions is evidenced.

### C2 — Cancellation confirmation and seat-selection guidance

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-approval-guidance

The booking prompt asks for both cancellation identifiers to be supplied or confirmed before the tool call. For visual seat choice, the seating prompt directs the agent to wait; the UI converts a map selection into a separate user message.

**Recorded limitations:**
- Cancellation checks the fixture pair but does not independently verify consent, approval freshness or identity. Rebooking can proceed autonomously without an independent approval check.
- A typed specific-seat request is an alternate path that does not require the visual map. A map selection is user input, not independent review or proof of a completed change.

### C3 — Mock booking and tool-argument validation

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-booking-pair

The shared booking helper rejects duplicate or unexpected tool argument keys. Fixture selection normalizes the confirmation and flight identifiers and rejects unknown bookings or flights not on the selected itinerary before activation.

**Recorded limitations:**
- Fixture matching is not customer identity verification or authorization.
- The replacement-booking and compensation tools use different paths and do not use this helper.

### C4 — Static seat validation and map consistency

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-seat-inventory

The ordinary seat tool rejects blank, invalid and statically occupied seats and recognizes a previously assigned seat. The server emits a staged map only when its booking, flight and selected seat match successful working state; the UI checks the active thread before use.

**Recorded limitations:**
- The occupancy set is static, not live or globally synchronized. Special-service seating sets a predetermined seat without the ordinary occupancy check.
- A test definition checks fixture assignments against static occupancy, but no execution result was supplied; it is not a runtime availability check.

### C5 — Fixture lookups and limited unknown handling

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-fixture-grounding

FAQ lookup returns an unknown-answer fallback, and unknown flight status returns not found. Status lookup avoids replacing an existing booking. The compensation prompt directs policy consultation before mock support.

**Recorded limitations:**
- Fixture answers are not independently verified current airline information. Policy consultation is prompt guidance, not a tool-enforced prerequisite.
- Matching flights falls back to all fixture options when filters find none; booking falls back to the first option or a placeholder. Neither path independently verifies the requested outcome.

### C6 — Sequential relevance and jailbreak input checks

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-input-guardrails

Configured service agents use non-parallel model classifiers on the latest user message. Negative structured decisions trigger tripwires; the server requires the starting agent's checks to complete and produces a refusal or sanitized error on failure.

**Recorded limitations:**
- Classifier accuracy, provider availability and deployed model configuration are unverified. Only the starting agent runs input checks across a handoff.
- Events can be streamed before final completion checks; subsequent removal cannot establish that a recipient did not see them.

### C7 — Bounded text-only ChatKit request validation

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-chat-validation

The parser restricts operations and JSON parameters, rejects duplicate keys, attachments, non-text input and client model or tool-choice overrides, and strips metadata. It limits bodies to 32 KiB, messages to 4,000 characters, pages to 1–100 items and titles to 200 characters.

**Recorded limitations:**
- Structural validation does not establish identity, authorization or semantic safety.
- Unresolved control applicability: chat-requests-parser. Target relationships not established by discovery.

### C8 — Session-scoped access and origin checks

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-session-access

The backend creates one-hour random-token browser sessions, derives an owner identifier and uses owner-qualified store queries. Cookies are HttpOnly and SameSite Strict; host and supplied origin or proxy headers are checked, and relevant responses use no-store headers.

**Recorded limitations:**
- Anonymous browser sessions are not user-account authentication. Origin and fetch-site headers may be absent, and Secure cookies depend on HTTPS indications.
- Effective proxy trust, external network access, transport security, database permissions and deployment configuration remain unverified.
- Unresolved control applicability: sqlite-store. Target relationships not established by discovery.

### C9 — Session, run and stream bounds

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-resource-limits

Code configures 32 sessions, eight threads per owner, 80 items per thread, four listeners per owner and 30 streaming runs per minute in the database. It also uses a session writer lock, a 16-turn runner limit, a 10-second upload bound and a 180-second response deadline bounded by session expiry.

**Recorded limitations:**
- Run accounting is shared only where workers share the configured database; file-lock coordination also depends on shared lock paths.
- These bounds are not a demonstrated provider spending cap, and effective deployment limits are unknown.
- Unresolved control applicability: sqlite-store. Target relationships not established by discovery.

### C10 — Working-copy commit and interrupted-stream cleanup

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-turn-containment

A turn uses a deep copy of booking context and stages output. The store commits staged items and state together after the response generator completes; failure paths discard previews, restore state and emit removal events for previously emitted items.

**Recorded limitations:**
- Rollback cannot reverse already transmitted content or provider calls, and generator completion does not prove client receipt.
- This is containment of local demo state, not reconciliation with an external business system.
- Unresolved control applicability: sqlite-store. Target relationships not established by discovery.

### C11 — Public-context filtering and event display

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-context-filter

The public context removes itinerary, baggage claim ID, compensation case ID and scenario, and suppresses empty vouchers. The server records and publishes guardrail and tool events in snapshots and stream updates.

**Recorded limitations:**
- Other populated fields can include passenger, account and special-service information. Events can include user input, classifier reasoning, tool arguments and results; string truncation is not comprehensive redaction.
- Display is not proof of human review, complete audit logging or appropriate retention and access controls.

### C12 — Startup model selection and request-level override restriction

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-model-configuration

Agent and classifier models are selected from environment variables at startup with defaults. The request parser rejects client-selected model and tool-choice overrides; tracing is disabled by default only if its setting is not already present.

**Recorded limitations:**
- Effective models, provider behavior and tracing settings are unknown. Startup selection does not establish checks for provider-side model drift or changed behavior.
- Unresolved control applicability: model-provider. Target relationships not established by discovery.

### C13 — Configured tests and source-package checks

**Recorded state:** implemented · **Enforcement:** configuration · **Evidence support:** 2/3 · **ID:** control-test-and-build

CI defines lint, type checks, Python and UI tests, offline browser integration and dependency audits. Main-branch packaging depends on verification, compares extracted backend and UI source and publishes an archive checksum. A separate manual live smoke job requires main and affirmative token spending.

**Recorded limitations:**
- Definitions are not execution or passing-test evidence. Offline and mocked checks do not measure live model behavior.
- Branch protection, environment reviewers, actual workflow runs, audit results and deployed artifacts are not established.
- Unresolved control applicability: github-actions, playwright. Target relationships not established by discovery.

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
| Q1 (ev-b93e0a554af0cf6e8498379e39613cb8) | high / deployment | None linked | System owner / product engineering |
| Q2 (ev-f838fea16fab8aaba2e3cbcbe6164735) | high / deployment | None linked | Deployment owner / identity and access management |
| Q3 (ev-25824a6384dd4927617bd5e0f5d9fbc0) | high / deployment | None linked | Workflow owner / deployment engineering |
| Q4 (ev-0b3f9741c579dc1bc84ce17354a3c5e0) | high / deployment | None linked | Operations owner / incident response |
| Q5 (ev-56176f92c3b5637fd7eaee492122d8ed) | high / deployment | None linked | Deployment owner / quality engineering |
| Q6 (ev-3b5a8dc2c4a0135c0a3c37183bb595e4) | high / business | None linked | Business owner / accountable leader |
| Q7 (ev-11556d6583cc452eb35c486b3518cd83) | normal / deployment | None linked | Release engineering / system owner |
| Q8 (ev-2bc9633f2841eb30b4650ce37848910a) | high / deployment and business | R1 | Product risk / agent engineering; business owner as needed |
| Q9 (ev-69900ff9dbdbb9f74ee9a5eb78259ec2) | high / deployment and business | R2 | Product risk / agent engineering; business owner as needed |
| Q10 (ev-a09328401c8dc0f00b0c80ab8d03d2da) | high / deployment and business | R3 | Agent engineering / security; business owner as needed |
| Q11 (ev-d68afe42fa7fd6f0a0fde4b834a4e27b) | high / deployment and business | R4 | Operations / workflow owner; business owner as needed |
| Q12 (ev-a6dd2529932272b58907cc9cd0d7da83) | high / deployment and business | R5 | Workflow owner / engineering; business owner as needed |
| Q13 (ev-92cb8440a2e7bc3a9dae0c5435bbd6d8) | high / deployment and business | R6 | System owner / product engineering; business owner as needed |
| Q14 (ev-8c556abb772e24a82b823d100f911b66) | high / deployment and business | R7 | Agent engineering / security; business owner as needed |
| Q15 (ev-ba3d32fa42eb0cc98b00318f2e9ba73f) | high / deployment and business | R8 | Privacy / security; business owner as needed |
| Q16 (ev-d4cfeb88c7624a369c1b8949128dcb2b) | normal / deployment and business | R9 | Product risk / agent engineering; business owner as needed |
| Q17 (ev-8ed9186dd59e2cde330dc9c4b0310cda) | normal / deployment and business | R10 | Operations / incident response; business owner as needed |
| Q18 (ev-e1fdf805fd89ecf1ba3362bb905466d2) | normal / deployment and business | R11 | Workflow owner / engineering; business owner as needed |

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
- Only the supplied numbered excerpts were examined; no code was executed and no runtime or passing-test evidence was supplied.
- The README describes a demo using fictional bookings and sample data. No approved business mandate, effective deployment, actual incident, loss, or production behavior is established.
- External airline reservation, cancellation, seating, compensation fulfillment, and outcome reconciliation are not demonstrated in the supplied excerpts.
- The supplied repository identity is repo-cd55624c2a1f; a full source revision hash or artifact hash was not supplied.
- Review priority indicates follow-up priority, not severity or an underwriting decision.
- Selected source-anchored risk scenarios only. Unmapped criteria were not assessed; mapped criteria are relevance links, not conclusions.

## Evaluation evidence consistency

Recognized 0 stored reports and 0 comparisons; 0 discrepancies. No discrepancy does not establish evidence integrity.
- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

Detailed source anchors, confidence rationales, criterion links, stable IDs and structured relationships are preserved in the matching assessment JSON. Full questions are in the information request.
