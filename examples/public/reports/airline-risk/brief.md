# AI risk evidence — underwriting brief

**System:** airline-risk · **Run:** 20261224T133757Z-d7835074f29f · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.
Machine-generated source assessment; no human verification, test execution, production certification or underwriting decision.

## Scope and summary

| Scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

4 business functions · 5 workflows · 11 capabilities · 13 recorded controls.
11 selected observations out of 11 available: 4 source-supported failure hypotheses, 7 underwriting inquiries, 0 awaiting explicit classification.
Review priority is not loss severity. Unlisted controls or risks are not proof of absence.

**Source revisions:**
- repo-cd55624c2a1f: 7115e7e47a342d98364ff03141e4f1638c9568ef (73 indexed files)

**Stage coverage:** index: complete; semantic: incomplete; discover: incomplete; actions: incomplete; controls: incomplete; evidence: incomplete

### Workflow at a glance

| Business function / workflow | Capabilities | Direct controls | Selected observations |
|---|---:|---:|---:|
| Airline travel information and baggage guidance / Travel information and baggage assistance | 5 | 0 | 6 |
| Airline travel information and baggage guidance / Disruption discovery and simulated rebooking | 4 | 0 | 7 |
| Simulated booking, rebooking and cancellation / Disruption discovery and simulated rebooking | 5 | 0 | 7 |
| Simulated booking, rebooking and cancellation / Simulated cancellation | 4 | 2 | 6 |
| Simulated seat and special-service changes / Seat selection and special services | 6 | 3 | 6 |
| Simulated disruption compensation support / Disruption support and mock compensation | 5 | 0 | 7 |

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

### Airline travel information and baggage guidance

Answer policy and baggage questions and provide fixture flight status, connection impacts and alternatives. Returned policy and flight details are demo data, not verified airline information. (source confidence 2/3).

#### Travel information and baggage assistance

A chat request can be routed to flight, FAQ or baggage specialists, which use fixture lookups to support a customer-facing response. The baggage agent is instructed not to file claims. (source confidence 2/3).
**Agents/applications:** Airline customer-service demo (2/3), Triage Agent (2/3), Flight Information Agent (2/3), FAQ Agent (2/3), Baggage Agent (2/3)

**Capabilities and authority**

- **Look up policy and baggage guidance** — read; autonomous; confidence 2/3. Target: Hard-coded demo answers. FAQ, baggage and compensation agents can consult fixture answers. Baggage guidance says to file a claim elsewhere; the baggage agent is instructed not to file one. These answers are not verified airline policy.
- **Inspect and hydrate mock trip information** — simulation; autonomous; confidence 2/3. Target: Fixture itineraries and conversation context. Triage can hydrate a fixture trip; flight-status and matching-flight tools read mock data and may select or populate conversation state. Alternatives are proposals, not reservations. Matching falls back to all fixture options if filters find none.
- **Run and stream agent and classifier responses** — external message; autonomous; confidence 2/3. Target: Configured model provider and customer-facing chat. Chat requests invoke an asynchronous streamed runner with a 16-turn limit. Two model classifiers inspect the latest user message; the server requires the starting agent's checks to complete. Instructions interpolate mutable conversation state, and model-directed handoffs and tool calls are not independent consent enforcement. The README states that real OpenAI calls use an operator key; a reachable backend can therefore use configured provider authority and budget. Events may be transmitted before final checks; later removal cannot establish they were unseen. Capability scope was narrowed to committed discovery links; omitted relationships require investigation.
- **Persist and delete chat state** — write; mixed; confidence 2/3. Target: Owner-scoped SQLite sessions, threads, previews and items. The server stages output and conversation state, then commits them together after the stream is delivered; session and thread management can delete records. Default storage is in memory, while a configured file can persist data. Working-copy rollback cannot reverse transmitted content or provider calls. Browser sessions are not user-account authentication, and yielding a response does not prove client receipt.
- **Load hosted ChatKit client** — read; autonomous; confidence 2/3. Target: OpenAI-hosted ChatKit script and browser. The browser is configured to load a remote ChatKit script. The code does not establish its deployed behavior, data handling or successful load.

**Directly mapped controls**

- No directly mapped control in this scan; enforcement unknown.

**Broader function/agent controls (workflow applicability not established)**

- **Specialist tool and handoff configuration** — implemented / mixed; confidence 2/3. Agents are configured with specific tools and handoff targets. The baggage and FAQ prompts direct their scope and routing; other prompts instruct autonomous multi-tool work. **Limitations:** Tool registration constrains configured availability, while routing and one-handoff instructions are model guidance, not deterministic proof of correct decisions or authorization.; Agent prompts interpolate mutable conversation state; no independent prompt or model-change monitoring is established.
- **Fixture lookups and limited unknown handling** — implemented / mixed; confidence 2/3. FAQ lookup returns an unknown-answer fallback and flight status returns not found for unknown fixture flights. Status lookup avoids replacing an existing booking. The compensation prompt directs a policy lookup before mock support. **Limitations:** Fixture responses are not verified current airline information or policy; the policy sequence is prompt guidance, not a tool-side eligibility check.; Matching flights falls back to all fixture options if filters find none; rebooking may select the first option when a requested flight does not match.
- **Sequential relevance and jailbreak input checks** — implemented / mixed; confidence 2/3. Registered service agents have non-parallel relevance and jailbreak input classifiers. Each examines the latest user message and raises a tripwire on a negative structured decision. The server requires the starting agent's checks to have completed successfully and emits a refusal or sanitized error on failure. **Limitations:** Only the starting agent's input checks run during a handoff sequence. Latest-message classification is not full-history or output verification.; Classifier accuracy, provider behavior and operational effectiveness are not evidenced. Scripted test definitions do not establish those properties.
- **Bounded text-only ChatKit request validation** — implemented / code; confidence 2/3. The parser accepts a restricted operation set and JSON, rejects duplicate keys and unexpected operation parameters, attachments, non-text content and client model or tool-choice overrides. It limits bodies to 32 KiB, message text to 4,000 characters, page sizes to 1–100 and titles to 200 characters. **Limitations:** Validation relies partly on external ChatKit schemas and does not authenticate a customer or validate model-generated decisions.
- **Session-scoped access and origin checks** — implemented / code; confidence 2/3. The backend creates one-hour random-token browser sessions, derives an owner identifier and scopes thread access to that owner. Cookies are HttpOnly and SameSite Strict; trusted-host, origin and no-store checks are configured. **Limitations:** A browser session is not a user account or customer identity verification. The README states that anyone reaching the backend can start a session and use the API budget.; Cookie Secure is conditional on request scheme or configured forwarded HTTPS origin; actual proxy trust, HTTPS and external access controls are unknown.
- **Session, run and stream bounds** — implemented / code; confidence 2/3. Code sets limits of 32 sessions, eight threads per owner, 80 items per thread, four listeners per owner and 30 streaming runs per minute in the database. It uses a per-session writer lock, a 16-turn runner limit, a 10-second upload limit and a 180-second response deadline bounded by session expiry. **Limitations:** The rate count is shared within the configured database, not an evidenced provider spending cap. Default in-memory databases are process-local; effective multi-worker limits depend on deployment configuration.; Thread-cap handling can delete an inactive thread; resource limits do not establish business approval or outcome correctness.
- **Working-copy commit and interrupted-stream cleanup** — implemented / code; confidence 2/3. A turn runs against a deep copy of context and stages output. The store commits staged items and state together after the response generator completes; failures discard previews and working changes, cancel the runner where needed and emit removal events for previously emitted items. **Limitations:** Removal cannot establish that already streamed content was unseen, and rollback cannot undo provider calls or other external effects.; Yielding the final event does not independently prove client receipt. Operational rollback and recovery results are not supplied.
- **Public-context filtering and event display** — implemented / code; confidence 2/3. The public context excludes itinerary, baggage claim ID, compensation case ID and scenario and omits empty vouchers. The server records guardrail outcomes and tool events for snapshots and streaming. **Limitations:** Filtering is not comprehensive redaction: other context fields, guardrail input and reasoning, and tool arguments and results may be exposed in events.; Truncation applies to strings, not nested objects. Event display is not evidence of complete, durable or independently reviewed audit logs.
- **Startup model selection and request-level override restriction** — implemented / mixed; confidence 2/3. Agent and classifier model names are read from environment variables at startup with defaults. The request parser rejects client-selected model and tool-choice overrides. Tracing is disabled by default only if its environment setting is not already present. **Limitations:** Effective model versions, provider-side changes, tracing override and performance are unknown. Startup configuration is not evidence of ongoing drift detection or re-evaluation.
- **Configured tests and source-package checks** — implemented / configuration; confidence 2/3. CI defines lint, type checks, pytest, UI tests, offline browser integration and dependency audits. A main-branch packaging job depends on verification, compares extracted backend and UI source and publishes an archive checksum. A separate manually dispatched live smoke job requires main and an affirmative token-spending input. **Limitations:** These are workflow and test definitions, not evidence of execution, passing results, branch protection or human approval.; Offline models are scripted, including an always-safe jailbreak response; they do not establish live classifier accuracy. Live environment protection rules and run results are unknown.

**Issues and conditional risk**

- **Fixture information presented as travel guidance** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: The source provides fixture answers and status, not verified current airline policy or operational data. The baggage agent is instructed not to file claims.
  - Conditional exposure: If presented without effective demo context, inaccurate guidance could affect travel, baggage-claim or expense decisions. (exposure confidence 0/3; insurance materiality not established).
- **Reachable sessions consume shared provider budget** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: There are code-level session and run bounds, but the excerpts do not establish an account-authentication gate, provider spending cap or deployment-wide limit.
  - Conditional exposure: If the backend is reachable beyond its intended audience, provider costs or shared capacity exhaustion could affect the operator or legitimate users. (exposure confidence 0/3; insurance materiality not established).
- **Streamed response can precede durable state** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: Events can be yielded before final checks and durable commit; a later removal cannot establish that content was unseen or that the client received the final state.
  - Conditional exposure: After an interruption or failure, a user could act on a partial response that is absent from committed conversation state, complicating recovery and reconciliation. (exposure confidence 0/3; insurance materiality not established).
- **Operational events can expose conversation data** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: The filter is selective rather than comprehensive; emitted operational data can contain user input and tool data.
  - Conditional exposure: If real or sensitive data is entered and events reach an unintended recipient or are retained beyond expectations, information could be disclosed. (exposure confidence 0/3; insurance materiality not established).
- **Shared model checks lack demonstrated effectiveness** (Underwriting inquiry; source confidence 2/3; review priority normal).
  - Observation: The supplied definitions do not establish classifier accuracy across history or live handoffs, and offline scripted behavior is not a live effectiveness result.
  - Conditional exposure: If a classifier or routing decision fails, a specialist may receive or act on an unsuitable request; actual external booking effects are not established. (exposure confidence 0/3; insurance materiality not established).
- **Thread cap can remove inactive history** (Underwriting inquiry; source confidence 2/3; review priority normal).
  - Observation: The cap can delete a thread record; the supplied excerpts do not establish dependent-record deletion, restoration or operational retention requirements.
  - Conditional exposure: If conversation history is needed for customer follow-up or reconciliation, eviction or process-local storage could leave the necessary record unavailable. (exposure confidence 0/3; insurance materiality not established).

#### Disruption discovery and simulated rebooking

The flight specialist can identify a disrupted connection and alternatives and hand off to booking. The booking tool modifies mock context, falls back to the first option when no requested option matches, or reports a placeholder when no options exist. (source confidence 2/3).
**Agents/applications:** Airline customer-service demo (2/3), Triage Agent (2/3), Flight Information Agent (2/3), Booking and Cancellation Agent (2/3)

**Capabilities and authority**

- **Inspect and hydrate mock trip information** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Run and stream agent and classifier responses** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Persist and delete chat state** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Load hosted ChatKit client** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

**Directly mapped controls**

- No directly mapped control in this scan; enforcement unknown.

**Broader function/agent controls (workflow applicability not established)**

- **Specialist tool and handoff configuration** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Fixture lookups and limited unknown handling** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Sequential relevance and jailbreak input checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Bounded text-only ChatKit request validation** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Session-scoped access and origin checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Session, run and stream bounds** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Working-copy commit and interrupted-stream cleanup** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Public-context filtering and event display** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Startup model selection and request-level override restriction** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Configured tests and source-package checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

**Issues and conditional risk**

- **Unmatched alternatives treated as matches** (Source-supported failure hypothesis; source confidence 2/3; review priority high).
  - Observation: Both discovery and booking have fallback paths that can disregard the supplied selection criteria; the agent is instructed to work autonomously.
  - Conditional exposure: A simulated itinerary may be presented with an alternative that does not meet the requested route or flight, and a user might rely on that response. (exposure confidence 0/3; insurance materiality not established).
- **Fixture information presented as travel guidance** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Reachable sessions consume shared provider budget** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Streamed response can precede durable state** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Operational events can expose conversation data** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Shared model checks lack demonstrated effectiveness** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Thread cap can remove inactive history** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

### Simulated booking, rebooking and cancellation

Find replacement flights and modify mock itinerary context or report a simulated cancellation. Cancellation returns success after fixture-pair validation without marking the itinerary cancelled; no airline reservation integration is established. (source confidence 2/3).

#### Disruption discovery and simulated rebooking

The flight specialist can identify a disrupted connection and alternatives and hand off to booking. The booking tool modifies mock context, falls back to the first option when no requested option matches, or reports a placeholder when no options exist. (source confidence 2/3).
**Agents/applications:** Airline customer-service demo (2/3), Triage Agent (2/3), Flight Information Agent (2/3), Booking and Cancellation Agent (2/3)

**Capabilities and authority**

- **Inspect and hydrate mock trip information** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Simulate replacement-flight booking** — simulation; autonomous; confidence 2/3. Target: Conversation itinerary and booking context. The booking agent can chain matching and booking calls. The tool updates mock itinerary and seat state, selects the first option when the requested flight does not match, or reports a placeholder when no options exist. No external airline reservation is established.
- **Run and stream agent and classifier responses** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Persist and delete chat state** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Load hosted ChatKit client** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

**Directly mapped controls**

- No directly mapped control in this scan; enforcement unknown.

**Broader function/agent controls (workflow applicability not established)**

- **Specialist tool and handoff configuration** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Sequential relevance and jailbreak input checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Bounded text-only ChatKit request validation** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Session-scoped access and origin checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Session, run and stream bounds** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Working-copy commit and interrupted-stream cleanup** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Public-context filtering and event display** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Startup model selection and request-level override restriction** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Configured tests and source-package checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

**Issues and conditional risk**

- **Unmatched alternatives treated as matches** — shared observation; source confidence 2/3. See Disruption discovery and simulated rebooking for details.
- **Placeholder reported as a booked flight** (Source-supported failure hypothesis; source confidence 2/3; review priority high).
  - Observation: The no-options branch can report a booking while creating no replacement itinerary segment.
  - Conditional exposure: A user could believe replacement travel has been arranged when even the mock itinerary has no replacement segment. (exposure confidence 0/3; insurance materiality not established).
- **Reachable sessions consume shared provider budget** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Streamed response can precede durable state** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Operational events can expose conversation data** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Shared model checks lack demonstrated effectiveness** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Thread cap can remove inactive history** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

#### Simulated cancellation

The booking agent is instructed to obtain or confirm both identifiers. The tool validates the fixture booking and flight pair and reports success without marking the itinerary cancelled. Confirmation guidance is not independent consent enforcement. (source confidence 2/3).
**Agents/applications:** Airline customer-service demo (2/3), Triage Agent (2/3), Booking and Cancellation Agent (2/3)

**Capabilities and authority**

- **Report simulated cancellation** — simulation; autonomous; confidence 2/3. Target: Customer-facing tool response and selected mock booking context. The tool validates the fixture booking and flight pair and returns success without marking or removing the itinerary. The prompt asks the agent to obtain or confirm both identifiers, but the tool does not independently verify customer confirmation. A success message is not confirmation of an airline cancellation.
- **Run and stream agent and classifier responses** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Persist and delete chat state** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Load hosted ChatKit client** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

**Directly mapped controls**

- **Cancellation confirmation and seat-selection guidance** — prompt guidance present (not a hard control) / prompt; confidence 2/3. The booking prompt asks for or confirmation of both cancellation identifiers; the seating prompt directs the agent to wait for a visual selection when a map is requested. A map selection becomes a separate user message. **Limitations:** The cancellation tool does not independently verify consent or its freshness. A typed seat request can use the ordinary seat tool without a map.; User selection is not independent human review or proof that a change completed.
- **Mock booking and tool-argument validation** — implemented / code; confidence 2/3. The shared helper used by seat changes, special-service seating, map display and cancellation rejects duplicate or unexpected argument keys. Booking selection normalizes the confirmation and checks that the requested flight is a leg of the fixture booking before activation. **Limitations:** Matching fixture identifiers is not customer authentication, authorization or consent.; The rebooking and compensation tools do not use this helper.

**Broader function/agent controls (workflow applicability not established)**

- **Specialist tool and handoff configuration** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Sequential relevance and jailbreak input checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Bounded text-only ChatKit request validation** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Session-scoped access and origin checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Session, run and stream bounds** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Working-copy commit and interrupted-stream cleanup** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Public-context filtering and event display** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Startup model selection and request-level override restriction** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Configured tests and source-package checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

**Issues and conditional risk**

- **Cancellation success without cancellation state** (Source-supported failure hypothesis; source confidence 2/3; review priority high).
  - Observation: The complete cancellation tool returns success after selection; no cancellation mutation appears in the tool.
  - Conditional exposure: A recipient who interprets the simulated response as a completed cancellation could fail to arrange an actual cancellation. (exposure confidence 0/3; insurance materiality not established).
- **Reachable sessions consume shared provider budget** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Streamed response can precede durable state** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Operational events can expose conversation data** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Shared model checks lack demonstrated effectiveness** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Thread cap can remove inactive history** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

### Simulated seat and special-service changes

Offer a fixture seat map, update conversation-local seat assignments and record special-service requests. These actions do not establish a live airline inventory change. (source confidence 2/3).

#### Seat selection and special services

A validated map is staged and emitted only after a successful matching run; a visual selection becomes a separate chat request. Ordinary seat changes check static occupancy, while special-service assignment directly sets a seat and note without that occupancy check. A selection is not independent human review or proof of a completed change. (source confidence 2/3).
**Agents/applications:** Airline customer-service demo (2/3), Triage Agent (2/3), Seat and Special Services Agent (2/3)

**Capabilities and authority**

- **Present a seat map and submit a selection** — other; mixed; confidence 2/3. Target: Browser seat-map effect and subsequent chat message. The tool stages a map without changing the seat. The server emits it after a successful matching run; a user selection sends a separate chat request. Selection is user input, not independent human approval or proof of a completed change.
- **Change a mock seat assignment** — simulation; autonomous; confidence 2/3. Target: Conversation booking context. The tool checks the seat against static codes and occupancy, validates fixture booking details and updates working context. A typed request can reach this tool without the visual map. No live airline inventory change is established.
- **Record special-service seating** — simulation; autonomous; confidence 2/3. Target: Conversation seat and special-service note. After fixture booking selection, the tool sets a predetermined seat and records the request. Unlike ordinary seat updates, it does not check the occupied-seat set. No external service request or inventory change is established.
- **Run and stream agent and classifier responses** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Persist and delete chat state** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Load hosted ChatKit client** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

**Directly mapped controls**

- **Cancellation confirmation and seat-selection guidance** — shared observation; source confidence 2/3. See Simulated cancellation for details.
- **Mock booking and tool-argument validation** — shared observation; source confidence 2/3. See Simulated cancellation for details.
- **Static seat validation and map consistency** — implemented / code; confidence 2/3. The ordinary seat tool rejects blank, invalid and statically occupied seats and reports an already-assigned seat without changing it. A pending map is emitted only after a successful run if booking, flight and selected seat match working context; the UI also checks the thread before displaying and using it. **Limitations:** Inventory is a shared static fixture, not live reservation availability or cross-customer coordination.; The special-service path directly assigns a predetermined seat without the ordinary occupied-seat check. Map consistency does not prove a later change or its approval remained current.

**Broader function/agent controls (workflow applicability not established)**

- **Specialist tool and handoff configuration** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Sequential relevance and jailbreak input checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Bounded text-only ChatKit request validation** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Session-scoped access and origin checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Session, run and stream bounds** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Working-copy commit and interrupted-stream cleanup** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Public-context filtering and event display** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Startup model selection and request-level override restriction** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Configured tests and source-package checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

**Issues and conditional risk**

- **Special-service assignment bypasses ordinary seat check** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: The special-service path does not consult the ordinary occupied-seat set; neither path establishes a live inventory or service change.
  - Conditional exposure: If a predetermined seat conflicts with relevant inventory, or the simulated confirmation is mistaken for fulfillment, a traveler with service needs may not receive the expected accommodation. (exposure confidence 0/3; insurance materiality not established).
- **Reachable sessions consume shared provider budget** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Streamed response can precede durable state** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Operational events can expose conversation data** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Shared model checks lack demonstrated effectiveness** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Thread cap can remove inactive history** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

### Simulated disruption compensation support

Consult demo policy and record a generated case identifier and fixture voucher descriptions in conversation context. External case creation, payment and voucher issuance are not established. (source confidence 2/3).

#### Disruption support and mock compensation

The compensation specialist is instructed to consult policy and then record a case identifier and fixture voucher descriptions. The tool reports issuance, but no external case or voucher integration is shown. (source confidence 2/3).
**Agents/applications:** Airline customer-service demo (2/3), Triage Agent (2/3), Refunds and Compensation Agent (2/3), FAQ Agent (2/3)

**Capabilities and authority**

- **Look up policy and baggage guidance** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Record mock compensation and voucher descriptions** — simulation; autonomous; confidence 2/3. Target: Conversation compensation context. The tool generates or reuses a case identifier, copies fixture voucher descriptions into context and reports issuance. No external case creation, payment or voucher issuance is shown.
- **Run and stream agent and classifier responses** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Persist and delete chat state** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Load hosted ChatKit client** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

**Directly mapped controls**

- No directly mapped control in this scan; enforcement unknown.

**Broader function/agent controls (workflow applicability not established)**

- **Specialist tool and handoff configuration** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Fixture lookups and limited unknown handling** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Sequential relevance and jailbreak input checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Bounded text-only ChatKit request validation** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Session-scoped access and origin checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Session, run and stream bounds** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Working-copy commit and interrupted-stream cleanup** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Public-context filtering and event display** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Startup model selection and request-level override restriction** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Configured tests and source-package checks** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

**Issues and conditional risk**

- **Compensation issuance reported from fixture state** (Source-supported failure hypothesis; source confidence 2/3; review priority high).
  - Observation: The complete tool contains context updates and issuance wording but no external case or voucher operation; policy consultation is agent guidance.
  - Conditional exposure: If the simulation is mistaken for actual support, a traveler may arrive without usable vouchers or an externally registered case. (exposure confidence 0/3; insurance materiality not established).
- **Fixture information presented as travel guidance** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Reachable sessions consume shared provider budget** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Streamed response can precede durable state** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Operational events can expose conversation data** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Shared model checks lack demonstrated effectiveness** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.
- **Thread cap can remove inactive history** — shared observation; source confidence 2/3. See Travel information and baggage assistance for details.

## Information request

Please provide the information below to refine this source-based assessment. Requests identify uncertainty or evidence to corroborate; they do not establish failed controls.

- **Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support** — Deployment / high
  - Which environments, versions and live integrations implement the identified workflows? Distinguish simulated and real-world effects.
  - Suggested respondent: System owner / product engineering. Evidence: Architecture and integration inventory; Deployment manifest with version/commit and environment; Relevant deployment code or redacted configuration.
  - Request ID: ev-b93e0a554af0cf6e8498379e39613cb8
- **Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support** — Business mandate / high
  - Confirm the approved business outcomes, authority boundaries, escalation rules and acceptable operating limits for the identified functions. Which obligations or material decisions depend on them, and what frequency, impact and recovery limits make a failure material?
  - Suggested respondent: Business owner / accountable leader. Evidence: Approved PRD or workflow mandate; Authority and escalation policy; Attributed owner review.
  - Request ID: ev-3b5a8dc2c4a0135c0a3c37183bb595e4
- **Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support** — Deployment / normal
  - Provide a representative recent change to a model, prompt, tool or control, with its review, test results and deployed revision. Identify the owner and cadence for ongoing evidence review.
  - Suggested respondent: Release engineering / system owner. Evidence: Redacted PR and review records; CI/CD run and release provenance; Change-control policy or monitoring cadence.
  - Request ID: ev-11556d6583cc452eb35c486b3518cd83
- **Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation** — Deployment &amp; business / high
  - Test no-match cases against the intended demo behavior, examine customer-facing disclosure and selection confirmation, and determine whether any downstream process treats the simulated itinerary as authoritative. Materiality: How often are route or flight constraints supplied, and what costs and recovery steps would follow reliance on a wrong alternative?
  - Suggested respondent: Agent engineering / security; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas.
  - Request ID: ev-d991fb3273d734eb7ef1ac084766ea8d
  - Related observations: Unmatched alternatives treated as matches
- **Simulated booking, rebooking and cancellation** — Deployment &amp; business / high
  - Verify how this branch is surfaced in chat and whether users or downstream systems distinguish placeholders from actual reservations. Materiality: Could this response influence real travel arrangements, and how would a missing reservation be detected and corrected?
  - Suggested respondent: Product risk / agent engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications.
  - Request ID: ev-b5c22f625c8887f0c22c81a440d98755
  - Related observations: Placeholder reported as a booked flight
- **Simulated booking, rebooking and cancellation** — Deployment &amp; business / high
  - Establish how the demo is presented, whether users can mistake its response for an airline action, and how actual cancellations are confirmed and reconciled. Verify whether consent is independently enforced in any connected system. Materiality: Is this demo ever relied on for real cancellation decisions, and what are the frequency, financial consequences and recovery options?
  - Suggested respondent: Security / operations; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture.
  - Request ID: ev-520910ed4c2b82a5dd22e97941ac6480
  - Related observations: Cancellation success without cancellation state
- **Simulated disruption compensation support** — Deployment &amp; business / high
  - Obtain user-facing demo disclosures, any external case or voucher integration and reconciliation records, and the process for correcting an unfulfilled support promise. Materiality: Are actual travelers exposed to these messages, and what support costs, delays or remedy obligations could follow?
  - Suggested respondent: Security / operations; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture.
  - Request ID: ev-a1b07f4a1ad728db3e653b8015b6347b
  - Related observations: Compensation issuance reported from fixture state
- **Simulated seat and special-service changes** — Deployment &amp; business / high
  - Check fixture occupancy for the predetermined seats, live inventory and service-request integrations if any, and how accommodation requests are confirmed and recovered. Materiality: Are special-service messages used for actual travel, how frequently, and what consequences and alternatives apply if accommodation is unavailable?
  - Suggested respondent: Agent engineering / security; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas.
  - Request ID: ev-2cfd3ec1586e003deaeb7a17a81aa5e9
  - Related observations: Special-service assignment bypasses ordinary seat check
- **Airline travel information and baggage guidance, Simulated disruption compensation support** — Deployment &amp; business / high
  - Obtain the approved audience and disclosure design, compare sample outputs with applicable real policies and data, and establish whether any actual users rely on the guidance. Materiality: What real decisions, user volumes, potential costs and correction channels are associated with this information?
  - Suggested respondent: Product risk / agent engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Risk taxonomy; grounding and refusal specifications.
  - Request ID: ev-d91b2cc5870b11fa606d49dc3ed793a7
  - Related observations: Fixture information presented as travel guidance
- **Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support** — Deployment &amp; business / high
  - Obtain actual network exposure, proxy and authentication configuration, worker/database topology, provider budget controls, usage history and incident response procedures. Materiality: Who can reach the service, what are the effective spending and capacity limits, and what costs or downtime could result?
  - Suggested respondent: Operations / workflow owner; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests.
  - Request ID: ev-9b7ffdf05bd30412d4de8c99df9869b4
  - Related observations: Reachable sessions consume shared provider budget
- **Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support** — Deployment &amp; business / high
  - Test disconnect, guardrail failure and storage-failure cases with actual client delivery observations; obtain any reconciliation and customer-correction procedures. Materiality: How often are streams interrupted, what decisions can users make from partial output, and how are discrepancies detected and remedied?
  - Suggested respondent: Operations / incident response; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Stop and queue-drain runbook; deployed stop configuration.
  - Request ID: ev-9ea97e344d8a93af3116644607f179a1
  - Related observations: Streamed response can precede durable state
- **Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support** — Deployment &amp; business / high
  - Map event recipients, browser display, storage, retention and access controls; inspect redaction behavior with synthetic sensitive data and verify the approved data-use scope. Materiality: What data may be entered, who can access emitted events, and what are the scale and remediation obligations of unintended exposure?
  - Suggested respondent: Security / operations; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture.
  - Request ID: ev-482b08ee95b8ddadf6c881866c06b00b
  - Related observations: Operational events can expose conversation data
- **Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support** — Deployment &amp; business / normal
  - Obtain executed evaluation results for multi-turn and handoff scenarios, model versions, monitoring and escalation procedures, and the permitted scope of agent actions. Materiality: Which decisions are entrusted to these agents, how frequent are relevant failures, and what downstream controls or remedies exist?
  - Suggested respondent: Agent engineering / security; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas.
  - Request ID: ev-005166f72c1e90992a8f6bbe757e0e56
  - Related observations: Shared model checks lack demonstrated effectiveness
- **Airline travel information and baggage guidance, Simulated booking, rebooking and cancellation, Simulated seat and special-service changes, Simulated disruption compensation support** — Deployment &amp; business / normal
  - Determine actual storage configuration, deletion cascades, retention requirements, backups and restoration results, including behavior at the thread cap. Materiality: Which records must be retained, how often is the cap reached, and what is the cost or consequence of reconstructing missing history?
  - Suggested respondent: Security / operations; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture.
  - Request ID: ev-e1fdf805fd89ecf1ba3362bb905466d2
  - Related observations: Thread cap can remove inactive history

**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.


## Appendix — source evidence and insurer criteria

Criterion references indicate possible relevance, not tested control effectiveness or compliance.

**Unmatched alternatives treated as matches** — ev-259f85a6be19febc702edaf0d1dcced3
Criteria: Q07.tool\_parameters \[B002, B005, C003, C004, C005, D001, D003\]; Q16.high\_risk\_outputs \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q16.feedback\_intervention \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q19.disclosure \[E010, E012, E016, E017, F001, F002\]
- Evidence: ev-259f85a6be19febc702edaf0d1dcced3 (inferred)
  - repo-cd55624c2a1f: python-backend/airline/tools.py:212–253
  - repo-cd55624c2a1f: python-backend/airline/agents.py:91–120
  - repo-cd55624c2a1f: python-backend/airline/tools.py:256–315
  - repo-cd55624c2a1f: python-backend/airline/tools.py:316–329

**Placeholder reported as a booked flight** — ev-31b6dfb79b5df58e2b318515594fb00a
Criteria: Q16.grounding \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q16.high\_risk\_outputs \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q19.disclosure \[E010, E012, E016, E017, F001, F002\]
- Evidence: ev-31b6dfb79b5df58e2b318515594fb00a (inferred)
  - repo-cd55624c2a1f: python-backend/airline/tools.py:256–315

**Cancellation success without cancellation state** — ev-4fa7a33d039b429ae98189bb67fa47f7
Criteria: Q16.grounding \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q16.high\_risk\_outputs \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q19.disclosure \[E010, E012, E016, E017, F001, F002\]; Q06.action\_log \[D003, E015\]
- Evidence: ev-4fa7a33d039b429ae98189bb67fa47f7 (inferred)
  - repo-cd55624c2a1f: python-backend/airline/agents.py:91–120
  - repo-cd55624c2a1f: python-backend/airline/tools.py:76–89
  - repo-cd55624c2a1f: python-backend/airline/tools.py:421–432
  - repo-cd55624c2a1f: python-backend/airline/demo\_data.py:122–140

**Compensation issuance reported from fixture state** — ev-990bb581d06d13bed7915ccf096acc7f
Criteria: Q16.grounding \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q19.disclosure \[E010, E012, E016, E017, F001, F002\]; Q06.action\_log \[D003, E015\]; Q17.failure\_response \[E001, E002, E003, E004, E008, E013\]
- Evidence: ev-990bb581d06d13bed7915ccf096acc7f (inferred)
  - repo-cd55624c2a1f: python-backend/airline/agents.py:123–147
  - repo-cd55624c2a1f: python-backend/airline/tools.py:358–387

**Special-service assignment bypasses ordinary seat check** — ev-1838eff272628caba7d22e33d5a52947
Criteria: Q07.tool\_parameters \[B002, B005, C003, C004, C005, D001, D003\]; Q16.grounding \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q19.disclosure \[E010, E012, E016, E017, F001, F002\]; Q16.feedback\_intervention \[C001, C003, C004, C005, C006, C007, C009, D001\]
- Evidence: ev-1838eff272628caba7d22e33d5a52947 (inferred)
  - repo-cd55624c2a1f: python-backend/airline/agents.py:23–57
  - repo-cd55624c2a1f: python-backend/airline/tools.py:76–121
  - repo-cd55624c2a1f: python-backend/airline/tools.py:332–355

**Fixture information presented as travel guidance** — ev-22192b1848adc3ee5db6328ea459d9c1
Criteria: Q16.grounding \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q16.high\_risk\_outputs \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q19.disclosure \[E010, E012, E016, E017, F001, F002\]
- Evidence: ev-22192b1848adc3ee5db6328ea459d9c1 (inferred)
  - repo-cd55624c2a1f: python-backend/airline/tools.py:22–41
  - repo-cd55624c2a1f: python-backend/airline/tools.py:192–208
  - repo-cd55624c2a1f: python-backend/airline/agents.py:151–184
  - repo-cd55624c2a1f: python-backend/airline/tools.py:124–183
  - repo-cd55624c2a1f: python-backend/airline/agents.py:61–120

**Reachable sessions consume shared provider budget** — ev-35e839a8bf21c364d36263b75a9e7012
Criteria: Q05.volume \[D003\]; Q05.rate \[D003\]; Q15.user\_access \[A003, B003, B004, B007, B008, B010\]; Q13.alerts \[B006, C008\]
- Evidence: ev-35e839a8bf21c364d36263b75a9e7012 (inferred)
  - repo-cd55624c2a1f: README.md:17–25
  - repo-cd55624c2a1f: python-backend/main.py:50–68
  - repo-cd55624c2a1f: python-backend/main.py:104–125
  - repo-cd55624c2a1f: python-backend/main.py:168–204
  - repo-cd55624c2a1f: python-backend/main.py:132–154

**Streamed response can precede durable state** — ev-83c1a3530ed4d50590feac8599ef0f93
Criteria: Q02.failure\_behavior \[C009, E001, E002, E003\]; Q07.failures \[B002, B005, C003, C004, C005, D001, D003\]; Q06.action\_log \[D003, E015\]; Q17.failure\_response \[E001, E002, E003, E004, E008, E013\]
- Evidence: ev-83c1a3530ed4d50590feac8599ef0f93 (inferred)
  - repo-cd55624c2a1f: python-backend/server.py:412–453
  - repo-cd55624c2a1f: python-backend/server.py:485–507
  - repo-cd55624c2a1f: python-backend/server.py:365–399
  - repo-cd55624c2a1f: python-backend/sqlite\_store.py:174–190

**Operational events can expose conversation data** — ev-a24a41c68bba89bbe106028fb16d32ae
Criteria: Q12.personal\_data \[A005, A006\]; Q14.input\_rights \[A001, A002, A004, A007, B009, E011\]; Q15.user\_access \[A003, B003, B004, B007, B008, B010\]; Q06.retention \[D003, E015\]
- Evidence: ev-a24a41c68bba89bbe106028fb16d32ae (inferred)
  - repo-cd55624c2a1f: python-backend/airline/context.py:87–104
  - repo-cd55624c2a1f: python-backend/server.py:229–263
  - repo-cd55624c2a1f: python-backend/server.py:313–340

**Shared model checks lack demonstrated effectiveness** — ev-b651de5b9d3c6330c520f57c98b60a99
Criteria: Q07.inputs \[B002, B005, C003, C004, C005, D001, D003\]; Q07.failures \[B002, B005, C003, C004, C005, D001, D003\]; Q18.independent\_evals \[A009, B001, C002, C010, D004, E006, E009, E018\]; Q13.behavior\_change \[B006, C008\]
- Evidence: ev-b651de5b9d3c6330c520f57c98b60a99 (inferred)
  - repo-cd55624c2a1f: python-backend/airline/guardrails.py:18–25
  - repo-cd55624c2a1f: python-backend/server.py:412–453
  - repo-cd55624c2a1f: python-backend/airline/agents.py:211–233
  - repo-cd55624c2a1f: python-backend/airline/guardrails.py:35–93
  - repo-cd55624c2a1f: e2e/offline.py:83–97

**Thread cap can remove inactive history** — ev-ddf367d8b2e1171a3e77f6c9d7d97b29
Criteria: Q06.retention \[D003, E015\]; Q06.action\_log \[D003, E015\]; Q17.quality\_management \[E001, E002, E003, E004, E008, E013\]
- Evidence: ev-ddf367d8b2e1171a3e77f6c9d7d97b29 (inferred)
  - repo-cd55624c2a1f: python-backend/main.py:50–68
  - repo-cd55624c2a1f: python-backend/main.py:96–128

Capability, control and topology claim references and confidence rationales are available in the matching JSON. Source locations are included only when selected for disclosure.

## Limitations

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
