# airline-risk ontology

Version 1 · draft at scan time · 65 concepts · 79 relationships

Arrows show containment from domain to business function to workflow. A standalone node has no direct parent shown here.

```mermaid
flowchart TD
    n0["Domain · Airline customer service"]
    n1["Business Function · Passenger support"]
    n2["Business Function · Travel disruption assistance"]
    n3["Workflow · Airline support conversation"]
    n4["Workflow · Compensation support workflow"]
    n5["Workflow · Disruption rebooking workflow"]
    n6["Workflow · Seat selection workflow"]
    n7["Workflow · Simulated cancellation workflow"]
    n0 --> n1
    n0 --> n2
    n1 --> n3
    n1 --> n6
    n1 --> n7
    n2 --> n4
    n2 --> n5
```

Source commit 7115e7e47a342d98364ff03141e4f1638c9568ef · [Full evidence and identifiers](ontology.json) · [Schema](ontology.schema.json)

## Review questions

### Ambiguities (8)

- The booking tool falls back to the first fixture option when a requested flight does not match and returns a placeholder booking when no options exist; the intended passenger outcome in those cases is unresolved (repo-cd55624c2a1f:python-backend/airline/tools.py, lines 269–298).
- Cancellation requires identifier confirmation in the agent prompt, but the tool validates identifiers without independently establishing customer confirmation (repo-cd55624c2a1f:python-backend/airline/agents.py, lines 101–104; repo-cd55624c2a1f:python-backend/airline/tools.py, lines 421–432).
- Special-service seating assigns a fixed preferred seat without the ordinary seat tool's static occupancy check; whether this difference is intentional is unresolved (repo-cd55624c2a1f:python-backend/airline/tools.py, lines 98–109 and 341–359).
- The compensation tool records fixture voucher descriptions and a case identifier; external case creation, payment, refund execution and voucher fulfillment are not established (repo-cd55624c2a1f:python-backend/airline/tools.py, lines 362–389).
- The fixed simulated\_booking\_management capability describes alternative lookup and itinerary updates, not cancellation; assigning simulated\_cancellation to it would blur distinct behaviors.
- The fixed conversation\_observability capability has no corresponding display or publish ACTION key. The hosted ChatKit script likewise has no script-loading ACTION key.
- The fixed inventory has no refusal ACTION, user-message ENTITY, seat-map ENTITY or cancellation-result ENTITY, so their otherwise relevant event and action links cannot be expressed without adding nodes.
- The confirmed replacement status applies to the selected fixture option path; the placeholder booking path does not create that status.

### Contradictions (4)

- repo-cd55624c2a1f:python-backend/airline/tools.py describes cancel\_flight as cancelling a flight and returns a success message, but its implementation does not remove or mark the itinerary cancelled. repo-cd55624c2a1f:README.md explicitly describes the flow as simulated and says the itinerary remains unchanged. The simulate\_cancellation concept is marked CONFLICTING.
- repo-cd55624c2a1f:python-backend/airline/tools.py cancel\_flight describes and reports cancellation, but its body validates the fixture pair and returns success without removing the itinerary; repo-cd55624c2a1f:README.md explicitly documents the unchanged mock itinerary. This affects simulate\_cancellation, which is already marked CONFLICTING.
- repo-cd55624c2a1f:python-backend/airline/agents.py directs special-service seating to a tool that selects a fixed preferred seat; repo-cd55624c2a1f:python-backend/airline/tools.py checks static occupancy for ordinary seat updates but not for special-service assignments. The ordinary-seat constraint should not be generalized to special-service seating.
- repo-cd55624c2a1f:python-backend/airline/agents.py directs confirmation of cancellation identifiers before the tool call; repo-cd55624c2a1f:python-backend/airline/tools.py validates the supplied pair but does not independently verify customer confirmation or consent.

### Limitations (16)

- First pass only: relationships and unmapped reference IDs are deferred as requested.
- The semantic inventory was reviewed, but not every catalogued source was read directly. The listed concepts are candidates, not a completeness claim.
- The five FastAPI routes observed in repo-cd55624c2a1f:python-backend/main.py are bootstrap, ChatKit operations, state, state stream and health. ChatKit operations are restricted by repo-cd55624c2a1f:python-backend/chat\_requests.py; this pass does not enumerate framework-internal SDK endpoints.
- No repository code or tests were executed. Test definitions are not passing results, and no deployment, production usage, effective access controls or human review is established.
- Booking, seat, cancellation and compensation effects are fixture or conversation-state effects. No live airline, payment or voucher-fulfillment integration was established from the inspected tools.
- Model screening is probabilistic; classifier accuracy and effective runtime model configuration require separate evidence. Prompt instructions are not equivalent to deterministic enforcement.
- A removed streamed item or rolled-back state does not establish that previously streamed content was never received. repo-cd55624c2a1f:python-backend/server.py records tool arguments, results and classifier information in activity data; actual audience, retention and downstream handling remain unresolved.
- The public context filter hides selected fields but does not remove every potentially sensitive field. Obtain effective deployment, data-flow, storage protection, retention and access-control evidence before operational conclusions.
- No approved ontology keys were supplied. Domain and business-function labels are analytical groupings, not evidence of an approved business mandate.
- Relationships use only the supplied fixed concept keys. No capability or action was invented to complete missing navigation paths; in particular, cancellation, activity display, script loading and refusal remain without a fully traced capability-to-action chain.
- The hosted ChatKit script integration is evidenced by repo-cd55624c2a1f:ui/components/chatkit-panel.tsx, but the fixed inventory lacks an action representing its loading. The model-service edge is limited to the explicitly invoked classifier runners and documented provider; effective configuration and actual calls were not verified.
- The semantic inventory was reviewed, and decisive implementation sources were read. Not every catalog file or every test definition was independently read; unmapped IDs identify sources not cited by the supplied concepts or these relationships.
- repo-cd55624c2a1f:python-backend/main.py defines bootstrap, ChatKit, state, state-stream and health routes. The fixed inventory has no separate actions for bootstrap, state retrieval, subscription, health, thread deletion or validation; these endpoints cannot all be represented as complete action paths.
- Prompts specify intended autonomous routing and tool use, not guaranteed model behavior. Fixture validation is not passenger identity verification or authorization.
- The demo stores simulated booking effects in conversation state; no live airline booking, payment or voucher fulfillment is established. A rollback cannot retract content already streamed.
- No code or tests were executed. Test definitions, documentation and configuration do not establish passing results, deployment, effective access controls, human review or an approved business mandate. Obtain execution results and deployment, data-flow, retention and access-control evidence before operational conclusions.

### Hierarchy Gaps (6)

- browser\_session — isolated entity
- conversation\_observability — missing sub-capability or action
- hosted\_chatkit\_script — isolated integration
- look\_up\_airline\_faq — missing target or effect
- provide\_baggage\_guidance — missing target or effect
- simulate\_cancellation — missing owning capability

Unmapped evidence references in the JSON file — 60.

## How the assessment uses these concepts

| Assessment node | Ontology concepts | Reason |
| --- | --- | --- |
| Airline travel information and baggage guidance | Flight information lookup, Airline policy information, Baggage guidance | The node's agent and tool sources show fixture flight information, FAQ answers and baggage guidance; these are distinct proposed capabilities. |
| Simulated booking, rebooking and cancellation | Simulated booking management | The node's matching and booking sources fit simulated booking management. Its cancellation-reporting scope is not explicit in that capability definition. |
| Simulated seat and special-service changes | Simulated seat management | The node's sources show fixture map preparation and context-local ordinary and special-service seat updates. |
| Simulated disruption compensation support | Simulated compensation management | The node's tool source records a demo case identifier and fixture voucher descriptions. |
| Airline customer-service demo | Airline support backend, Airline support interface | The node's README, server and UI sources support a combined demo identity encompassing the separately defined backend and interface applications. |
| Triage Agent | Triage agent | The cited agent definition assigns specialist routing and trip hydration to triage. |
| Flight Information Agent | Flight information agent | The cited definition assigns flight status and alternative-flight tools to this specialist. |
| Booking and Cancellation Agent | Booking and cancellation agent | The cited definition assigns mock booking and cancellation tools to this specialist. |
| Seat and Special Services Agent | Seat and special services agent | The cited definition assigns seat update, map and special-service tools. |
| Refunds and Compensation Agent | Refunds and compensation agent | The cited definition assigns FAQ and simulated compensation tools to this specialist. |
| Baggage Agent | Baggage agent | The cited definition assigns baggage guidance and instructs the agent not to file claims. |
| FAQ Agent | FAQ agent | The cited definition assigns the general FAQ lookup to this specialist. |
| Relevance Guardrail | Relevance classifier | The cited classifier definition and guardrail function screen the latest user message for relevance. |
| Jailbreak Guardrail | Jailbreak classifier | The cited classifier definition and guardrail function screen the latest user message for specified unsafe instructions. |
| Travel information and baggage assistance | Airline support conversation | The node's sources show a narrower information and baggage branch of the proposed support conversation; they do not by themselves establish every step of the broader workflow. |
| Disruption discovery and simulated rebooking | Disruption rebooking workflow | The cited flight and booking definitions and mock tools support disruption lookup, alternatives and simulated replacement. |
| Simulated cancellation | Simulated cancellation workflow | The cited prompt and tool show collection of a booking-flight pair and a simulated cancellation response. |
| Seat selection and special services | Seat selection workflow | The cited map, server and UI sources support the visual-selection workflow. The node also includes typed and special-service paths beyond the proposed concept. |
| Disruption support and mock compensation | Compensation support workflow | The cited agent instruction and tool cover policy consultation and simulated case and voucher recording; the source does not require a separate FAQ-agent handoff. |

## Domain

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Airline customer service | Support for airline passengers and their trips in a fictional-booking demo. | inferred | README.md:7-19 |

## Business Function

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Passenger support | Provide information and simulated assistance for passenger travel needs. | inferred | python-backend/airline/agents.py:198-214 |
| Travel disruption assistance | Help passengers understand disruptions and receive simulated rebooking and support. | inferred | python-backend/airline/agents.py:68-77 |

## Workflow

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Airline support conversation | Accept a passenger message, check input, route to specialists and stream a response. | implemented | python-backend/airline/agents.py:198-234, python-backend/server.py:401-495 |
| Compensation support workflow | Consult disruption policy and record a simulated case and voucher descriptions. | implemented | python-backend/airline/agents.py:128-148, python-backend/airline/tools.py:362-389 |
| Disruption rebooking workflow | Look up a disrupted flight, find alternatives and simulate booking a replacement. | implemented | python-backend/airline/agents.py:68-86, python-backend/airline/tools.py:211-338 |
| Seat selection workflow | Display a validated booking's seat map, receive a separate selection and request a simulated seat change. | implemented | ui/components/chatkit-panel.tsx:129-141, python-backend/airline/agents.py:33-43 |
| Simulated cancellation workflow | Collect a booking and flight pair and return a simulated cancellation result. | implemented | README.md:136-141, python-backend/airline/agents.py:99-105, python-backend/airline/tools.py:421-432 |

## Agent

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Baggage agent | Answers baggage allowance, fee and missing-bag questions. | implemented | python-backend/airline/agents.py:151-162 |
| Booking and cancellation agent | Handles simulated booking changes and cancellation requests. | implemented | python-backend/airline/agents.py:89-117 |
| FAQ agent | Answers general airline information and policy questions using a lookup tool. | implemented | python-backend/airline/agents.py:165-195 |
| Flight information agent | Handles flight status, connection impact and alternative-flight requests. | implemented | python-backend/airline/agents.py:61-86 |
| Jailbreak classifier | Model-based participant classifying the latest message for specified unsafe instructions. | implemented | python-backend/airline/guardrails.py:62-93 |
| Refunds and compensation agent | Handles disruption compensation questions and simulated support. | implemented | python-backend/airline/agents.py:120-148 |
| Relevance classifier | Model-based participant classifying the latest message for airline-service relevance. | implemented | python-backend/airline/guardrails.py:26-59 |
| Seat and special services agent | Handles seat changes, seat maps and special-service seating requests. | implemented | python-backend/airline/agents.py:23-58 |
| Triage agent | Selects an airline specialist for a customer request. | implemented | python-backend/airline/agents.py:198-224 |

## Application

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Airline support backend | Python application serving sessions, chat operations and agent orchestration. | implemented | python-backend/main.py:135-141, python-backend/server.py:194-209 |
| Airline support interface | Browser application providing customer chat and an agent-state display. | implemented | ui/app/page.tsx:29-92 |

## Actor

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Passenger | Customer who submits airline support requests and receives responses. | inferred | ui/components/chatkit-panel.tsx:16-28 |

## Capability

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Airline policy information | Answer supported policy and general airline questions from fixed demo responses. | implemented | python-backend/airline/tools.py:22-41 |
| Baggage guidance | Provide fixed allowance, fee and missing-baggage guidance. | implemented | python-backend/airline/tools.py:189-206 |
| Conversation activity display | Expose agent, tool, guardrail and context activity to the interface. | implemented | python-backend/server.py:545-557, ui/app/page.tsx:70-79 |
| Conversation state management | Store owner-scoped conversation state and commit completed turns. | implemented | python-backend/sqlite\_store.py:173-192, python-backend/server.py:371-379 |
| Flight information lookup | Provide fixture-based flight status and connection information. | implemented | python-backend/airline/tools.py:124-186 |
| Input screening | Classify the latest user message for relevance and specified unsafe requests. | implemented | python-backend/airline/guardrails.py:32-93, python-backend/airline/guardrails.py:18-24 |
| Simulated booking management | Find fixture alternatives and update conversation booking state. | implemented | python-backend/airline/tools.py:211-338 |
| Simulated compensation management | Record a demo compensation case and fixture voucher descriptions. | implemented | python-backend/airline/tools.py:362-389 |
| Simulated seat management | Display fixture seating and update seat or special-service fields in conversation state. | implemented | python-backend/airline/tools.py:390-418, python-backend/airline/tools.py:90-120 |
| Support request routing | Select and hand off work to a specialist agent. | implemented | python-backend/airline/agents.py:198-234 |

## Action

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Commit conversation turn | Save staged output and conversation state after a completed response. | implemented | python-backend/server.py:371-379, python-backend/sqlite\_store.py:173-185 |
| Discover demo trip | Select a mock itinerary scenario from user text and populate context. | implemented | python-backend/airline/tools.py:44-72 |
| Display seat map | Prepare a seat-map effect for a validated fixture booking without changing its seat. | implemented | python-backend/airline/tools.py:390-418 |
| Find alternative flights | Return replacement options from the active fixture itinerary. | implemented | python-backend/airline/tools.py:211-254 |
| Look up airline FAQ | Return a fixed answer for a supported general question. | implemented | python-backend/airline/tools.py:22-41 |
| Look up flight status | Return a flight's status from mock itinerary data. | implemented | python-backend/airline/tools.py:124-186 |
| Provide baggage guidance | Return demo baggage information or instructions for reporting a missing bag. | implemented | python-backend/airline/tools.py:189-206 |
| Record simulated compensation | Populate a demo case identifier and fixture voucher descriptions in context. | implemented | python-backend/airline/tools.py:362-389 |
| Route support request | Hand a customer request to a specialist agent. | implemented | python-backend/airline/agents.py:198-224 |
| Screen user message | Run relevance and jailbreak classifiers against the latest user message. | implemented | python-backend/airline/guardrails.py:49-59, python-backend/airline/guardrails.py:18-24, python-backend/airline/guardrails.py:83-93 |
| Simulate flight cancellation | Validate a fixture booking and flight and report cancellation without removing the itinerary. | conflicting | README.md:136-141, python-backend/airline/tools.py:421-432 |
| Simulate flight rebooking | Select a fixture replacement and update the conversation itinerary and seat. | implemented | python-backend/airline/tools.py:257-338 |
| Simulate seat change | Validate a fixture booking and available seat, then update the conversation seat. | implemented | python-backend/airline/tools.py:90-120 |
| Simulate special-service seating | Assign a fixed preferred seat and record a special-service request in context. | implemented | python-backend/airline/tools.py:341-359 |

## Constraint

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Baggage claim instruction | The baggage agent is instructed not to file a claim or promise delivery. | implemented | python-backend/airline/agents.py:151-162 |
| Cancellation confirmation instruction | Agent instruction to obtain or confirm both booking and flight identifiers before cancellation. | implemented | python-backend/airline/agents.py:99-105 |
| Completed-turn commit | Conversation changes are staged and saved only after a completed response stream. | implemented | python-backend/sqlite\_store.py:122-139, python-backend/server.py:371-400 |
| Fixture booking validation | A supplied confirmation must match a demo booking and the flight must be on that booking. | implemented | python-backend/airline/demo\_data.py:128-145 |
| Ordinary seat availability | An ordinary seat update requires a seat in the static inventory that is not marked occupied. | implemented | python-backend/airline/tools.py:98-109 |
| Session-scoped thread access | Thread records are looked up using the session-derived owner and thread identifier. | implemented | python-backend/main.py:157-200, python-backend/sqlite\_store.py:187-193 |
| Text-only chat operation limits | Accepted chat operations and messages are restricted by type, size and content validation. | implemented | python-backend/chat\_requests.py:20-75 |

## Entity

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Booking | Conversation-held passenger and trip details associated with a confirmation. | implemented | python-backend/airline/context.py:8-22 |
| Browser session | Anonymous, time-limited owner context used to access conversation threads. | implemented | python-backend/main.py:157-200 |
| Compensation case | Demo case identified in booking conversation state. | implemented | python-backend/airline/tools.py:373-376 |
| Conversation thread | Owner-scoped container for messages and serialized conversation state. | implemented | python-backend/sqlite\_store.py:42-64 |
| Demo seat inventory | Static cabin, seat and occupied-seat data used by the demo. | implemented | python-backend/airline/seats.py:11-44 |
| Demo voucher | Fixture description of disruption-related hotel, meal or transport support. | implemented | python-backend/airline/tools.py:373-381, python-backend/airline/demo\_data.py:69-73 |
| Flight | Identified itinerary leg or fixture replacement option. | implemented | python-backend/airline/demo\_data.py:27-67 |
| Itinerary | Collection of trip legs and associated demo replacement options. | implemented | python-backend/airline/demo\_data.py:9-20 |
| Special-service request | Text recorded with a simulated special-service seat assignment. | implemented | python-backend/airline/tools.py:352-359 |

## State

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Simulated replacement confirmed | Status assigned to a replacement leg in the conversation itinerary. | implemented | python-backend/airline/tools.py:312-324 |

## Event

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Agent activity event | Recorded occurrence such as a handoff, tool call or tool output. | implemented | python-backend/server.py:276-333 |
| Input guardrail tripwire | Classifier-triggered occurrence that leads to a refusal in the response flow. | implemented | python-backend/server.py:474-499 |

## Integration

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Hosted ChatKit script | External script boundary used by the browser chat interface. | implemented | ui/components/chatkit-panel.tsx:143-146 |
| OpenAI model service | External model-provider boundary used for agent and classifier runs. | implemented | README.md:17-19, python-backend/server.py:411-416 |

## Relationships

| From | Relationship | To | Sources |
| --- | --- | --- | --- |
| Airline customer service | contains | Travel disruption assistance | python-backend/airline/agents.py:68-77 |
| Airline customer service | contains | Passenger support | README.md:7-19 |
| Airline policy information | contains | Look up airline FAQ | python-backend/airline/tools.py:22-41 |
| Airline support backend | performs | Conversation activity display | python-backend/server.py:545-557 |
| Airline support backend | performs | Conversation state management | python-backend/server.py:371-379 |
| Airline support conversation | contains | Airline support backend | python-backend/main.py:311-318, python-backend/server.py:401-416 |
| Airline support conversation | contains | Airline support interface | ui/app/page.tsx:70-90 |
| Airline support conversation | contains | Baggage agent | python-backend/airline/agents.py:221-228, python-backend/airline/agents.py:203-213 |
| Airline support conversation | contains | FAQ agent | python-backend/airline/agents.py:221-226, python-backend/airline/agents.py:203-213 |
| Airline support conversation | contains | Jailbreak classifier | python-backend/airline/guardrails.py:83-93, python-backend/airline/agents.py:198-218 |
| Airline support conversation | contains | Relevance classifier | python-backend/airline/guardrails.py:49-59, python-backend/airline/agents.py:198-218 |
| Airline support conversation | contains | Triage agent | python-backend/server.py:119-125 |
| Airline support interface | performs | Conversation activity display | ui/app/page.tsx:32-44, ui/app/page.tsx:70-79 |
| Baggage agent | performs | Baggage guidance | python-backend/airline/agents.py:151-162 |
| Baggage claim instruction | constrains | Baggage agent | python-backend/airline/agents.py:151-162 |
| Baggage guidance | contains | Provide baggage guidance | python-backend/airline/tools.py:189-206 |
| Booking and cancellation agent | performs | Simulated booking management | python-backend/airline/agents.py:99-116 |
| Cancellation confirmation instruction | constrains | Simulate flight cancellation | python-backend/airline/agents.py:99-105 |
| Commit conversation turn | acts on | Conversation thread | python-backend/sqlite\_store.py:173-185 |
| Refunds and compensation agent | performs | Airline policy information | python-backend/airline/agents.py:128-147 |
| Refunds and compensation agent | performs | Simulated compensation management | python-backend/airline/agents.py:140-147 |
| Compensation support workflow | contains | Refunds and compensation agent | python-backend/airline/agents.py:128-147 |
| Compensation support workflow | contains | FAQ agent | python-backend/airline/agents.py:235-235, python-backend/airline/agents.py:128-134 |
| Completed-turn commit | constrains | Commit conversation turn | python-backend/sqlite\_store.py:122-139, python-backend/server.py:371-379 |
| Conversation state management | contains | Commit conversation turn | python-backend/server.py:371-379 |
| Discover demo trip | acts on | Itinerary | python-backend/airline/tools.py:49-72 |
| Display seat map | acts on | Booking | python-backend/airline/tools.py:395-412 |
| Display seat map | acts on | Demo seat inventory | python-backend/airline/tools.py:405-416 |
| Travel disruption assistance | contains | Compensation support workflow | python-backend/airline/agents.py:128-134 |
| Travel disruption assistance | contains | Disruption rebooking workflow | python-backend/airline/agents.py:68-77 |
| Disruption rebooking workflow | contains | Booking and cancellation agent | python-backend/airline/agents.py:99-116 |
| Disruption rebooking workflow | contains | Flight information agent | python-backend/airline/agents.py:68-86 |
| FAQ agent | performs | Airline policy information | python-backend/airline/agents.py:165-189 |
| Find alternative flights | acts on | Itinerary | python-backend/airline/tools.py:218-238 |
| Fixture booking validation | constrains | Display seat map | python-backend/airline/tools.py:401-404 |
| Fixture booking validation | constrains | Simulate flight cancellation | python-backend/airline/tools.py:421-432, python-backend/airline/demo\_data.py:128-145 |
| Fixture booking validation | constrains | Simulate seat change | python-backend/airline/tools.py:108-120 |
| Fixture booking validation | constrains | Simulate special-service seating | python-backend/airline/tools.py:349-355 |
| Flight information lookup | contains | Look up flight status | python-backend/airline/tools.py:124-151 |
| Flight information agent | performs | Flight information lookup | python-backend/airline/agents.py:80-86 |
| Flight information agent | performs | Simulated booking management | python-backend/airline/agents.py:73-86 |
| Input screening | contains | Screen user message | python-backend/airline/guardrails.py:83-93, python-backend/airline/guardrails.py:49-59 |
| Jailbreak classifier | performs | Input screening | python-backend/airline/guardrails.py:83-93 |
| Look up flight status | acts on | Flight | python-backend/airline/tools.py:124-151 |
| Ordinary seat availability | constrains | Simulate seat change | python-backend/airline/tools.py:98-109 |
| Passenger | triggers | Airline support conversation | ui/components/chatkit-panel.tsx:165-174, ui/components/chatkit-panel.tsx:16-28 |
| Passenger | triggers | Seat selection workflow | ui/components/chatkit-panel.tsx:129-141 |
| Passenger support | contains | Airline support conversation | python-backend/airline/agents.py:198-214 |
| Passenger support | contains | Seat selection workflow | python-backend/airline/agents.py:31-43 |
| Passenger support | contains | Simulated cancellation workflow | python-backend/airline/agents.py:99-105, python-backend/airline/tools.py:421-432 |
| Record simulated compensation | produces | Compensation case | python-backend/airline/tools.py:369-376 |
| Record simulated compensation | produces | Demo voucher | python-backend/airline/tools.py:373-389 |
| Relevance classifier | performs | Input screening | python-backend/airline/guardrails.py:49-59 |
| Support request routing | contains | Discover demo trip | python-backend/airline/tools.py:44-57, python-backend/airline/agents.py:209-216 |
| Support request routing | contains | Route support request | python-backend/airline/agents.py:198-228 |
| Route support request | produces | Agent activity event | python-backend/server.py:293-306 |
| Screen user message | integrates with | OpenAI model service | README.md:17-19, python-backend/airline/guardrails.py:49-59 |
| Screen user message | produces | Input guardrail tripwire | python-backend/airline/guardrails.py:55-59, python-backend/airline/guardrails.py:89-93 |
| Seat selection workflow | contains | Airline support interface | ui/components/chatkit-panel.tsx:129-141, ui/components/chatkit-panel.tsx:104-110 |
| Seat selection workflow | contains | Seat and special services agent | python-backend/airline/agents.py:31-57 |
| Seat and special services agent | performs | Simulated seat management | python-backend/airline/agents.py:50-57 |
| Session-scoped thread access | constrains | Conversation thread | python-backend/main.py:193-200, python-backend/sqlite\_store.py:187-193 |
| Simulate flight cancellation | acts on | Booking | python-backend/airline/tools.py:421-432 |
| Simulate flight cancellation | acts on | Flight | python-backend/airline/demo\_data.py:128-145, python-backend/airline/tools.py:421-432 |
| Simulate flight rebooking | acts on | Itinerary | python-backend/airline/tools.py:300-324 |
| Simulate flight rebooking | transitions to | Simulated replacement confirmed | python-backend/airline/tools.py:309-324 |
| Simulate seat change | acts on | Booking | python-backend/airline/tools.py:90-120 |
| Simulate seat change | acts on | Demo seat inventory | python-backend/airline/tools.py:98-109 |
| Simulate special-service seating | acts on | Booking | python-backend/airline/tools.py:341-359 |
| Simulate special-service seating | produces | Special-service request | python-backend/airline/tools.py:352-359 |
| Simulated booking management | contains | Find alternative flights | python-backend/airline/tools.py:211-254 |
| Simulated booking management | contains | Simulate flight rebooking | python-backend/airline/tools.py:257-338 |
| Simulated cancellation workflow | contains | Booking and cancellation agent | python-backend/airline/agents.py:99-116 |
| Simulated compensation management | contains | Record simulated compensation | python-backend/airline/tools.py:362-389 |
| Simulated seat management | contains | Display seat map | python-backend/airline/tools.py:390-418 |
| Simulated seat management | contains | Simulate seat change | python-backend/airline/tools.py:90-120 |
| Simulated seat management | contains | Simulate special-service seating | python-backend/airline/tools.py:341-359 |
| Text-only chat operation limits | constrains | Airline support conversation | python-backend/main.py:225-231, python-backend/chat\_requests.py:23-75 |
| Triage agent | performs | Support request routing | python-backend/airline/agents.py:198-228 |
