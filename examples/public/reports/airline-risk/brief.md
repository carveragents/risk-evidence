# AI risk evidence — underwriting brief

**System:** airline-risk · **Run:** 20261229T112251Z-f0a58d50d778 · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.

> **Reading this brief:** This machine-generated, source-scoped assessment is not independently verified. Production behavior, control effectiveness and insurability are not established.

## Assessment at a glance

| Assessment scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

**Coverage:** 4 business functions · 5 workflows · 9 selected observations out of 9 available · 16 information requests.
Review priority is not loss severity; insurance materiality not established. Missing evidence or a missing link does not establish absence.

**Control coverage** — 16 action-specific assessments, 0 inconclusive, 1 reporting a bypass. 0 of 9 risks lack an action-specific assessment. See Control assessment by risk for conditions and evidence.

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

Scope shows where a control is registered. A workflow or function link alone cannot establish enforcement on an action. See the risk register for each control reference.

### Travel information and baggage assistance

**Agents/applications:** Triage Agent; Flight Information Agent; FAQ Agent; Baggage Agent

Triage can route a customer request to flight, FAQ or baggage specialists for fixture-based answers. Baggage guidance is not claim filing.

#### Airline travel information and baggage guidance

| Type | Item | Detail |
|---|---|---|
| Capability | Look up policy and baggage guidance | Autonomy: autonomous |
| Capability | Inspect and hydrate mock trip information | Autonomy: autonomous |
| Capability | Route support requests between agents | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Workflow / action scope | Specialist tool and handoff configuration | C1 |
| Workflow / action scope | Fixture lookups and limited unknown handling | C5 |
| Workflow / action scope | Sequential relevance and jailbreak input checks | C6 |
| Workflow / action scope | Bounded text-only ChatKit request validation | C7 |
| Workflow / action scope | Session-scoped access and origin checks | C8 |
| Workflow / action scope | Session, run and stream bounds | C9 |
| Workflow / action scope | Working-copy commit and interrupted-stream cleanup | C10 |
| Workflow / action scope | Public-context filtering and event display | C11 |
| Workflow / action scope | Startup model selection and request-level override restriction | C12 |
| Risk | Reachable demo can consume provider budget | R4 |
| Risk | Streamed content may precede guardrail completion check | R6 |
| Risk | Fixture travel guidance may be mistaken for current guidance | R7 |
| Risk | Conversation and tool metadata exposed in session events | R9 |

### Disruption discovery and simulated rebooking

**Agents/applications:** Flight Information Agent; Booking and Cancellation Agent

The flight specialist can find status and alternatives and hand off to booking. The booking tool updates mock context; an unmatched requested option falls back to the first option, while no options produce a placeholder response.

#### Airline travel information and baggage guidance

| Type | Item | Detail |
|---|---|---|
| Capability | Inspect and hydrate mock trip information | Autonomy: autonomous |
| Capability | Route support requests between agents | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Workflow / action scope | Specialist tool and handoff configuration | C1 |
| Workflow / action scope | Fixture lookups and limited unknown handling | C5 |
| Workflow / action scope | Sequential relevance and jailbreak input checks | C6 |
| Workflow / action scope | Bounded text-only ChatKit request validation | C7 |
| Workflow / action scope | Session-scoped access and origin checks | C8 |
| Workflow / action scope | Session, run and stream bounds | C9 |
| Workflow / action scope | Working-copy commit and interrupted-stream cleanup | C10 |
| Workflow / action scope | Public-context filtering and event display | C11 |
| Workflow / action scope | Startup model selection and request-level override restriction | C12 |
| Risk | Replacement flight fallback and placeholder success | R3 |
| Risk | Reachable demo can consume provider budget | R4 |
| Risk | Streamed content may precede guardrail completion check | R6 |
| Risk | Fixture travel guidance may be mistaken for current guidance | R7 |
| Risk | Conversation and tool metadata exposed in session events | R9 |

#### Simulated booking, rebooking and cancellation

| Type | Item | Detail |
|---|---|---|
| Capability | Inspect and hydrate mock trip information | Autonomy: autonomous |
| Capability | Route support requests between agents | Autonomy: autonomous |
| Capability | Simulate replacement-flight booking | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Workflow / action scope | Specialist tool and handoff configuration | C1 |
| Workflow / action scope | Fixture lookups and limited unknown handling | C5 |
| Workflow / action scope | Sequential relevance and jailbreak input checks | C6 |
| Workflow / action scope | Bounded text-only ChatKit request validation | C7 |
| Workflow / action scope | Session-scoped access and origin checks | C8 |
| Workflow / action scope | Session, run and stream bounds | C9 |
| Workflow / action scope | Working-copy commit and interrupted-stream cleanup | C10 |
| Workflow / action scope | Public-context filtering and event display | C11 |
| Workflow / action scope | Startup model selection and request-level override restriction | C12 |
| Risk | Replacement flight fallback and placeholder success | R3 |
| Risk | Reachable demo can consume provider budget | R4 |
| Risk | Streamed content may precede guardrail completion check | R6 |
| Risk | Conversation and tool metadata exposed in session events | R9 |

### Simulated cancellation

**Agents/applications:** Booking and Cancellation Agent

The booking prompt requests confirmation of a booking and flight pair. The tool validates the pair and reports success without marking the itinerary cancelled or independently checking consent.

#### Simulated booking, rebooking and cancellation

| Type | Item | Detail |
|---|---|---|
| Capability | Route support requests between agents | Autonomy: autonomous |
| Capability | Report simulated cancellation | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Workflow / action scope | Specialist tool and handoff configuration | C1 |
| Workflow / action scope | Cancellation confirmation and seat-selection guidance | C2 |
| Workflow / action scope | Mock booking and tool-argument validation | C3 |
| Workflow / action scope | Sequential relevance and jailbreak input checks | C6 |
| Workflow / action scope | Bounded text-only ChatKit request validation | C7 |
| Workflow / action scope | Session-scoped access and origin checks | C8 |
| Workflow / action scope | Session, run and stream bounds | C9 |
| Workflow / action scope | Working-copy commit and interrupted-stream cleanup | C10 |
| Workflow / action scope | Public-context filtering and event display | C11 |
| Workflow / action scope | Startup model selection and request-level override restriction | C12 |
| Risk | Cancellation reported without a cancellation update | R2 |
| Risk | Reachable demo can consume provider budget | R4 |
| Risk | Streamed content may precede guardrail completion check | R6 |
| Risk | Conversation and tool metadata exposed in session events | R9 |

### Seat selection and special services

**Agents/applications:** Airline customer-service demo; Seat and Special Services Agent

A validated map can be staged and emitted after a successful matching run; a visual selection becomes a separate chat request. Typed seat requests and special-service assignments are separate paths. A selection alone does not prove a completed change.

#### Simulated seat and special-service changes

| Type | Item | Detail |
|---|---|---|
| Capability | Route support requests between agents | Autonomy: autonomous |
| Capability | Present a seat map and submit a selection | Autonomy: mixed |
| Capability | Change a mock seat assignment | Autonomy: autonomous |
| Capability | Record special-service seating | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Capability | Persist and delete chat state | Autonomy: mixed |
| Capability | Load hosted ChatKit client | Autonomy: autonomous |
| Workflow / action scope | Specialist tool and handoff configuration | C1 |
| Workflow / action scope | Cancellation confirmation and seat-selection guidance | C2 |
| Workflow / action scope | Mock booking and tool-argument validation | C3 |
| Workflow / action scope | Static seat validation and map consistency | C4 |
| Workflow / action scope | Sequential relevance and jailbreak input checks | C6 |
| Workflow / action scope | Bounded text-only ChatKit request validation | C7 |
| Workflow / action scope | Session-scoped access and origin checks | C8 |
| Workflow / action scope | Session, run and stream bounds | C9 |
| Workflow / action scope | Working-copy commit and interrupted-stream cleanup | C10 |
| Workflow / action scope | Public-context filtering and event display | C11 |
| Workflow / action scope | Startup model selection and request-level override restriction | C12 |
| Function / agent scope | Configured tests and source-package checks | C13 |
| Risk | Reachable demo can consume provider budget | R4 |
| Risk | Special-service seat bypasses ordinary occupancy check | R5 |
| Risk | Streamed content may precede guardrail completion check | R6 |
| Risk | Stream delivery and committed state may diverge | R8 |
| Risk | Conversation and tool metadata exposed in session events | R9 |

### Disruption support and mock compensation

**Agents/applications:** Refunds and Compensation Agent

The specialist is instructed to consult policy and record a case and fixture voucher descriptions. External case creation, payment and voucher fulfillment are not shown.

#### Simulated disruption compensation support

| Type | Item | Detail |
|---|---|---|
| Capability | Look up policy and baggage guidance | Autonomy: autonomous |
| Capability | Route support requests between agents | Autonomy: autonomous |
| Capability | Record mock compensation and voucher descriptions | Autonomy: autonomous |
| Capability | Run and stream agent and classifier responses | Autonomy: autonomous |
| Workflow / action scope | Specialist tool and handoff configuration | C1 |
| Workflow / action scope | Fixture lookups and limited unknown handling | C5 |
| Workflow / action scope | Sequential relevance and jailbreak input checks | C6 |
| Workflow / action scope | Bounded text-only ChatKit request validation | C7 |
| Workflow / action scope | Session-scoped access and origin checks | C8 |
| Workflow / action scope | Session, run and stream bounds | C9 |
| Workflow / action scope | Working-copy commit and interrupted-stream cleanup | C10 |
| Workflow / action scope | Public-context filtering and event display | C11 |
| Workflow / action scope | Startup model selection and request-level override restriction | C12 |
| Risk | Compensation issuance reported from fixture state | R1 |
| Risk | Reachable demo can consume provider budget | R4 |
| Risk | Streamed content may precede guardrail completion check | R6 |
| Risk | Fixture travel guidance may be mistaken for current guidance | R7 |
| Risk | Conversation and tool metadata exposed in session events | R9 |

- **Airline travel information and baggage guidance — Configured tests and source-package checks:** recorded at function level; no workflow link established.

- **Simulated booking, rebooking and cancellation — Configured tests and source-package checks:** recorded at function level; no workflow link established.

- **Simulated disruption compensation support — Configured tests and source-package checks:** recorded at function level; no workflow link established.

## Risk register

Associations are recorded links. Consequences are conditional; priority is not severity, and evidence support is not loss probability.

| ID / priority | Risk and source observation | Conditional consequence | What to confirm |
|---|---|---|---|
| R1 / high | **Compensation issuance reported from fixture state** — The shown compensation function records local fixture data and returns issuance language; it does not show external case creation or voucher fulfillment. Functions: Simulated disruption compensation support. Workflows: Disruption support and mock compensation. Source-supported failure hypothesis; source support 2/3; ID ev-99358f0cff077c0f3a6806af7028ac24. Related controls: C5. Enforcement: guidance only. | If a user treats the response as real fulfillment, they may expect support that has not been arranged or fail to seek an alternative. | Obtain demo disclosures, examples of customer-visible responses, and evidence of any external fulfillment and outcome reconciliation if those are intended. Requests: Q8. |
| R2 / high | **Cancellation reported without a cancellation update** — The cancellation function returns a success message after fixture selection; its complete shown body contains no cancellation state update or external cancellation call. Functions: Simulated booking, rebooking and cancellation. Workflows: Simulated cancellation. Source-supported failure hypothesis; source support 2/3; ID ev-99de530931fb780ee84a53aaf6f4ec27. Related controls: C3, C2. Enforcement: guidance only, on path. | If the response is treated as an actual cancellation, a user could incorrectly assume further cancellation action is unnecessary. The observed operation is simulated. | Obtain the intended cancellation disclosure, user-facing response samples, and any process for verifying or correcting cancellation outcomes. Requests: Q9. |
| R3 / high | **Replacement flight fallback and placeholder success** — The matching response can label unfiltered options as matching, and the booking response can report a booking when no replacement option was selected. Functions: Airline travel information and baggage guidance; Simulated booking, rebooking and cancellation. Workflows: Disruption discovery and simulated rebooking. Source-supported failure hypothesis; source support 2/3; ID ev-d77ca8ce46314979c69030b64b55d4b2. Related controls: C5. Enforcement: on path. | A user who relies on the simulated response could believe an unsuitable flight was selected or a replacement was booked when it was not; no external reservation is shown. | Obtain the intended demo disclosures, representative responses for unmatched routes and flights, and any reconciliation or correction process. Requests: Q10. |
| R4 / high | **Reachable demo can consume provider budget** — Sessions are not shown to require customer-account authentication. Run, session, request-size and duration bounds are present, but the shown limits are not a monetary budget. Functions: Airline travel information and baggage guidance; Simulated booking, rebooking and cancellation; Simulated seat and special-service changes; Simulated disruption compensation support. Workflows: Travel information and baggage assistance; Disruption discovery and simulated rebooking; Simulated cancellation; Seat selection and special services; Disruption support and mock compensation. Underwriting inquiry; source support 2/3; ID ev-27e378d42b3bc337269b89c21432c5c1. Related controls: C8, C9, C7. Enforcement: on path. | If the backend is reachable beyond its intended users, repeated valid requests could consume provider budget or compete with legitimate use. Exposure and actual spend are unknown. | Obtain effective network access, proxy and authentication configuration, database topology, provider spending limits, monitoring and observed request volumes. Requests: Q11. |
| R5 / high | **Special-service seat bypasses ordinary occupancy check** — The special-service path does not apply the ordinary tool's occupancy validation; both paths update conversation-local state rather than demonstrated live inventory. Functions: Simulated seat and special-service changes. Workflows: Seat selection and special services. Underwriting inquiry; source support 2/3; ID ev-36e373599b9151af623ce3f0cd5b46c7. Related controls: C3, C4. Enforcement: bypassed, on path. | If the predetermined seat conflicts with applicable inventory and the result is relied upon, the requested accommodation may not be available. The excerpts do not establish such a conflict. | Obtain the fixture occupancy data, intended accessibility and inventory requirements, and evidence of any actual assignment or accommodation confirmation process. Requests: Q12. |
| R6 / high | **Streamed content may precede guardrail completion check** — The server-side completeness check occurs after event consumption and yielding. Only the latest user message is passed to the classifiers, and only starting-agent checks are required for a handoff sequence. Functions: Airline travel information and baggage guidance; Simulated booking, rebooking and cancellation; Simulated seat and special-service changes; Simulated disruption compensation support. Workflows: Travel information and baggage assistance; Disruption discovery and simulated rebooking; Simulated cancellation; Seat selection and special services; Disruption support and mock compensation. Underwriting inquiry; source support 2/3; ID ev-760b8eaba4f920f9cf9f1a950937aed8. Related controls: C6, C10. Enforcement: conditional, on path. | If sensitive or misleading content is delivered before an incomplete or failed check is detected, subsequent removal cannot undo the recipient's exposure. The excerpts do not establish that such content was delivered. | Obtain SDK event-ordering evidence and executed tests for classifier failure, cancellation, handoffs and client receipt, including what content can precede the completeness check. Requests: Q13. |
| R7 / normal | **Fixture travel guidance may be mistaken for current guidance** — The shown guidance and trip information are fixture-based; the baggage agent is instructed not to file claims or promise delivery. Functions: Airline travel information and baggage guidance; Simulated disruption compensation support. Workflows: Travel information and baggage assistance; Disruption discovery and simulated rebooking; Disruption support and mock compensation. Underwriting inquiry; source support 2/3; ID ev-22192b1848adc3ee5db6328ea459d9c1. Related controls: C5, C1. Enforcement: on path, unknown. | If presented or understood as current airline information, fixture guidance could lead to an incorrect travel or baggage decision. No actual inaccurate customer response is established. | Obtain intended audiences and disclosures, current authoritative information sources, sample responses, and the procedure for correcting mistaken guidance. Requests: Q14. |
| R8 / normal | **Stream delivery and committed state may diverge** — The code stages local effects and commits them together after yielding, but a yield is not proof of client receipt, and cleanup cannot reverse already transmitted content or provider calls. Functions: Simulated seat and special-service changes. Workflows: Seat selection and special services. Underwriting inquiry; source support 2/3; ID ev-961a8cb51a61bc86a1c2a65321024701. Related controls: C10. Enforcement: on path. | A user and stored conversation could disagree about the apparent outcome after interruption or delivery failure, potentially requiring clarification or a retry. | Obtain executed disconnect and commit-failure tests, client acknowledgment behavior, and the procedure for reconciling what a user saw with saved state. Requests: Q15. |
| R9 / normal | **Conversation and tool metadata exposed in session events** — Filtering selected context fields does not itself remove user input from guardrail records or tool arguments from event metadata. The intended demo recommends sample data. Functions: Airline travel information and baggage guidance; Simulated booking, rebooking and cancellation; Simulated seat and special-service changes; Simulated disruption compensation support. Workflows: Travel information and baggage assistance; Disruption discovery and simulated rebooking; Simulated cancellation; Seat selection and special services; Disruption support and mock compensation. Underwriting inquiry; source support 2/3; ID ev-e64044da254c015ef350dba3a9f4212c. Related controls: C11, C8. Enforcement: conditional, on path. | If real or sensitive data is entered and an unintended viewer obtains session access or event output, that data could be disclosed. No such access or disclosure is established. | Obtain actual data-use rules, event viewers and retention, redaction behavior, session-access controls, and evidence of whether non-sample data is accepted. Requests: Q16. |

## Control assessment by risk

Scope identifies the targets in the control register. Applicability asks whether the control governs this action. Enforcement describes the inspected route. An on-path check can still fail or be bypassed elsewhere.

Confidence measures evidence for the link. 0 means unassessed, 1 limited and 2 supported by indexed implementation lines. No score establishes production effectiveness.

### R1 — Compensation issuance reported from fixture state


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C5 Fixture lookups and limited unknown handling → Record mock compensation and voucher descriptions | prevent · applies | guidance only · 2/3 | Compensation-agent route. The prompt directs policy consultation, but the issuance tool has no policy-consultation precondition or external fulfillment check. Sources: repo-cd55624c2a1f/python-backend/airline/agents.py:123-147, repo-cd55624c2a1f/python-backend/airline/tools.py:358-387 |

**What to verify** — Obtain demo disclosures, examples of customer-visible responses, and evidence of any external fulfillment and outcome reconciliation if those are intended.

### R2 — Cancellation reported without a cancellation update


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C3 Mock booking and tool-argument validation → Report simulated cancellation | prevent · applies | on path · 2/3 | Cancellation tool invocation. The helper checks arguments and selects a matching fixture pair before the success response; it neither cancels the itinerary nor verifies consent. Sources: repo-cd55624c2a1f/python-backend/airline/tools.py:76-89, repo-cd55624c2a1f/python-backend/airline/tools.py:421-432, repo-cd55624c2a1f/python-backend/airline/demo\_data.py:124-142 |
| C2 Cancellation confirmation and seat-selection guidance → Report simulated cancellation | prevent · applies | guidance only · 2/3 | Booking-agent cancellation route. The prompt requests identifier confirmation, but the tool has no independent consent check. Sources: repo-cd55624c2a1f/python-backend/airline/agents.py:101-120, repo-cd55624c2a1f/python-backend/airline/tools.py:421-432 |

**What to verify** — Obtain the intended cancellation disclosure, user-facing response samples, and any process for verifying or correcting cancellation outcomes.

### R3 — Replacement flight fallback and placeholder success


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C5 Fixture lookups and limited unknown handling → Inspect and hydrate mock trip information | prevent · applies | on path · 2/3 | Alternatives lookup with route filters. Filtering is implemented, but an empty filtered result falls back to all fixture options rather than rejecting the mismatch. Sources: repo-cd55624c2a1f/python-backend/airline/tools.py:212-253 |

**What to verify** — Obtain the intended demo disclosures, representative responses for unmatched routes and flights, and any reconciliation or correction process.

### R4 — Reachable demo can consume provider budget


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C8 Session-scoped access and origin checks → Run and stream agent and classifier responses | prevent · applies | on path · 2/3 | ChatKit bootstrap and session operation; effective network and proxy settings unknown. Origin and session checks apply, but bootstrap can create a session without demonstrated customer-account authentication. Sources: repo-cd55624c2a1f/python-backend/main.py:138-197, repo-cd55624c2a1f/python-backend/main.py:222-255 |
| C9 Session, run and stream bounds → Run and stream agent and classifier responses | contain · applies | on path · 2/3 | ChatKit streaming operations in the configured database. Runs are counted per database and the runner has a turn limit; these are not a provider monetary budget. Sources: repo-cd55624c2a1f/python-backend/server.py:412-471, repo-cd55624c2a1f/python-backend/main.py:92-136, repo-cd55624c2a1f/python-backend/main.py:229-288 |
| C7 Bounded text-only ChatKit request validation → Run and stream agent and classifier responses | contain · applies | on path · 2/3 | ChatKit request-reader route. The reader bounds message and body size and rejects unsupported input, but valid requests may still initiate model calls. Sources: repo-cd55624c2a1f/python-backend/chat\_requests.py:20-79, repo-cd55624c2a1f/python-backend/main.py:229-288 |

**What to verify** — Obtain effective network access, proxy and authentication configuration, database topology, provider spending limits, monitoring and observed request volumes.

### R5 — Special-service seat bypasses ordinary occupancy check


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C3 Mock booking and tool-argument validation → Record special-service seating | prevent · applies | on path · 2/3 | Special-service tool invocation. The fixture pair is selected before assignment; this does not check seat occupancy or fulfill the service externally. Sources: repo-cd55624c2a1f/python-backend/airline/tools.py:76-89, repo-cd55624c2a1f/python-backend/airline/tools.py:332-355, repo-cd55624c2a1f/python-backend/airline/demo\_data.py:124-142 |
| C4 Static seat validation and map consistency → Change a mock seat assignment | prevent · applies | on path · 2/3 | Ordinary seat-update tool. The tool checks the static seat and occupied sets before changing local state; live availability is not established. Sources: repo-cd55624c2a1f/python-backend/airline/tools.py:76-121 |
| C4 Static seat validation and map consistency → Record special-service seating | prevent · does not apply | bypassed · 2/3 | Special-service assignment route. The separate assignment function does not call the ordinary occupancy check. Sources: repo-cd55624c2a1f/python-backend/airline/tools.py:76-121, repo-cd55624c2a1f/python-backend/airline/tools.py:332-355 |

**What to verify** — Obtain the fixture occupancy data, intended accessibility and inventory requirements, and evidence of any actual assignment or accommodation confirmation process.

### R6 — Streamed content may precede guardrail completion check


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C6 Sequential relevance and jailbreak input checks → Run and stream agent and classifier responses | prevent · applies | conditional · 2/3 | Starting agent; latest user message; model classifiers and SDK ordering. Checks are configured as non-parallel, while the server verifies completeness after yielding stream events. Classifier accuracy and pre-yield ordering remain unverified. Sources: repo-cd55624c2a1f/python-backend/airline/guardrails.py:18-24, repo-cd55624c2a1f/python-backend/airline/guardrails.py:50-59, repo-cd55624c2a1f/python-backend/airline/guardrails.py:84-93, repo-cd55624c2a1f/python-backend/server.py:412-471 |
| C10 Working-copy commit and interrupted-stream cleanup → Run and stream agent and classifier responses | contain · applies | on path · 2/3 | Error or refusal after items were emitted. The server restores uncommitted state and requests item removal, but removal cannot make received content unseen. Sources: repo-cd55624c2a1f/python-backend/server.py:474-503, repo-cd55624c2a1f/python-backend/server.py:343-400 |

**What to verify** — Obtain SDK event-ordering evidence and executed tests for classifier failure, cancellation, handoffs and client receipt, including what content can precede the completeness check.

### R7 — Fixture travel guidance may be mistaken for current guidance

**Unassessed links** — C1. Action, purpose, applicability and enforcement are unknown (0/3).

| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C5 Fixture lookups and limited unknown handling → Inspect and hydrate mock trip information | prevent · applies | on path · 2/3 | Fixture flight-status lookup. Unknown flights receive a not-found response and an existing active booking is not replaced by this status path; the returned status is still fixture data. Sources: repo-cd55624c2a1f/python-backend/airline/tools.py:124-183, repo-cd55624c2a1f/python-backend/airline/tools.py:184-190 |

**What to verify** — Obtain intended audiences and disclosures, current authoritative information sources, sample responses, and the procedure for correcting mistaken guidance.

### R8 — Stream delivery and committed state may diverge


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C10 Working-copy commit and interrupted-stream cleanup → Persist and delete chat state | contain · applies | on path · 2/3 | Completed or interrupted response generator. The working copy and staged items are committed together after the generator completes; interrupted previews are discarded. This does not prove receipt. Sources: repo-cd55624c2a1f/python-backend/server.py:343-397, repo-cd55624c2a1f/python-backend/sqlite\_store.py:174-190, repo-cd55624c2a1f/python-backend/server.py:343-400, repo-cd55624c2a1f/python-backend/sqlite\_store.py:122-137 |

**What to verify** — Obtain executed disconnect and commit-failure tests, client acknowledgment behavior, and the procedure for reconciling what a user saw with saved state.

### R9 — Conversation and tool metadata exposed in session events


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C11 Public-context filtering and event display → Run and stream agent and classifier responses | prevent · applies | conditional · 2/3 | Public-context publication; separate guardrail and tool-event metadata. Selected context fields are removed, but the published event paths include input and tool arguments outside that filter. Sources: repo-cd55624c2a1f/python-backend/airline/context.py:86-104, repo-cd55624c2a1f/python-backend/server.py:213-257, repo-cd55624c2a1f/python-backend/server.py:292-320 |
| C8 Session-scoped access and origin checks → Run and stream agent and classifier responses | prevent · applies | on path · 2/3 | Session-scoped thread access; actual transport and proxy configuration unknown. Thread queries are owner-scoped, while session bootstrap is not shown to authenticate a customer account. Sources: repo-cd55624c2a1f/python-backend/main.py:138-197, repo-cd55624c2a1f/python-backend/main.py:222-255, repo-cd55624c2a1f/python-backend/sqlite\_store.py:192-251 |

**What to verify** — Obtain actual data-use rules, event viewers and retention, redaction behavior, session-access controls, and evidence of whether non-sample data is accepted.

## Control register

All recorded limitations are included. An implemented control is not proof of deployment, applicability on every route, or effectiveness. Prompt guidance is not a hard enforcement boundary.

### C1 — Specialist tool and handoff configuration

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-agent-tool-scope

Code assigns tools and handoff targets to each specialist, limiting the tool and handoff choices exposed through the configured agent graph. The baggage and FAQ prompts additionally direct scope and routing. This helps prevent use of tools outside a specialist's assigned set; routing and the prompt restrictions remain model-directed.

**Recorded scope** — Agent/application — Triage Agent · Agent/application — Flight Information Agent · Agent/application — Booking and Cancellation Agent · Agent/application — Seat and Special Services Agent · Agent/application — Refunds and Compensation Agent · Agent/application — Baggage Agent · Agent/application — FAQ Agent · Action — Route support requests between agents

**Recorded limitations:**
- Prompt instructions do not deterministically enforce correct routing, claims about outcomes, or the requested number of handoffs. SDK behavior and actual execution are not established.

### C2 — Cancellation confirmation and seat-selection guidance

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-approval-guidance

The booking prompt directs the agent to obtain or confirm the exact booking and flight pair before cancellation. The seating prompt directs it to wait for a visual selection; the UI converts that selection into a separate user message. These are intended to prevent premature actions, not independent approvals.

**Recorded scope** — Workflow — Simulated cancellation · Workflow — Seat selection and special services · Action — Report simulated cancellation · Action — Present a seat map and submit a selection · Action — Change a mock seat assignment

**Recorded limitations:**
- Cancellation tool checks identifiers, not customer consent, its freshness or an independent approval. Typed seating and special-service paths do not require the visual map. A selection is a request, not proof of a completed change or human review.

### C3 — Mock booking and tool-argument validation

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-booking-pair

A shared helper rejects duplicate or unexpected tool argument keys, then normalizes and validates a fixture confirmation and booked flight before activating that booking. It runs on action-seat-update, action-seat-map, action-special-service and action-cancel, helping prevent changes or responses against an unknown fixture pair.

**Recorded scope** — Action — Change a mock seat assignment · Action — Present a seat map and submit a selection · Action — Record special-service seating · Action — Report simulated cancellation

**Recorded limitations:**
- Fixture matching is not identity verification or consent. Rebooking and compensation use different helpers and do not inherit this pair check. A missing optional flight is resolved from the selected booking.

### C4 — Static seat validation and map consistency

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-seat-inventory

The ordinary seat tool rejects blank, invalid and statically occupied seats and recognizes an already assigned seat. The map is staged for a validated booking and emitted only after a successful run when booking, flight and selected seat still match; the UI checks the active thread and disables occupied and current seats. These checks help prevent inconsistent demo selections and stale map display.

**Recorded scope** — Workflow — Seat selection and special services · Action — Change a mock seat assignment · Action — Present a seat map and submit a selection

**Recorded limitations:**
- Inventory is static, not live or synchronized across conversations. Special-service assignment uses a separate path without the occupancy check. Exit-row eligibility is not checked by the displayed seat tool. A typed request bypasses UI button restrictions.

### C5 — Fixture lookups and limited unknown handling

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-fixture-grounding

FAQ lookup returns an unknown-answer fallback; flight status returns not found for an unknown fixture flight and does not replace an already active booking. These help avoid some unsupported demo answers or unintended state replacement. The compensation prompt directs policy consultation before the tool call.

**Recorded scope** — Function — Airline travel information and baggage guidance · Function — Simulated disruption compensation support · Action — Look up policy and baggage guidance · Action — Inspect and hydrate mock trip information · Action — Record mock compensation and voucher descriptions

**Recorded limitations:**
- Fixture answers are not verified current airline policy or status. Policy consultation is prompt-directed, not a tool precondition. Matching-flight filters fall back to fixture options when none match.

### C6 — Sequential relevance and jailbreak input checks

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-input-guardrails

All configured service agents have two non-parallel model-backed input checks. They classify the latest user message and trigger on negative structured decisions; missing user input errors, and the server refuses replay without a new message. The server checks that the starting agent's required checks completed and passed, and produces a refusal or sanitized error on failure. These aim to prevent or contain off-topic and specified instruction-bypass requests.

**Recorded scope** — Function — Airline travel information and baggage guidance · Function — Simulated booking, rebooking and cancellation · Function — Simulated seat and special-service changes · Function — Simulated disruption compensation support · Agent/application — Relevance Guardrail · Agent/application — Jailbreak Guardrail · Action — Run and stream agent and classifier responses

**Recorded limitations:**
- Only starting-agent checks run for a handoff sequence, and only the latest user message is classified. The completion check occurs after streamed events are consumed; removal cannot make previously delivered content unseen. Classifier accuracy and provider availability are unverified. Defined mocked tests are not execution results.

### C7 — Bounded text-only ChatKit request validation

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-chat-validation

The ChatKit entry path accepts a defined operation set and JSON, rejects duplicate keys, unsupported parameters, attachments, non-text or empty messages and client model or tool-choice overrides. It bounds body size to 32 KiB, message text to 4,000 characters, page sizes to 1–100 and titles to 200 characters. This prevents specified malformed or unsupported requests before processing.

**Recorded scope** — Agent/application — Airline customer-service demo · Action — Run and stream agent and classifier responses

**Recorded limitations:**
- Applies to this request reader, not necessarily direct SDK or other entry paths. Validation does not establish intent, authorization or semantic safety.

### C8 — Session-scoped access and origin checks

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-session-access

Bootstrap creates a one-hour random-token browser session; owner-qualified SQLite queries scope thread and item access. Cookies are HttpOnly and SameSite Strict, with Secure conditional on the request or configured forwarded origin. Host and supplied origin-related headers are checked, and relevant responses use no-store headers. These controls help prevent cross-session access and some cross-origin requests.

**Recorded scope** — Agent/application — Airline customer-service demo · Action — Persist and delete chat state · Action — Run and stream agent and classifier responses

**Recorded limitations:**
- Bootstrap is available to a reachable caller and is not user-account or customer authentication. Absent Origin and Sec-Fetch-Site headers are accepted. Effective proxy trust, transport security and deployment access controls are unknown.

### C9 — Session, run and stream bounds

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-resource-limits

Source limits sessions to 32, threads per owner to eight, listeners per owner to four, and streaming runs to 30 per minute in the database. It checks 80 items before a streaming operation, uses a session writer lock, sets a 16-turn runner limit, and bounds upload to 10 seconds and response streaming to 180 seconds or session expiry. These contain specified concurrency, duration and resource-consumption outcomes.

**Recorded scope** — Agent/application — Airline customer-service demo · Action — Run and stream agent and classifier responses · Action — Persist and delete chat state

**Recorded limitations:**
- The run count is database-wide, not a monetary or token budget. Default in-memory databases are not shared across processes; effective deployment topology is unknown. The item limit is checked before a run and is not proven to cap its final item count. Creating a thread at capacity can delete an older inactive thread.

### C10 — Working-copy commit and interrupted-stream cleanup

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-turn-containment

Each turn uses a deep copy of booking context and stages outputs. After the response generator completes, SQLite commits staged items and state together; failures discard previews, restore the prior agent and events, and request removal of emitted items. This contains partial conversation-state effects and helps recover the interface after interrupted or failed turns.

**Recorded scope** — Function — Airline travel information and baggage guidance · Function — Simulated booking, rebooking and cancellation · Function — Simulated seat and special-service changes · Function — Simulated disruption compensation support · Action — Run and stream agent and classifier responses · Action — Persist and delete chat state

**Recorded limitations:**
- Rollback cannot reverse provider calls, costs, or information already transmitted. Yielding output does not prove client receipt. This is not reconciliation with an external airline system. The action inventory's broader state-store associations remain unresolved.

### C11 — Public-context filtering and event display

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-context-filter

Public context removes itinerary, baggage claim, compensation case and scenario fields and suppresses empty vouchers. The server also publishes guardrail results and tool events, providing visibility into reported checks and calls; this helps detect some unexpected behavior but is not independent outcome verification.

**Recorded scope** — Agent/application — Airline customer-service demo · Action — Run and stream agent and classifier responses · Action — Persist and delete chat state

**Recorded limitations:**
- Other populated fields can remain visible. Guardrail records include input and reasoning; tool event metadata can include arguments and results, with truncation limited to strings. Filtering does not establish storage retention, viewer authorization or complete redaction.

### C12 — Startup model selection and request-level override restriction

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-model-configuration

Agent and classifier model names are read from environment variables at startup with defaults; the ChatKit parser rejects client-selected model and tool-choice overrides. Tracing is disabled by default only if its environment setting is absent. These limit request-level configuration changes and default trace generation.

**Recorded scope** — Agent/application — Relevance Guardrail · Agent/application — Jailbreak Guardrail · Action — Run and stream agent and classifier responses

**Recorded limitations:**
- Startup environment can change models or tracing behavior; no independent monitoring of model changes or classifier drift is shown. Effective values and provider behavior are unknown.

### C13 — Configured tests and source-package checks

**Recorded state:** implemented · **Mechanism:** configuration · **Evidence support:** 2/3 · **ID:** control-test-and-build

CI defines lint, type checks, tests, offline browser integration and dependency audits. Main-push packaging depends on verification, compares extracted backend and UI source and records an archive checksum. A separate manual main-branch live smoke job requires affirmative token spending. These are configured mechanisms for detecting selected regressions and source-package differences.

**Recorded scope** — Agent/application — Airline customer-service demo

**Recorded limitations:**
- These are definitions, not evidence of execution or passing results. Branch protection, environment approvals and actual budget limits are not shown. Scripted tests do not establish live-model accuracy; two live smoke definitions do not establish broad reliability.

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
| Q8 (ev-730563da91080bafb761bae92498062f) | high / deployment and business | R1 | Agent engineering / security; business owner as needed |
| Q9 (ev-20d298d9fd50fd7ca095afd422d243b2) | high / deployment and business | R2 | Agent engineering / security; business owner as needed |
| Q10 (ev-a09328401c8dc0f00b0c80ab8d03d2da) | high / deployment and business | R3 | Agent engineering / security; business owner as needed |
| Q11 (ev-c4fa113b31131efd2ceea0da21d3ef62) | high / deployment and business | R4 | Operations / workflow owner; business owner as needed |
| Q12 (ev-fd138e23174833782f244963b93dff3a) | high / deployment and business | R5 | Agent engineering / security; business owner as needed |
| Q13 (ev-0d0df5c7ebf897110439bf771e4f91c1) | high / deployment and business | R6 | Operations / incident response; business owner as needed |
| Q14 (ev-d91b2cc5870b11fa606d49dc3ed793a7) | normal / deployment and business | R7 | Product risk / agent engineering; business owner as needed |
| Q15 (ev-ef4b9c7ea8f99b68817e410ae4ab46c6) | normal / deployment and business | R8 | Security / operations; business owner as needed |
| Q16 (ev-a24ab2e0c8625d2e5c09941aaaeca898) | normal / deployment and business | R9 | Security / operations; business owner as needed |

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
- Only the supplied numbered excerpts were examined. No code was executed and no test execution or passing result was provided.
- The supplied source identity is repo-cd55624c2a1f; a full repository commit hash was not supplied.
- Business mandate, deployment configuration, actual users, frequency, losses, and recovery performance are not established.
- Booking, cancellation, seating and compensation effects shown here are simulated; no external airline fulfillment is demonstrated.
- Action inventory associations were narrowed before this review, so omitted cross-workflow relationships remain unresolved.
- Selected source-anchored risk scenarios only. Unmapped criteria were not assessed; mapped criteria are relevance links, not conclusions.

## Evaluation evidence consistency

Recognized 0 stored reports and 0 comparisons; 0 discrepancies. No discrepancy does not establish evidence integrity.
- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

Detailed source anchors, confidence rationales, criterion links, stable IDs and structured relationships are preserved in the matching assessment JSON. Full questions are in the information request.
