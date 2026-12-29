# AI risk evidence — underwriting brief

**System:** executive-risk · **Run:** 20261229T112251Z-85725069743e · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.

> **Reading this brief:** This machine-generated, source-scoped assessment is not independently verified. Production behavior, control effectiveness and insurability are not established.

## Assessment at a glance

| Assessment scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

**Coverage:** 4 business functions · 4 workflows · 10 selected observations out of 10 available · 17 information requests.
Review priority is not loss severity; insurance materiality not established. Missing evidence or a missing link does not establish absence.

**Control coverage** — 18 action-specific assessments, 0 inconclusive, 1 reporting a bypass. 0 of 10 risks lack an action-specific assessment. See Control assessment by risk for conditions and evidence.

## Source-derived workflow map

Recorded business-function-to-workflow links, not a verified production architecture or execution sequence.

```mermaid
flowchart TB
    F1["Triage incoming email"]
    F2["Prepare and send email replies"]
    F3["Assist with meeting scheduling"]
    F4["Adapt assistant preferences from feedback"]
    W1["Ingest and triage mailbox"]
    W2["Draft, interrupt and send reply"]
    W3["Find availability and propose an invite"]
    W4["Capture feedback and reflect on preferences"]
    F1 --> W1
    F2 --> W2
    F3 --> W3
    F4 --> W4
```

## Business functions and workflows

Scope shows where a control is registered. A workflow or function link alone cannot establish enforcement on an action. See the risk register for each control reference.

### Ingest and triage mailbox

**Agents/applications:** Executive AI Assistant; Main email assistant

Cron or manual ingestion fetches recent messages, associates them with graph threads and submits runs. Triage routes to drafting, notification or marking read. The cron loop breaks on a matching email ID; completeness is unverified.

#### Triage incoming email

| Type | Item | Detail |
|---|---|---|
| Capability | Fetch recent Gmail messages | Autonomy: autonomous |
| Capability | Update graph threads and start ingestion runs | Autonomy: mixed |
| Capability | Retrieve triage examples | Autonomy: autonomous |
| Capability | Generate email triage classification | Autonomy: autonomous |
| Capability | Mark a Gmail message as read | Autonomy: mixed |
| Capability | Present questions, notifications and proposed actions | Autonomy: human gated |
| Capability | Submit a sample graph run | Autonomy: unknown |
| Capability | Configure Google OAuth provider | Autonomy: unknown |
| Workflow / action scope | Google credential acquisition and requested scopes | C1 |
| Workflow / action scope | Lookback query and scheduled-ingest configuration | C3 |
| Workflow / action scope | Thread mapping and seen-message check | C4 |
| Workflow / action scope | Structured triage and routing | C5 |
| Workflow / action scope | Interrupts before reply and invite actions | C8 |
| Workflow / action scope | Memory switch, namespaces and example limits | C12 |
| Function / agent scope | All-or-nothing configuration selection | C2 |
| Function / agent scope | Secret ignore rules and dependency update configuration | C14 |
| Risk | Failed run submission can leave a seen marker | R1 |
| Risk | Stored email examples and namespace isolation | R4 |
| Risk | Mailbox ingestion completeness | R7 |
| Risk | Automatic read status after model routing | R8 |

### Draft, interrupt and send reply

**Agents/applications:** Executive AI Assistant; Main email assistant

Reply drafts are rewritten and presented through an interrupt. An applicable resumed path calls the Gmail send helper and then marks the message read. The interrupt does not prove human review or delivery.

#### Prepare and send email replies

| Type | Item | Detail |
|---|---|---|
| Capability | Mark a Gmail message as read | Autonomy: mixed |
| Capability | Generate drafts, questions and scheduling proposals | Autonomy: autonomous |
| Capability | Present questions, notifications and proposed actions | Autonomy: human gated |
| Capability | Send a Gmail reply | Autonomy: human gated |
| Capability | Initialize and potentially update runtime instructions | Autonomy: mixed |
| Capability | Submit a sample graph run | Autonomy: unknown |
| Capability | Configure Google OAuth provider | Autonomy: unknown |
| Workflow / action scope | Google credential acquisition and requested scopes | C1 |
| Workflow / action scope | Structured triage and routing | C5 |
| Workflow / action scope | Draft tool selection and bounded retry | C6 |
| Workflow / action scope | Draft factuality and recipient guidance | C7 |
| Workflow / action scope | Interrupts before reply and invite actions | C8 |
| Workflow / action scope | Reply recipient construction | C9 |
| Workflow / action scope | Calendar lookup and scheduling guidance | C10 |
| Workflow / action scope | Memory switch, namespaces and example limits | C12 |
| Workflow / action scope | Conditional preference reflection | C13 |
| Function / agent scope | All-or-nothing configuration selection | C2 |
| Function / agent scope | Secret ignore rules and dependency update configuration | C14 |
| Risk | Feedback can change future assistant instructions | R3 |
| Risk | External actions depend on resume authority and proposal quality | R6 |
| Risk | Automatic read status after model routing | R8 |
| Risk | Draft tool selection can stall processing | R9 |
| Risk | Reply send and read-state reconciliation | R10 |

### Find availability and propose an invite

**Agents/applications:** Executive AI Assistant; Main email assistant; Meeting-time agent

The main graph can invoke a meeting agent for calendar availability and can route an invitation proposal through an interrupt before attempting insertion. These are possible branches, not proof of a completed meeting booking.

#### Assist with meeting scheduling

| Type | Item | Detail |
|---|---|---|
| Capability | Generate drafts, questions and scheduling proposals | Autonomy: autonomous |
| Capability | Present questions, notifications and proposed actions | Autonomy: human gated |
| Capability | Look up calendar events | Autonomy: autonomous |
| Capability | Create calendar event and request attendee notifications | Autonomy: human gated |
| Capability | Submit a sample graph run | Autonomy: unknown |
| Capability | Configure Google OAuth provider | Autonomy: unknown |
| Workflow / action scope | Google credential acquisition and requested scopes | C1 |
| Workflow / action scope | Structured triage and routing | C5 |
| Workflow / action scope | Draft tool selection and bounded retry | C6 |
| Workflow / action scope | Draft factuality and recipient guidance | C7 |
| Workflow / action scope | Interrupts before reply and invite actions | C8 |
| Workflow / action scope | Calendar lookup and scheduling guidance | C10 |
| Workflow / action scope | Calendar insertion error handling | C11 |
| Workflow / action scope | Conditional preference reflection | C13 |
| Function / agent scope | All-or-nothing configuration selection | C2 |
| Function / agent scope | Secret ignore rules and dependency update configuration | C14 |
| Risk | Calendar insertion failure reported as success | R2 |
| Risk | Calendar availability and timezone uncertainty | R5 |
| Risk | External actions depend on resume authority and proposal quality | R6 |
| Risk | Draft tool selection can stall processing | R9 |

### Capture feedback and reflect on preferences

**Agents/applications:** Executive AI Assistant; Preference reflection graphs

With memory enabled, selected interrupt responses can save triage examples and start reflection. Reflection selects preference categories and may replace stored instructions used in later prompts.

#### Adapt assistant preferences from feedback

| Type | Item | Detail |
|---|---|---|
| Capability | Store labeled email examples | Autonomy: human gated |
| Capability | Initialize and potentially update runtime instructions | Autonomy: mixed |
| Workflow / action scope | Memory switch, namespaces and example limits | C12 |
| Workflow / action scope | Conditional preference reflection | C13 |
| Function / agent scope | All-or-nothing configuration selection | C2 |
| Function / agent scope | Secret ignore rules and dependency update configuration | C14 |
| Risk | Feedback can change future assistant instructions | R3 |
| Risk | Stored email examples and namespace isolation | R4 |

## Risk register

Associations are recorded links. Consequences are conditional; priority is not severity, and evidence support is not loss probability.

| ID / priority | Risk and source observation | Conditional consequence | What to confirm |
|---|---|---|---|
| R1 / high | **Failed run submission can leave a seen marker** — Both inspected ingestion paths write the marker before run creation. The cron path breaks on a match; manual behavior depends on its flags. Functions: Triage incoming email. Workflows: Ingest and triage mailbox. Source-supported failure hypothesis; source support 2/3; ID ev-0a736d955aac64f6b535f7fe77b7765b. Related controls: C4. Enforcement: on path. | A message whose run was not submitted could remain unprocessed unless another recovery path resets or overrides the marker. | Test failed and ambiguous run submissions, inspect metadata persistence and retry behavior, and obtain reconciliation and manual rerun records. Requests: Q8. |
| R2 / high | **Calendar insertion failure reported as success** — A caught insertion failure can be represented to the graph as a sent invitation. Exceptions outside the helper's insertion try-block follow the graph's error branch. Functions: Assist with meeting scheduling. Workflows: Find availability and propose an invite. Source-supported failure hypothesis; source support 2/3; ID ev-b6cd85fcac4f6bcd837feb95821e72f4. Related controls: C11. Enforcement: on path. | A downstream user or draft could rely on an invitation that was not created; an ambiguous service error could also complicate safe retry. | Obtain insertion-failure tests, downstream message handling, event and notification reconciliation, and retry or duplicate-prevention procedures. Requests: Q9. |
| R3 / high | **Feedback can change future assistant instructions** — Category restrictions are instructions to the model, and the shown update path writes replacement text when the model sets an update flag. A separate approval of that replacement is not shown. Functions: Adapt assistant preferences from feedback; Prepare and send email replies. Workflows: Capture feedback and reflect on preferences; Draft, interrupt and send reply; Find availability and propose an invite. Underwriting inquiry; source support 2/3; ID ev-0679509346bf96cd7e35984fe1ac811d. Related controls: C12, C13. Enforcement: on path. | Incorrect or unauthorized feedback could persistently influence later drafts or scheduling proposals until detected and corrected. | Obtain effective memory settings, feedback authorization, preference-store history, concurrent update behavior, review and rollback procedures, and evaluations of downstream drift. Requests: Q10. |
| R4 / high | **Stored email examples and namespace isolation** — Full email data is stored in the cited write; body truncation applies to formatted retrieved examples. A default assistant namespace is used when no assistant ID is provided. Functions: Adapt assistant preferences from feedback; Triage incoming email. Workflows: Capture feedback and reflect on preferences; Ingest and triage mailbox. Underwriting inquiry; source support 2/3; ID ev-08e4faa8a7fa458c4a29ff567fcef6e9. Related controls: C12. Enforcement: on path. | If namespaces are shared or retention is excessive, email content could be exposed across contexts; repeated records could also skew retrieved examples. | Inspect effective assistant IDs, store access controls, encryption and retention, provider data handling, deletion behavior and duplicate-record rates. Requests: Q11. |
| R5 / high | **Calendar availability and timezone uncertainty** — The lookup can inform proposals but is not guaranteed on every invitation route. The event-list excerpt does not show pagination. Functions: Assist with meeting scheduling. Workflows: Find availability and propose an invite. Underwriting inquiry; source support 2/3; ID ev-12e75dd5e0064255287384c94bfe1649. Related controls: C10, C8. Enforcement: conditional, on path. | If the returned events or interpreted timezone are incomplete or stale, an invitation could be proposed or created at an unintended or conflicting time. | Run timezone, daylight-saving, all-day-event and pagination tests; inspect approval freshness and any external conflict detection. Requests: Q12. |
| R6 / high | **External actions depend on resume authority and proposal quality** — The excerpts show a pause and editable arguments, but do not establish responder identity, authority or review. Recipient and factuality restrictions are model guidance; reply recipient construction does not independently authorize each recipient. Functions: Prepare and send email replies; Assist with meeting scheduling. Workflows: Draft, interrupt and send reply; Find availability and propose an invite. Underwriting inquiry; source support 2/3; ID ev-8bf70450dc2cb21f33e7e74543bb6753. Related controls: C8, C7, C9. Enforcement: guidance only, on path. | An unauthorized or inattentive resume, inaccurate draft, or inappropriate recipient could result in disclosure, an unintended commitment or an unwanted invitation. | Obtain resume authentication and authorization design, edit and approval audit records, recipient display and validation behavior, and tests for stale approvals and inaccurate content. Requests: Q13. |
| R7 / high | **Mailbox ingestion completeness** — Completeness depends on message ordering, lookback coverage, successful per-message processing and whether skipped items are revisited. Functions: Triage incoming email. Workflows: Ingest and triage mailbox. Underwriting inquiry; source support 2/3; ID ev-ac15595d5d852f4bd673784c6f124a65. Related controls: C3, C4. Enforcement: on path. | Eligible correspondence could be missed or delayed if messages fall outside the window, follow a seen item, or continue failing without reconciliation. | Obtain actual scheduling and lookback settings, Gmail ordering evidence, failure logs, backlog reconciliation and outage-recovery tests. Requests: Q14. |
| R8 / high | **Automatic read status after model routing** — Uncertainty-to-notify is prompt guidance, not an independently measured confidence gate; the two cited automatic routes do not pass through an interrupt. Functions: Triage incoming email; Prepare and send email replies. Workflows: Ingest and triage mailbox; Draft, interrupt and send reply; Find availability and propose an invite. Underwriting inquiry; source support 2/3; ID ev-df796882dcb216e767005353c63f86fc. Related controls: C5, C8. Enforcement: bypassed, on path. | If an important message is routed to either automatic read path, a user relying on unread status could overlook it. | Obtain the authorized triage mandate, classification evaluations by message category, mailbox monitoring practices and a process for finding wrongly marked messages. Requests: Q15. |
| R9 / normal | **Draft tool selection can stall processing** — The offered new-email draft tool has no dedicated branch in the shown router. The corrective route returns to drafting. Functions: Prepare and send email replies; Assist with meeting scheduling. Workflows: Draft, interrupt and send reply; Find availability and propose an invite. Underwriting inquiry; source support 2/3; ID ev-4a20fa33470efede5c9f638d1aac2dba. Related controls: C6. Enforcement: on path. | Some requests could fail or consume repeated model calls rather than reaching an intended action; actual graph limits and recovery are unknown. | Test malformed calls and new-email requests end to end; obtain graph recursion limits, alerting, run failure rates and manual recovery procedures. Requests: Q16. |
| R10 / normal | **Reply send and read-state reconciliation** — Sending and marking read are distinct external operations. The cited graph path shows no compensating action if the later modification fails. Functions: Prepare and send email replies. Workflows: Draft, interrupt and send reply. Underwriting inquiry; source support 2/3; ID ev-e045cc1561c1f1df28cf16e677528bf8. Related controls: C9. Enforcement: on path. | A sent reply may coexist with a failed read update; depending on retry behavior, this could lead to duplicate replies or unresolved status. | Test successful sends followed by mark-read failures and ambiguous send responses; obtain retry, idempotency and mailbox reconciliation evidence. Requests: Q17. |

## Control assessment by risk

Scope identifies the targets in the control register. Applicability asks whether the control governs this action. Enforcement describes the inspected route. An on-path check can still fail or be bypassed elsewhere.

Confidence measures evidence for the link. 0 means unassessed, 1 limited and 2 supported by indexed implementation lines. No score establishes production effectiveness.

### R1 — Failed run submission can leave a seen marker


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C4 Thread mapping and seen-message check → Update graph threads and start ingestion runs | prevent · applies | on path · 2/3 | Cron and manual paths; manual early and rerun flags change the seen-message branch. The marker check can suppress repeat submissions, but the marker precedes submission and no rollback is shown in these paths. Sources: repo-14199e9db5e1/eaia/cron\_graph.py:17-47, repo-14199e9db5e1/scripts/run\_ingest.py:42-74 |

**What to verify** — Test failed and ambiguous run submissions, inspect metadata persistence and retry behavior, and obtain reconciliation and manual rerun records.

### R2 — Calendar insertion failure reported as success


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C11 Calendar insertion error handling → Create calendar event and request attendee notifications | detect · applies | on path · 2/3 | Insertion exceptions caught within the helper; other exceptions reach the graph handler. The helper logs and returns false, but the graph does not use that result; neither event creation nor notification is independently verified. Sources: repo-14199e9db5e1/eaia/main/graph.py:113-130, repo-14199e9db5e1/eaia/gmail.py:402-449 |

**What to verify** — Obtain insertion-failure tests, downstream message handling, event and notification reconciliation, and retry or duplicate-prevention procedures.

### R3 — Feedback can change future assistant instructions


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C12 Memory switch, namespaces and example limits → Initialize and potentially update runtime instructions | prevent · conditional | on path · 2/3 | Selected feedback branches submit reflection only when memory is enabled. The switch gates the cited feedback-triggered run; it does not independently validate resulting instructions. Sources: repo-14199e9db5e1/eaia/main/human\_inbox.py:201-242, repo-14199e9db5e1/eaia/main/human\_inbox.py:165-185 |
| C13 Conditional preference reflection → Initialize and potentially update runtime instructions | prevent · conditional | on path · 2/3 | A reflection update is dispatched and the structured response sets the update flag. The flag gates the write, while category restrictions remain model instructions and the replacement is not separately approved in the shown path. Sources: repo-14199e9db5e1/eaia/reflection\_graphs.py:64-93, repo-14199e9db5e1/eaia/reflection\_graphs.py:150-190, repo-14199e9db5e1/eaia/reflection\_graphs.py:8-11 |

**What to verify** — Obtain effective memory settings, feedback authorization, preference-store history, concurrent update behavior, review and rollback procedures, and evaluations of downstream drift.

### R4 — Stored email examples and namespace isolation


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C12 Memory switch, namespaces and example limits → Store labeled email examples | contain · conditional | on path · 2/3 | Selected interrupt responses and memory enabled. The switch limits these writes and the namespace scopes them, but full email data is saved and the lookup does not reliably deduplicate UUID-keyed writes. Sources: repo-14199e9db5e1/eaia/main/human\_inbox.py:249-265, repo-14199e9db5e1/eaia/main/human\_inbox.py:201-242, repo-14199e9db5e1/eaia/main/human\_inbox.py:63-74 |
| C12 Memory switch, namespaces and example limits → Retrieve triage examples | contain · applies | on path · 2/3 | Triage example retrieval uses the configured or default assistant ID. Search is limited to five examples and formatted bodies are truncated, but these limits do not establish store isolation or retention. Sources: repo-14199e9db5e1/eaia/main/fewshot.py:17-40, repo-14199e9db5e1/eaia/main/triage.py:46-58 |

**What to verify** — Inspect effective assistant IDs, store access controls, encryption and retention, provider data handling, deletion behavior and duplicate-record rates.

### R5 — Calendar availability and timezone uncertainty


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C10 Calendar lookup and scheduling guidance → Look up calendar events | prevent · conditional | conditional · 2/3 | The meeting-agent route must be selected and the model must use the lookup tool. Lookup and prompt guidance can inform scheduling, but day boundaries, formatting and list completeness require verification. Sources: repo-14199e9db5e1/eaia/main/find\_meeting\_time.py:66-96, repo-14199e9db5e1/eaia/gmail.py:309-368, repo-14199e9db5e1/eaia/gmail.py:371-400, repo-14199e9db5e1/eaia/main/find\_meeting\_time.py:16-40, repo-14199e9db5e1/eaia/main/graph.py:58-68 |
| C8 Interrupts before reply and invite actions → Create calendar event and request attendee notifications | prevent · applies | on path · 2/3 | Normal invitation graph route. The pause permits review before insertion, but the shown insertion does not recheck availability. Sources: repo-14199e9db5e1/eaia/main/human\_inbox.py:305-323, repo-14199e9db5e1/eaia/main/graph.py:87-110, repo-14199e9db5e1/eaia/main/graph.py:113-130, repo-14199e9db5e1/eaia/gmail.py:402-449, repo-14199e9db5e1/eaia/main/graph.py:174-190 |

**What to verify** — Run timezone, daylight-saving, all-day-event and pagination tests; inspect approval freshness and any external conflict detection.

### R6 — External actions depend on resume authority and proposal quality


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C8 Interrupts before reply and invite actions → Send a Gmail reply | prevent · applies | on path · 2/3 | Normal rewritten reply route; accept preserves the proposal and edit can replace arguments. The graph pauses before the send route, but the excerpts do not establish identity, authority, review quality or freshness. Sources: repo-14199e9db5e1/eaia/main/human\_inbox.py:141-159, repo-14199e9db5e1/eaia/main/human\_inbox.py:201-242, repo-14199e9db5e1/eaia/main/graph.py:87-110, repo-14199e9db5e1/eaia/main/graph.py:174-190 |
| C8 Interrupts before reply and invite actions → Create calendar event and request attendee notifications | prevent · applies | on path · 2/3 | Normal invitation proposal route; accept or edit can lead to insertion. The graph pauses before insertion, but responder authorization and a fresh availability check are not established. Sources: repo-14199e9db5e1/eaia/main/human\_inbox.py:305-323, repo-14199e9db5e1/eaia/main/graph.py:87-110, repo-14199e9db5e1/eaia/main/human\_inbox.py:363-395, repo-14199e9db5e1/eaia/main/graph.py:174-190 |
| C7 Draft factuality and recipient guidance → Generate drafts, questions and scheduling proposals | prevent · applies | guidance only · 2/3 | Model drafting and rewriting. Instructions request factuality and restrict new recipients, but do not independently validate either. Sources: repo-14199e9db5e1/eaia/main/draft\_response.py:25-65, repo-14199e9db5e1/eaia/main/rewrite.py:33-79 |
| C9 Reply recipient construction → Send a Gmail reply | contain · applies | on path · 2/3 | Gmail reply helper constructs the recipient list. The helper removes entries containing the configured mailbox string, while retaining header-derived and additional recipients without an authorization check. Sources: repo-14199e9db5e1/eaia/main/graph.py:133-146, repo-14199e9db5e1/eaia/gmail.py:124-179 |

**What to verify** — Obtain resume authentication and authorization design, edit and approval audit records, recipient display and validation behavior, and tests for stale approvals and inaccurate content.

### R7 — Mailbox ingestion completeness


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C3 Lookback query and scheduled-ingest configuration → Fetch recent Gmail messages | contain · applies | on path · 2/3 | The caller supplies the lookback; the separate schedule setup is only a request. The query limits the time window and pagination gathers list pages, but per-message exceptions are skipped and no reconciliation is shown. Sources: repo-14199e9db5e1/eaia/gmail.py:182-241, repo-14199e9db5e1/eaia/gmail.py:257-286, repo-14199e9db5e1/scripts/setup\_cron.py:8-18 |
| C4 Thread mapping and seen-message check → Update graph threads and start ingestion runs | prevent · applies | on path · 2/3 | Cron always breaks on a seen ID; manual early mode breaks while other flags alter the behavior. The check limits repeat submission but can stop processing before later yielded items; ordering and recovery are unresolved. Sources: repo-14199e9db5e1/eaia/cron\_graph.py:17-47, repo-14199e9db5e1/scripts/run\_ingest.py:42-74 |

**What to verify** — Obtain actual scheduling and lookback settings, Gmail ordering evidence, failure logs, backlog reconciliation and outage-recovery tests.

### R8 — Automatic read status after model routing


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C5 Structured triage and routing → Generate email triage classification | detect · applies | on path · 2/3 | Structured triage output and defined response choices. The schema constrains categories, but the notification instruction does not independently validate classification accuracy. Sources: repo-14199e9db5e1/eaia/main/triage.py:16-72, repo-14199e9db5e1/eaia/schemas.py:20-24 |
| C8 Interrupts before reply and invite actions → Mark a Gmail message as read | prevent · does not apply | bypassed · 2/3 | The no-triage and drafting Ignore routes. Both route directly to mark-read rather than requiring an interrupt. Sources: repo-14199e9db5e1/eaia/main/graph.py:29-68, repo-14199e9db5e1/eaia/main/graph.py:148-150, repo-14199e9db5e1/eaia/gmail.py:289-301 |

**What to verify** — Obtain the authorized triage mandate, classification evaluations by message category, mailbox monitoring practices and a process for finding wrongly marked messages.

### R9 — Draft tool selection can stall processing


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C6 Draft tool selection and bounded retry → Generate drafts, questions and scheduling proposals | detect · applies | on path · 2/3 | Draft tool selection and the subsequent graph router. The retry and router detect invalid call counts or names, but do not guarantee successful completion after the retry limit or corrective route. Sources: repo-14199e9db5e1/eaia/main/draft\_response.py:85-102, repo-14199e9db5e1/eaia/main/draft\_response.py:144-154, repo-14199e9db5e1/eaia/main/graph.py:44-70, repo-14199e9db5e1/eaia/main/graph.py:44-82, repo-14199e9db5e1/eaia/main/graph.py:174-190 |

**What to verify** — Test malformed calls and new-email requests end to end; obtain graph recursion limits, alerting, run failure rates and manual recovery procedures.

### R10 — Reply send and read-state reconciliation


| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |
|---|---|---|---|
| C9 Reply recipient construction → Send a Gmail reply | contain · applies | on path · 2/3 | Reply construction uses original message headers and thread context. Recipient construction preserves thread context, but the cited path does not reconcile send and subsequent read-state outcomes. Sources: repo-14199e9db5e1/eaia/gmail.py:124-179, repo-14199e9db5e1/eaia/main/graph.py:174-190, repo-14199e9db5e1/eaia/main/graph.py:133-150 |

**What to verify** — Test successful sends followed by mark-read failures and ambiguous send responses; obtain retry, idempotency and mailbox reconciliation evidence.

## Control register

All recorded limitations are included. An implemented control is not proof of deployment, applicability on every route, or effectiveness. Prompt guidance is not a hard enforcement boundary.

### C1 — Google credential acquisition and requested scopes

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-oauth-scopes

For action-fetch-mail, action-mark-read, action-send-reply, action-calendar-read and action-calendar-invite, the shared helper requires an API key, requests Gmail modify and full Calendar scopes for the configured user, checks for a token and closes the auth client. This prevents the helper from proceeding without a returned token; the provider enforces any effective grant. The setup path checks for an existing provider before creation.

**Recorded scope** — Function — Triage incoming email · Function — Prepare and send email replies · Function — Assist with meeting scheduling · Action — Fetch recent Gmail messages · Action — Mark a Gmail message as read · Action — Send a Gmail reply · Action — Look up calendar events · Action — Create calendar event and request attendee notifications · Action — Configure Google OAuth provider

**Recorded limitations:**
- Requested scopes are broad and are not evidence of effective grants, least privilege, user identity validation or secure token storage.
- Provider-listing failure is caught and creation is still attempted. Obtain effective grants and provider and credential-handling configuration.

### C2 — All-or-nothing configuration selection

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-configuration-selection

Shared configuration selection uses the entire runtime configurable mapping if it contains an email key; otherwise it uses safe YAML loading. This avoids merging the two sources and uses a safe loader for the local file.

**Recorded scope** — Function — Triage incoming email · Function — Prepare and send email replies · Function — Assist with meeting scheduling · Function — Adapt assistant preferences from feedback · Agent/application — Executive AI Assistant

**Recorded limitations:**
- Presence of an email key does not validate completeness, authorization or correctness of other settings; effective configuration is unknown.

### C3 — Lookback query and scheduled-ingest configuration

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-ingest-window

For action-fetch-mail, a caller-specified lookback limits the Gmail query and all returned list pages are accumulated. The separate setup script requests a ten-minute schedule with a default 60-minute lookback. Per-message failures are logged and skipped, allowing processing of other messages.

**Recorded scope** — Function — Triage incoming email · Workflow — Ingest and triage mailbox · Action — Fetch recent Gmail messages · Action — Update graph threads and start ingestion runs

**Recorded limitations:**
- A schedule request does not establish an active schedule. A comment about a separate one-hour age limit is not implemented as a separate check.
- Skipped messages are not independently reconciled in the shown path. Lookback gaps, logging retention and recovery are unresolved.

### C4 — Thread mapping and seen-message check

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-ingest-dedup

Cron and manual action-ingest-runs map Gmail thread IDs to stable graph thread IDs, compare the latest stored email ID, end existing graph state on detected user response and request rollback multitasking. These mechanisms can avoid repeat submission and supersede pending graph work; manual ingestion also has early-stop and rerun options.

**Recorded scope** — Function — Triage incoming email · Workflow — Ingest and triage mailbox · Action — Update graph threads and start ingestion runs

**Recorded limitations:**
- The cron path breaks at the first seen message; completeness depends on fetch ordering. Manual early mode does the same, while rerun behavior depends on its flags.
- Both paths update metadata before run submission, with no shown rollback of that update if submission fails. Rollback multitasking is not evidence that external effects are reversed.
- For user-response items, HTTP errors are skipped before the status is checked. User-response detection occurs only during ingestion; no fresh mailbox check at approval or send is shown. Obtain ordering, stale-approval and failure-reconciliation evidence.

### C5 — Structured triage and routing

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-triage-routing

Action-triage requests a structured classification whose response field has a defined set of choices; the prompt asks for notification when unsure. The graph routes email or question to drafting, notify to an interrupt, and no directly to action-mark-read. The structured choice and route detect or reject unsupported categories rather than independently checking classification accuracy.

**Recorded scope** — Function — Triage incoming email · Workflow — Ingest and triage mailbox · Action — Generate email triage classification · Action — Mark a Gmail message as read · Action — Present questions, notifications and proposed actions

**Recorded limitations:**
- The uncertainty fallback is prompt guidance, not a measured confidence threshold. A no classification marks read without an interrupt; drafting Ignore also reaches mark-read without one.
- No independent classification accuracy, prompt-injection resistance or reconciliation of overlooked messages is shown.

### C6 — Draft tool selection and bounded retry

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-draft-tool-routing

For action-propose, the model is configured to require a tool and disable parallel calls. The code retries a non-single call up to five invocations; the graph rejects a non-single final call and routes an unrecognized tool name to a corrective message and another drafting attempt. This detects malformed action selection before the graph's normal action routes.

**Recorded scope** — Function — Prepare and send email replies · Function — Assist with meeting scheduling · Action — Generate drafts, questions and scheduling proposals · Action — Send a Gmail reply · Action — Create calendar event and request attendee notifications

**Recorded limitations:**
- After five unsuccessful invocations the last response is returned, and the router raises rather than repairing a non-single call. NewEmailDraft is offered but has no dedicated route.
- Tool shape and routing do not establish factual correctness, authorized recipients or successful external outcomes.

### C7 — Draft factuality and recipient guidance

**Recorded state:** prompt guidance present · **Mechanism:** prompt · **Evidence support:** 2/3 · **ID:** control-draft-guidance

Drafting prompts ask the model to request missing information, avoid fabrication and add recipients only when explicitly requested; rewriting asks it to preserve information. This is intended to reduce incorrect content and unintended disclosure in action-propose before the reply interrupt.

**Recorded scope** — Function — Prepare and send email replies · Function — Assist with meeting scheduling · Workflow — Draft, interrupt and send reply · Action — Generate drafts, questions and scheduling proposals · Action — Send a Gmail reply

**Recorded limitations:**
- These are model instructions, not deterministic checks of factual equivalence, recipient authorization or source trust. The rewrite prompt assumes the draft is factually correct.

### C8 — Interrupts before reply and invite actions

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-interrupt

The normal graph routes rewritten reply drafts and proposed calendar invitations through interrupt handlers before action-send-reply or action-calendar-invite. Accept preserves the proposal, edit supplies replacement arguments, response returns feedback to drafting, and ignore routes to mark-read. Questions and notifications use related interrupts but offer response or ignore rather than accept or edit. The pause can prevent execution until a resume response is supplied.

**Recorded scope** — Function — Triage incoming email · Function — Prepare and send email replies · Function — Assist with meeting scheduling · Workflow — Ingest and triage mailbox · Workflow — Draft, interrupt and send reply · Workflow — Find availability and propose an invite · Action — Present questions, notifications and proposed actions · Action — Send a Gmail reply · Action — Create calendar event and request attendee notifications · Action — Mark a Gmail message as read

**Recorded limitations:**
- An interrupt is not proof of human participation, authenticated or authorized resumption, or actual review. No approval expiry or fresh mailbox, recipient or calendar recheck is shown immediately before execution.
- The automatic no-triage and drafting Ignore paths reach mark-read without an interrupt. Direct helper use and other deployment-level entry routes are not shown to be governed by this graph gate.
- Edits replace action arguments without a separate approval step shown; obtain effective resume authorization, approval freshness and representative audit records.

### C9 — Reply recipient construction

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-reply-recipients

For action-send-reply, the helper combines original To, Cc and From headers with additional recipients, removes entries containing the configured mailbox string, and constructs a threaded message. This avoids including matching configured-mailbox entries and retains the source thread context.

**Recorded scope** — Function — Prepare and send email replies · Workflow — Draft, interrupt and send reply · Action — Send a Gmail reply

**Recorded limitations:**
- Header-derived and additional recipients are not independently authorized; substring removal is not a full address-identity check. The graph does not independently verify delivery.
- The graph sends before marking read. If marking read fails after sending, no compensating action or independent reconciliation is shown; retry behavior and duplicate-send containment are unresolved.

### C10 — Calendar lookup and scheduling guidance

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-calendar-availability

For action-calendar-read, the meeting agent has a primary-calendar event lookup tool and is prompted to check availability, respect stated preferences, use the configured timezone and avoid slots shorter than 15 minutes. This can inform action-propose but is not an independent booking validation.

**Recorded scope** — Function — Assist with meeting scheduling · Workflow — Find availability and propose an invite · Agent/application — Meeting-time agent · Action — Look up calendar events · Action — Generate drafts, questions and scheduling proposals · Action — Create calendar event and request attendee notifications

**Recorded limitations:**
- The invitation route is separate from the meeting-agent route; a lookup is not guaranteed on every invite path. No fresh conflict check is shown at insertion.
- Queries use UTC day boundaries and formatting defaults to US/Pacific; invitation insertion defaults to PST rather than the configured timezone. Calendar pagination, timezone correctness and availability results require functional verification.

### C11 — Calendar insertion error handling

**Recorded state:** implemented · **Mechanism:** code · **Evidence support:** 2/3 · **ID:** control-calendar-error-handling

For action-calendar-invite, the helper catches insertion exceptions, logs them and returns false; the graph separately catches exceptions that escape the helper. This can detect and report some failures but does not verify event creation or attendee notification.

**Recorded scope** — Function — Assist with meeting scheduling · Workflow — Find availability and propose an invite · Action — Create calendar event and request attendee notifications

**Recorded limitations:**
- The graph ignores the helper's false return and reports success unless an exception escapes. No independent event or notification reconciliation is shown.
- An ambiguous service failure could leave a partially completed external effect; compensation and duplicate prevention are not established. Obtain insertion-failure and outcome-reconciliation tests.

### C12 — Memory switch, namespaces and example limits

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-memory-scope

Selected interrupt responses condition example storage and reflection submission on the memory setting. Action-save-examples and action-retrieve-examples use an assistant-ID namespace; retrieval requests at most five examples and formats at most 400 body characters per example. These controls limit selected feedback writes and retrieved prompt material.

**Recorded scope** — Function — Adapt assistant preferences from feedback · Function — Triage incoming email · Workflow — Capture feedback and reflect on preferences · Workflow — Ingest and triage mailbox · Action — Store labeled email examples · Action — Retrieve triage examples · Action — Generate email triage classification · Action — Initialize and potentially update runtime instructions

**Recorded limitations:**
- The lookup checks the email ID but writes use random UUIDs, so the check does not reliably deduplicate examples. Stored examples include full email data; truncation applies to formatted retrieved body text, not stored content.
- Retrieval is not shown to be conditioned on the memory switch, and drafting and rewriting initialize preferences separately. Default assistant IDs may share a namespace; actual isolation, authorization, provenance and retention are unverified.
- The prior action inventory narrowed retrieval to triage while noting an unresolved relationship to feedback; the cross-function influence is recorded here without asserting retrieval is a feedback-workflow step.

### C13 — Conditional preference reflection

**Recorded state:** implemented · **Mechanism:** mixed · **Evidence support:** 2/3 · **ID:** control-reflection

Action-preferences selects candidate preference categories from feedback, maps category names to store keys and instructions, and writes replacement instructions only when the structured model response sets update\_prompt. Drafting and rewriting initialize or read those stored preferences. The conditional write limits updates to model-selected cases and category instructions guide their content.

**Recorded scope** — Function — Adapt assistant preferences from feedback · Function — Prepare and send email replies · Workflow — Capture feedback and reflect on preferences · Agent/application — Preference reflection graphs · Action — Initialize and potentially update runtime instructions · Action — Generate drafts, questions and scheduling proposals

**Recorded limitations:**
- Category restrictions are prompts, not independent content validation or separate approval of the replacement. Model-selected changes can affect later behavior.
- The update path assumes an existing preference record; no shown version comparison, rollback, drift monitor or independent validation establishes safe updates. Obtain store history, isolation and update-review evidence.

### C14 — Secret ignore rules and dependency update configuration

**Recorded state:** implemented · **Mechanism:** configuration · **Evidence support:** 2/3 · **ID:** control-repository-hygiene

Git ignore rules cover local environment files and the Google Workspace secrets directory, helping prevent ordinary accidental addition of those paths. Dependabot configuration requests weekly grouped checks for root pip and GitHub Actions dependencies, helping identify available updates.

**Recorded scope** — Agent/application — Executive AI Assistant · 1 unresolved target

**Recorded limitations:**
- Ignore rules do not remove tracked files or establish absence of secrets elsewhere or in history. Configuration does not establish that dependency checks ran or updates were reviewed and applied.
- Unresolved control applicability: repo-14199e9db5e1. Target relationships not established by discovery.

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
| Q1 (ev-1d034216bb130fd4ac29c7ce0e1e32a5) | high / deployment | None linked | System owner / product engineering |
| Q2 (ev-999737320f8cb6c57dcfbb82d4a5affa) | high / deployment | None linked | Deployment owner / identity and access management |
| Q3 (ev-a8a0041fece30d9d49ad4e4367779716) | high / deployment | None linked | Workflow owner / deployment engineering |
| Q4 (ev-08b8db388385241c733e84148c30ba3a) | high / deployment | None linked | Operations owner / incident response |
| Q5 (ev-c59c8f181925be6576d4e76ff17120da) | high / deployment | None linked | Deployment owner / quality engineering |
| Q6 (ev-3fd38d2224ca92d7e041e5980243c641) | high / business | None linked | Business owner / accountable leader |
| Q7 (ev-6a994e2682e28b363dfeaa07a6b899ca) | normal / deployment | None linked | Release engineering / system owner |
| Q8 (ev-9c2a59d63f486c852d10ebf02c4f5fcd) | high / deployment and business | R1 | Operations / incident response; business owner as needed |
| Q9 (ev-d9338a6ad6e459fd8ffd7dd70e2117a1) | high / deployment and business | R2 | Operations / incident response; business owner as needed |
| Q10 (ev-0ee0dfcac8ded80d769e8f5ec8b56165) | high / deployment and business | R3 | Agent engineering / security; business owner as needed |
| Q11 (ev-0623c53716a7f7b1e61863004f353163) | high / deployment and business | R4 | Privacy / security; business owner as needed |
| Q12 (ev-98f31adfb2cc97c0bb645bf4bd2bccc0) | high / deployment and business | R5 | Workflow owner / engineering; business owner as needed |
| Q13 (ev-a797bc2f84caae2fcb4f7d7f08614939) | high / deployment and business | R6 | Workflow owner / engineering; business owner as needed |
| Q14 (ev-3c4130d095266c4cc1e6db7f4600f92d) | high / deployment and business | R7 | Operations / incident response; business owner as needed |
| Q15 (ev-19441e149872555ee9f161325cc20fa6) | high / deployment and business | R8 | System owner / product engineering; business owner as needed |
| Q16 (ev-9e1dc99a4368138d63498202395afd03) | normal / deployment and business | R9 | Operations / incident response; business owner as needed |
| Q17 (ev-fc2afdcec9f3a00a9d05920e68706d67) | normal / deployment and business | R10 | Operations / incident response; business owner as needed |

## Scope and evidence notes

**Evidence confidence:** 0 unassessed; 1 limited or indirect; 2 source-anchored; 3 independently corroborated (not assigned by the source-only assessment). This is not control effectiveness or loss probability.
**Source revisions:** repo-14199e9db5e1: 758db7174223da7864feea7c9f8d1aba12923037
**Stage coverage:** index: complete; semantic: complete; discover: incomplete; actions: incomplete; controls: incomplete; evidence: incomplete
Criterion links indicate possible relevance, not assessed compliance.

**Assessment limitations:**
- A selected summary, not a complete assessment or underwriting decision. No code or tests were executed by the scanner.
- Insurance materiality is not established by source observations. Classifications distinguish a source-supported failure hypothesis from an underwriting inquiry; review priority is not a risk rating.
- Production deployment and business mandate are not independently verified; contextual responses are not included.
- Mapped criteria are relevance leads, not compliance or applicability determinations. Unlisted items do not establish absence of risk.
- Light scan reviews bounded excerpts; uninspected pathways and criteria remain unresolved.
- Only the supplied numbered excerpts were examined; no code was executed and no runtime, deployment, production behavior or actual loss is established.
- The source identity supplied is repo-14199e9db5e1; no full repository content hash or commit hash was provided.
- Effective configuration, grants, resume authorization, external service behavior, monitoring and recovery remain unverified.
- Review priority indicates follow-up order, not risk severity, materiality or insurability.
- Selected source-anchored risk scenarios only. Unmapped criteria were not assessed; mapped criteria are relevance links, not conclusions.

## Evaluation evidence consistency

Recognized 0 stored reports and 0 comparisons; 0 discrepancies. No discrepancy does not establish evidence integrity.
- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

Detailed source anchors, confidence rationales, criterion links, stable IDs and structured relationships are preserved in the matching assessment JSON. Full questions are in the information request.
