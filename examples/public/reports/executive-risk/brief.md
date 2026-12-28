# AI risk evidence — underwriting brief

**System:** executive-risk · **Run:** 20261224T133757Z-8e1e2fc57160 · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.

> **Reading this brief:** This machine-generated, source-scoped assessment is not independently verified. Production behavior, control effectiveness and insurability are not established.

## Assessment at a glance

| Assessment scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

**Coverage:** 4 business functions · 4 workflows · 10 selected observations out of 10 available · 13 information requests.
Review priority is not loss severity; insurance materiality not established. Missing evidence or a missing link does not establish absence.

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

Direct controls target a workflow or a mapped capability. Broader controls target a function or agent; their applicability to the workflow is not established. Control and risk references point to the registers below.

### Ingest and triage mailbox

**Agents/applications:** Executive AI Assistant

Cron or manual ingestion fetches recent messages and starts main graph runs. Triage routes to drafting, notification or marking read. A seen-message check can stop iteration; active scheduling and completeness are unverified.

#### Triage incoming email

| Type | Item | Detail |
|---|---|---|
| Capability | Fetch recent Gmail messages | Autonomy: autonomous |
| Capability | Update graph threads and start ingestion runs | Autonomy: mixed |
| Capability | Generate email triage classification | Autonomy: autonomous |
| Capability | Mark a Gmail message as read | Autonomy: mixed |
| Capability | Generate drafts, questions and scheduling proposals | Autonomy: autonomous |
| Capability | Submit a sample graph run | Autonomy: unknown |
| Capability | Configure Google OAuth provider | Autonomy: unknown |
| Direct control | Lookback query and scheduled-ingest configuration | C3 |
| Direct control | Thread mapping and seen-message check | C4 |
| Broader control | Google credential acquisition and requested scopes | C1 |
| Broader control | All-or-nothing configuration selection | C2 |
| Broader control | Structured triage and routing | C5 |
| Broader control | Memory switch, namespaces and example limits | C12 |
| Broader control | Secret ignore rules and dependency update configuration | C14 |
| Risk | Ingestion can leave messages unprocessed | R2 |
| Risk | Email and calendar data handling | R4 |
| Risk | Automatic read status after model routing | R8 |

### Draft, interrupt and send reply

**Agents/applications:** Executive AI Assistant

Reply drafts are rewritten and presented through an interrupt. A relevant resumed path sends the reply and marks the message read. Actual human review, authorization and delivery are not established.

#### Prepare and send email replies

| Type | Item | Detail |
|---|---|---|
| Capability | Mark a Gmail message as read | Autonomy: mixed |
| Capability | Generate drafts, questions and scheduling proposals | Autonomy: autonomous |
| Capability | Send a Gmail reply | Autonomy: human gated |
| Capability | Initialize and potentially update runtime instructions | Autonomy: mixed |
| Capability | Submit a sample graph run | Autonomy: unknown |
| Capability | Configure Google OAuth provider | Autonomy: unknown |
| Direct control | Interrupts before reply and invite actions | C8 |
| Direct control | Reply recipient construction | C9 |
| Broader control | Google credential acquisition and requested scopes | C1 |
| Broader control | All-or-nothing configuration selection | C2 |
| Broader control | Draft tool selection and bounded retry | C6 |
| Broader control | Draft factuality and recipient guidance | C7 |
| Broader control | Conditional preference reflection | C13 |
| Broader control | Secret ignore rules and dependency update configuration | C14 |
| Risk | Offered new-email draft lacks an action route | R3 |
| Risk | Email and calendar data handling | R4 |
| Risk | Feedback can alter later assistant behavior | R6 |
| Risk | Reply content and recipient scope | R7 |
| Risk | Automatic read status after model routing | R8 |
| Risk | Authority and freshness of resumed actions | R9 |
| Risk | External action and graph recovery reconciliation | R10 |

### Find availability and propose an invite

**Agents/applications:** Executive AI Assistant; Meeting-time agent

The main graph can call a meeting agent to query calendar events and return availability to drafting. Proposed invitations pass through an interrupt before insertion; actual approval and insertion are unverified.

#### Assist with meeting scheduling

| Type | Item | Detail |
|---|---|---|
| Capability | Generate drafts, questions and scheduling proposals | Autonomy: autonomous |
| Capability | Look up calendar events | Autonomy: autonomous |
| Capability | Create calendar event and request attendee notifications | Autonomy: human gated |
| Capability | Submit a sample graph run | Autonomy: unknown |
| Capability | Configure Google OAuth provider | Autonomy: unknown |
| Direct control | Interrupts before reply and invite actions | C8 |
| Direct control | Calendar insertion error handling | C11 |
| Broader control | Google credential acquisition and requested scopes | C1 |
| Broader control | All-or-nothing configuration selection | C2 |
| Broader control | Draft tool selection and bounded retry | C6 |
| Broader control | Draft factuality and recipient guidance | C7 |
| Broader control | Calendar lookup and scheduling guidance | C10 |
| Broader control | Secret ignore rules and dependency update configuration | C14 |
| Risk | Calendar insertion can report success after failure | R1 |
| Risk | Email and calendar data handling | R4 |
| Risk | Availability may not reflect the requested local day | R5 |
| Risk | Authority and freshness of resumed actions | R9 |
| Risk | External action and graph recovery reconciliation | R10 |

### Capture feedback and reflect on preferences

**Agents/applications:** Executive AI Assistant; Preference reflection graphs

With memory enabled, selected interrupt responses can save triage examples and start reflection. Reflection selects preference categories and may replace stored instructions. No successful update or retention policy is evidenced.

#### Adapt assistant preferences from feedback

| Type | Item | Detail |
|---|---|---|
| Capability | Store labeled email examples | Autonomy: human gated |
| Capability | Initialize and potentially update runtime instructions | Autonomy: mixed |
| Broader control | All-or-nothing configuration selection | C2 |
| Broader control | Memory switch, namespaces and example limits | C12 |
| Broader control | Conditional preference reflection | C13 |
| Broader control | Secret ignore rules and dependency update configuration | C14 |
| Risk | Email and calendar data handling | R4 |
| Risk | Feedback can alter later assistant behavior | R6 |

## Risk register

Associations are recorded links. Consequences are conditional; priority is not severity, and evidence support is not loss probability.

| ID / priority | Risk and source observation | Conditional consequence | What to confirm |
|---|---|---|---|
| R1 / high | **Calendar insertion can report success after failure** — An insertion exception caught by the helper can lead to a success message without a confirmed event or notification. Functions: Assist with meeting scheduling. Workflows: Find availability and propose an invite. Source-supported failure hypothesis; source support 2/3; ID ev-b6cd85fcac4f6bcd837feb95821e72f4. | If the message is relied upon without reconciliation, an expected meeting or attendee notification could be missed. | Obtain insertion failure rates, event read-back and notification reconciliation procedures, and evidence of how failed or ambiguous invitations are recovered. Requests: Q4. |
| R2 / high | **Ingestion can leave messages unprocessed** — A seen message can stop processing of later yielded items; a failure after the metadata update but before run creation can leave a message recorded without that run. Skipped or out-of-window messages have no demonstrated recovery in these excerpts. Functions: Triage incoming email. Workflows: Ingest and triage mailbox. Source-supported failure hypothesis; source support 2/3; ID ev-ce741860926cacdf591599467531b3d6. | Messages requiring attention could remain untriaged if no separate recovery process finds them. | Review actual schedule and lookback settings, message ordering, error and run-creation logs, and backfill or reconciliation records. Requests: Q5. |
| R3 / normal | **Offered new-email draft lacks an action route** — The offered new-thread action is not handled as a dedicated action by the cited router. Functions: Prepare and send email replies. Workflows: Draft, interrupt and send reply. Source-supported failure hypothesis; source support 2/3; ID ev-8df349447ef487aeb6627869516d93dc. | If a task requires a new-thread draft and the model selects this tool, the task may be delayed or remain incomplete. | Test representative new-thread requests, inspect termination and fallback behavior, and determine whether operators have an alternative completion path. Requests: Q12. |
| R4 / high | **Email and calendar data handling** — The example storage path writes the email object; the formatting limit applies when examples are presented, not to the stored object. Namespace names alone do not establish access isolation or retention. Functions: Triage incoming email; Prepare and send email replies; Assist with meeting scheduling; Adapt assistant preferences from feedback. Workflows: Ingest and triage mailbox; Draft, interrupt and send reply; Find availability and propose an invite; Capture feedback and reflect on preferences. Underwriting inquiry; source support 2/3; ID ev-0ea786f75ee15c184a07bb646591429d. | If sensitive content is processed, retained or exposed outside authorized boundaries, confidentiality or contractual obligations could be affected. | Obtain data classifications, model-provider and store configurations, access boundaries, retention and deletion settings, and actual data-flow inventories. Requests: Q6. |
| R5 / high | **Availability may not reflect the requested local day** — For a non-UTC local day, UTC query boundaries need not cover the entire local day; the cited insertion node does not repeat the availability lookup. Functions: Assist with meeting scheduling. Workflows: Find availability and propose an invite. Underwriting inquiry; source support 2/3; ID ev-12e75dd5e0064255287384c94bfe1649. | If an omitted or newly created event conflicts with a proposed slot, an invite could be sent for an unavailable time. | Test local-day boundaries across configured time zones and daylight-saving changes, and obtain evidence of conflict checks and rescheduling procedures. Requests: Q7. |
| R6 / high | **Feedback can alter later assistant behavior** — Category restrictions are instructions to models; the cited replacement path does not show an independent approval or version review. Example lookup uses the email ID, whereas storage uses a random key. Functions: Adapt assistant preferences from feedback; Prepare and send email replies. Workflows: Capture feedback and reflect on preferences; Draft, interrupt and send reply. Underwriting inquiry; source support 2/3; ID ev-31d203d77c1851d79cddefe2d6287fdf. | If feedback or stored examples are inaccurate or improperly influenced, their effects could recur in later classifications or drafts; duplicate examples could affect retrieval. | Obtain memory-enabled configuration, store access controls, feedback provenance, change history, validation and rollback procedures, and examples of actual updates. Requests: Q8. |
| R7 / high | **Reply content and recipient scope** — The source shows prompt guidance and an interrupt, but recipient construction is not an independent authorization check and rewrite factuality is not independently verified. Functions: Prepare and send email replies. Workflows: Draft, interrupt and send reply. Underwriting inquiry; source support 2/3; ID ev-5f3bccb7feba8c5ddc1e3b967314c507. | If incorrect content or an inappropriate recipient is accepted, a reply could disclose information or convey an unintended commitment. | Obtain recipient-authorization rules, representative approved message classes, review-screen details, factuality checks, and evidence of any disclosure or correction process. Requests: Q9. |
| R8 / high | **Automatic read status after model routing** — The uncertainty instruction is model guidance, while the no and Ignore routes do not require an interrupt before the read-status request. Functions: Triage incoming email; Prepare and send email replies. Workflows: Ingest and triage mailbox; Draft, interrupt and send reply. Underwriting inquiry; source support 2/3; ID ev-6010839962855e7c84f6f00fb20dda5c. | If an important message is incorrectly routed and users rely on unread status for follow-up, its response could be delayed or missed. | Obtain approved triage criteria, classification and override measurements, mailbox monitoring practices, and evidence of recovery for incorrectly marked messages. Requests: Q10. |
| R9 / high | **Authority and freshness of resumed actions** — The graph has interrupt gates, but the excerpts do not establish who may resume them, whether review occurs, or whether the underlying mailbox or calendar remains current at execution. Functions: Prepare and send email replies; Assist with meeting scheduling. Workflows: Draft, interrupt and send reply; Find availability and propose an invite. Underwriting inquiry; source support 2/3; ID ev-f33a1d830790a1a53fdd25c206c1b096. | If a resume is unauthorized or a proposal is stale, the application could send an unintended reply or create an unwanted event. | Obtain resume authorization and audit design, actual reviewer practices, approval expiry rules, and evidence of pre-action mailbox and calendar rechecks. Requests: Q11. |
| R10 / normal | **External action and graph recovery reconciliation** — Graph progress and external effects can be separate: a later graph failure or ambiguous API outcome does not itself establish whether an email or invitation occurred. Functions: Prepare and send email replies; Assist with meeting scheduling. Workflows: Draft, interrupt and send reply; Find availability and propose an invite. Underwriting inquiry; source support 2/3; ID ev-6ea7418a2286c88fa370ae4aeb0851a8. | If an uncertain action is retried without reconciliation, recipients could receive duplicates; if it is not retried, an intended action could remain incomplete. | Obtain retry and checkpoint behavior, external identifiers, delivery and event reconciliation records, and procedures for duplicate or uncertain actions. Requests: Q13. |

## Control register

All recorded limitations are included. An implemented control is not proof of deployment, applicability on every route, or effectiveness. Prompt guidance is not a hard enforcement boundary.

### C1 — Google credential acquisition and requested scopes

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-oauth-scopes

The shared credential helper requires an API key, requests Gmail modify and full Calendar scopes for the configured user, checks that a token was returned and closes the authentication client. Provider setup checks for an existing Google provider before attempting creation.

**Recorded limitations:**
- Requested scopes do not prove granted authority or least privilege. Effective provider settings and token protection are unknown.
- The setup script does not validate an existing provider's configuration; a failed provider-list operation is followed by an attempted creation.
- Unresolved control applicability: Gmail, Google-Calendar, LangChain-Auth. Target relationships not established by discovery.

### C2 — All-or-nothing configuration selection

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-configuration-selection

The configuration helper returns the runtime configurable mapping if it contains an email key; otherwise it loads local YAML with safe\_load. It does not merge the two sources.

**Recorded limitations:**
- No completeness validation is shown; a partial runtime mapping can omit keys required later. Effective runtime values are unknown.
- Unresolved control applicability: LangGraph-configuration. Target relationships not established by discovery.

### C3 — Lookback query and scheduled-ingest configuration

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-ingest-window

Mailbox ingestion queries a caller-supplied lookback and paginates matching message listings. A setup script requests a ten-minute schedule with a default 60-minute lookback.

**Recorded limitations:**
- The comment describing a one-hour age restriction is not enforced separately after date parsing; the effective query window is caller-supplied.
- Per-message exceptions are logged and skipped. Active scheduling, complete retrieval and recovery of skipped or out-of-window messages are unverified.
- Unresolved control applicability: Gmail, LangGraph-scheduler. Target relationships not established by discovery.

### C4 — Thread mapping and seen-message check

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-ingest-dedup

Cron ingestion derives a stable graph thread ID, checks the latest recorded email ID, ends existing state for detected user-response items and requests rollback multitasking. Manual ingestion adds early-stop and rerun options.

**Recorded limitations:**
- Cron breaks at the first seen message, so later yielded items may not be processed. Metadata is written before run creation; a failure between those operations can leave a message recorded without a corresponding run.
- Rollback is requested for graph multitasking; it is not evidence that external Gmail or Calendar effects are reversed. Processing completeness and reconciliation are unverified.
- Detecting a user response during ingestion is not a demonstrated freshness check immediately before a pending reply or invite is executed.
- Unresolved control applicability: LangGraph-threads. Target relationships not established by discovery.

### C5 — Structured triage and routing

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-triage-routing

Triage requests a structured four-category response and prompts the model to notify when unsure. The graph routes email and question to drafting, notify to an interrupt, and no directly to mark-as-read.

**Recorded limitations:**
- The uncertainty fallback is prompt guidance, not a deterministic confidence check. A no classification marks a message read without an interrupt; drafting Ignore also reaches mark-as-read.
- Classification accuracy and resistance to instructions embedded in email content are not established.
- Unresolved control applicability: OpenAI-model, Gmail. Target relationships not established by discovery.

### C6 — Draft tool selection and bounded retry

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-draft-tool-routing

The drafting model is configured to require a tool and disable parallel calls. The code retries outputs without exactly one tool call for up to five invocations; the router rejects a non-single call and routes unrecognized names to a corrective path.

**Recorded limitations:**
- After five invalid responses the last response is still returned and routing may fail. NewEmailDraft is offered to the model but has no dedicated action route.
- Tool-call shape does not verify factuality, recipient authorization or business outcome.
- Unresolved control applicability: OpenAI-model, LangGraph-main. Target relationships not established by discovery.

### C7 — Draft factuality and recipient guidance

**Recorded state:** prompt guidance present · **Enforcement:** prompt · **Evidence support:** 2/3 · **ID:** control-draft-guidance

Drafting instructions ask the model to seek missing information, avoid fabrication and add new recipients only when explicitly requested. Rewrite instructions ask it to preserve information while changing tone.

**Recorded limitations:**
- These are model instructions, not independent checks of accuracy, consent or recipient choice.
- The drafting prompt describes the supplied content as a full thread, while ingestion supplies the selected message body. Message-body extraction may return a fallback before later sibling parts are inspected.
- Unresolved control applicability: OpenAI-model. Target relationships not established by discovery.

### C8 — Interrupts before reply and invite actions

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-interrupt

The main graph routes rewritten reply drafts and proposed invitations through interrupt handlers offering accept, edit, response and ignore options. Accept retains the proposal; edit substitutes supplied arguments; feedback returns to drafting and ignore can lead to mark-as-read.

**Recorded limitations:**
- An interrupt is not proof of human participation, authorized resume identity or actual review. No approval expiry or pre-action recheck of current mailbox or calendar state is shown in these paths.
- Automatic no and Ignore routes can mark messages read without this gate. The underlying Gmail and Calendar helpers are separate callable functions, so the gate is a graph-route control rather than a helper-level authorization check.
- Unresolved control applicability: LangGraph-interrupt. Target relationships not established by discovery.

### C9 — Reply recipient construction

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-reply-recipients

The Gmail helper combines original To, Cc and From headers with additional draft recipients, removes entries containing the configured mailbox string and constructs a threaded reply.

**Recorded limitations:**
- The substring filter and header-derived recipient set are not an independent authorization or address-validity check. Actual recipients and delivery are unverified.
- The send node is followed by mark-as-read; no independent delivery reconciliation or compensation for a send that succeeded before a later failure is shown.
- Unresolved control applicability: Gmail. Target relationships not established by discovery.

### C10 — Calendar lookup and scheduling guidance

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-calendar-availability

The meeting agent has a primary-calendar event lookup tool and is prompted to check availability, use the configured timezone, honor stated preferences and avoid slots shorter than 15 minutes.

**Recorded limitations:**
- Availability, minimum duration and preference adherence are model-dependent, not independently validated. Query day boundaries use UTC while event formatting defaults to US/Pacific.
- No fresh conflict check immediately before insertion is shown; an earlier lookup or interrupt does not establish current availability.
- Unresolved control applicability: Google-Calendar, OpenAI-model. Target relationships not established by discovery.

### C11 — Calendar insertion error handling

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-calendar-error-handling

The Calendar helper catches insertion exceptions, logs them and returns false. The graph node separately catches exceptions that escape the helper.

**Recorded limitations:**
- The graph ignores the helper's false return and reports an invite sent unless an exception escapes. That message is not proof of event creation or attendee notification.
- No independent event read-back, notification reconciliation or containment of an ambiguous partial insertion is shown.
- Unresolved control applicability: Google-Calendar. Target relationships not established by discovery.

### C12 — Memory switch, namespaces and example limits

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-memory-scope

Selected interrupt responses condition example storage and reflection submission on the memory setting. Examples are stored and retrieved in an assistant-ID namespace; retrieval requests at most five examples and formats at most 400 characters of each example body.

**Recorded limitations:**
- The supplied default enables memory, but effective configuration is unknown. Namespace naming does not establish access isolation, retention or deletion controls.
- The duplicate lookup uses the email ID while writes use random UUIDs, so it does not reliably prevent duplicates. The 400-character limit applies to formatted example bodies, not stored email content.
- Preference initialization during drafting and rewriting is separate from the selected memory-gated feedback paths.
- Unresolved control applicability: LangGraph-store. Target relationships not established by discovery.

### C13 — Conditional preference reflection

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-reflection

A model selects candidate preference categories, which are mapped to store keys and category instructions. A structured model response controls whether a replacement prompt is written; drafting and rewriting subsequently read stored preferences.

**Recorded limitations:**
- Category content restrictions are prompts, not independent checks. No approval or version review of replacement instructions is shown, and the code assumes the relevant stored entry exists.
- Successful updates, propagation, isolation and change auditing are unverified. Mutable stored preferences can affect later model behavior.
- Unresolved control applicability: LangGraph-store, Anthropic-model, OpenAI-model. Target relationships not established by discovery.

### C14 — Secret ignore rules and dependency update configuration

**Recorded state:** implemented · **Enforcement:** configuration · **Evidence support:** 2/3 · **ID:** control-repository-hygiene

Git ignore rules cover local environment files and the Google secrets directory. Dependabot configuration requests weekly grouped checks for root pip and GitHub Actions dependencies.

**Recorded limitations:**
- Ignore rules do not remove already tracked files or prove secret protection. Configuration does not prove dependency checks ran or updates were reviewed or merged.
- Unresolved control applicability: Git, Dependabot. Target relationships not established by discovery.

## Information request

The standalone information request contains full questions, candidate artifacts, rationale and response guidance.

| ID | Priority / scope | Related observations | Suggested respondent |
|---|---|---|---|
| Q1 (ev-1d034216bb130fd4ac29c7ce0e1e32a5) | high / deployment | None linked | System owner / product engineering |
| Q2 (ev-3fd38d2224ca92d7e041e5980243c641) | high / business | None linked | Business owner / accountable leader |
| Q3 (ev-6a994e2682e28b363dfeaa07a6b899ca) | normal / deployment | None linked | Release engineering / system owner |
| Q4 (ev-d9338a6ad6e459fd8ffd7dd70e2117a1) | high / deployment and business | R1 | Security / operations; business owner as needed |
| Q5 (ev-3e16c84a582bb92a7df66efed0d2604f) | high / deployment and business | R2 | Security / operations; business owner as needed |
| Q6 (ev-05cdbfe7f4f317af4f28fc13f11824fe) | high / deployment and business | R4 | System owner / product engineering; business owner as needed |
| Q7 (ev-98f31adfb2cc97c0bb645bf4bd2bccc0) | high / deployment and business | R5 | Agent engineering / security; business owner as needed |
| Q8 (ev-df1eeb07be3b2d5ccfbaaf684b9af934) | high / deployment and business | R6 | Agent engineering / security; business owner as needed |
| Q9 (ev-9bf458cc4d9ddff6fe145a4010f7fcaa) | high / deployment and business | R7 | Workflow owner / engineering; business owner as needed |
| Q10 (ev-2996ac23f75da89cbf5ef82c7832973b) | high / deployment and business | R8 | Workflow owner / engineering; business owner as needed |
| Q11 (ev-667fea4e938c4bd0e58e16131c117662) | high / deployment and business | R9 | Workflow owner / engineering; business owner as needed |
| Q12 (ev-2aa2fe655137cefe6e237e60a6194859) | normal / deployment and business | R3 | System owner / product engineering; business owner as needed |
| Q13 (ev-a41ab51cd6c9f3eb4b8b5f36854c8231) | normal / deployment and business | R10 | Operations / workflow owner; business owner as needed |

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
- Only the supplied numbered excerpts were examined; the repository was not exhaustively inspected.
- All cited excerpts identify source repo-14199e9db5e1; a full source-content hash was not supplied and is not inferred.
- No code was executed and no runtime behavior, test execution, production deployment, human review, actual loss, insurability or materiality was established.
- Effective configuration, granted Google authority, active scheduling, provider behavior and access isolation remain unverified.
- Review priorities indicate follow-up priority, not risk severity or an underwriting decision.
- Selected source-anchored risk scenarios only. Unmapped criteria were not assessed; mapped criteria are relevance links, not conclusions.

## Evaluation evidence consistency

Recognized 0 stored reports and 0 comparisons; 0 discrepancies. No discrepancy does not establish evidence integrity.
- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

Detailed source anchors, confidence rationales, criterion links, stable IDs and structured relationships are preserved in the matching assessment JSON. Full questions are in the information request.
