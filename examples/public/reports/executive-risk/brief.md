# AI risk evidence — underwriting brief

**System:** executive-risk · **Run:** 20261228T140114Z-4c87a5524cd3 · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.

> **Reading this brief:** This machine-generated, source-scoped assessment is not independently verified. Production behavior, control effectiveness and insurability are not established.

## Assessment at a glance

| Assessment scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

**Coverage:** 4 business functions · 4 workflows · 11 selected observations out of 11 available · 18 information requests.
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

Cron or manual ingestion fetches recent messages and starts main graph runs. Triage routes to drafting, notification or marking read. The cron loop stops on a matching recent email ID; active scheduling and completeness are unverified.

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
| Direct control | Structured triage and routing | C5 |
| Broader control | Google credential acquisition and requested scopes | C1 |
| Broader control | All-or-nothing configuration selection | C2 |
| Broader control | Memory switch, namespaces and example limits | C12 |
| Broader control | Secret ignore rules and dependency update configuration | C14 |
| Risk | Ingestion can stop before processing unseen messages | R1 |
| Risk | Pending actions and completed sends require reconciliation | R3 |
| Risk | Stored examples and model prompts may carry mailbox information | R4 |
| Risk | Lookback and per-message errors may leave mail unprocessed | R8 |
| Risk | Model routing can remove the unread signal | R9 |
| Risk | Shared credentials and external providers define a broad boundary | R10 |

### Draft, interrupt and send reply

**Agents/applications:** Executive AI Assistant

Reply drafts are rewritten and presented through an interrupt. A relevant resumed path sends the reply and marks the message read. The interrupt is a software interface, not proof of human review, authorized resumption or delivery. NewEmailDraft is offered to the model but has no dedicated action route.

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
| Risk | Pending actions and completed sends require reconciliation | R3 |
| Risk | Stored examples and model prompts may carry mailbox information | R4 |
| Risk | Reply content and recipients depend on a software interrupt | R6 |
| Risk | Feedback can change instructions used in later actions | R7 |
| Risk | Model routing can remove the unread signal | R9 |
| Risk | Shared credentials and external providers define a broad boundary | R10 |
| Risk | Some draft selections may not reach an intended action | R11 |

### Find availability and propose an invite

**Agents/applications:** Executive AI Assistant; Meeting-time agent

The main graph can call a meeting agent to query calendar events and return availability to drafting. Proposed invitations pass through an interrupt before insertion. Calendar queries use UTC day boundaries while event formatting defaults to US/Pacific; actual approval and insertion are unverified. The graph reports success without checking the helper's false return on insertion error.

#### Assist with meeting scheduling

| Type | Item | Detail |
|---|---|---|
| Capability | Generate drafts, questions and scheduling proposals | Autonomy: autonomous |
| Capability | Look up calendar events | Autonomy: autonomous |
| Capability | Create calendar event and request attendee notifications | Autonomy: human gated |
| Capability | Submit a sample graph run | Autonomy: unknown |
| Capability | Configure Google OAuth provider | Autonomy: unknown |
| Direct control | Interrupts before reply and invite actions | C8 |
| Direct control | Calendar lookup and scheduling guidance | C10 |
| Direct control | Calendar insertion error handling | C11 |
| Broader control | Google credential acquisition and requested scopes | C1 |
| Broader control | All-or-nothing configuration selection | C2 |
| Broader control | Draft tool selection and bounded retry | C6 |
| Broader control | Draft factuality and recipient guidance | C7 |
| Broader control | Secret ignore rules and dependency update configuration | C14 |
| Risk | Calendar insertion can be reported as successful after failure | R2 |
| Risk | Pending actions and completed sends require reconciliation | R3 |
| Risk | Calendar availability can depend on mismatched time boundaries | R5 |
| Risk | Shared credentials and external providers define a broad boundary | R10 |
| Risk | Some draft selections may not reach an intended action | R11 |

### Capture feedback and reflect on preferences

**Agents/applications:** Executive AI Assistant; Preference reflection graphs

With memory enabled, selected interrupt responses can save triage examples and start reflection. Reflection selects preference categories and may replace stored instructions. The example lookup uses the email ID but writes use random UUIDs; reliable deduplication and successful updates are unverified.

#### Adapt assistant preferences from feedback

| Type | Item | Detail |
|---|---|---|
| Capability | Store labeled email examples | Autonomy: human gated |
| Capability | Initialize and potentially update runtime instructions | Autonomy: mixed |
| Direct control | Conditional preference reflection | C13 |
| Broader control | All-or-nothing configuration selection | C2 |
| Broader control | Memory switch, namespaces and example limits | C12 |
| Broader control | Secret ignore rules and dependency update configuration | C14 |
| Risk | Stored examples and model prompts may carry mailbox information | R4 |
| Risk | Feedback can change instructions used in later actions | R7 |

## Risk register

Associations are recorded links. Consequences are conditional; priority is not severity, and evidence support is not loss probability.

| ID / priority | Risk and source observation | Conditional consequence | What to confirm |
|---|---|---|---|
| R1 / high | **Ingestion can stop before processing unseen messages** — A previously seen message ends the entire cron iteration rather than only skipping that message. A failure after the metadata update but before run creation can also leave a seen marker without the requested run. Functions: Triage incoming email. Workflows: Ingest and triage mailbox. Source-supported failure hypothesis; source support 2/3; ID ev-02f6eb9b58e5f42eddbd64f4b20d1281. | If unseen messages remain later in the fetched sequence, or if run creation fails after the marker is written, messages can go without the intended triage run. | Verify provider ordering, run-creation failure handling, monitoring of marker-to-run consistency, and replay or reconciliation procedures with controlled tests. Requests: Q8. |
| R2 / high | **Calendar insertion can be reported as successful after failure** — An insertion exception caught by the helper can produce a success message even though the helper returned false. The graph then routes back to drafting. Functions: Assist with meeting scheduling. Workflows: Find availability and propose an invite. Source-supported failure hypothesis; source support 2/3; ID ev-b6cd85fcac4f6bcd837feb95821e72f4. | A subsequent draft or user could treat an uncreated event or unconfirmed notification as complete, potentially leaving attendees without the intended meeting. | Inspect controlled insertion-failure tests, graph traces, event read-back and notification reconciliation, including handling of uncertain provider outcomes. Requests: Q9. |
| R3 / high | **Pending actions and completed sends require reconciliation** — The excerpts show no immediate mailbox or calendar freshness check before these actions and no reconciliation of a completed reply followed by mark-read failure. Requested rollback multitasking does not itself establish reversal of external effects. Functions: Triage incoming email; Prepare and send email replies; Assist with meeting scheduling. Workflows: Ingest and triage mailbox; Draft, interrupt and send reply; Find availability and propose an invite. Underwriting inquiry; source support 2/3; ID ev-17190c9169e97763abb66b79313c31c8. | A delayed or repeated execution could act on stale circumstances or duplicate an external communication if recovery retries are not coordinated with provider outcomes. | Inspect resume expiry, authorization and freshness checks, retry policies, provider idempotency, sent-message and event reconciliation, and compensation procedures. Requests: Q10. |
| R4 / high | **Stored examples and model prompts may carry mailbox information** — The example lookup uses the email ID while the write uses a random key. Retrieval is limited, but the shown write does not establish storage retention or tenant isolation; provider handling is also unverified. Functions: Adapt assistant preferences from feedback; Triage incoming email; Prepare and send email replies. Workflows: Capture feedback and reflect on preferences; Ingest and triage mailbox; Draft, interrupt and send reply. Underwriting inquiry; source support 2/3; ID ev-17d898d4ffecc52bdfcd54488dfeff63. | If namespaces are shared across intended boundaries or provider and store controls are inadequate, email content could be retained or exposed beyond its intended audience; repeated examples could also influence later triage. | Inspect assistant-ID assignment, store authorization and isolation, retention and deletion policies, provider data terms, example deduplication and cross-namespace tests. Requests: Q11. |
| R5 / high | **Calendar availability can depend on mismatched time boundaries** — The query boundaries and formatting default are not derived from the configured timezone in the shown tool. No independent conflict check immediately before insertion is shown. Functions: Assist with meeting scheduling. Workflows: Find availability and propose an invite. Underwriting inquiry; source support 2/3; ID ev-7283c520ec6d8d05e88ba29342a5587d. | Depending on timezone, event timing and model interpretation, an invitation could be proposed for an unavailable or unintended time. | Test local-day boundaries, daylight-saving transitions, all-day events and the effective timezone configuration; inspect conflict checks and event read-back. Requests: Q12. |
| R6 / high | **Reply content and recipients depend on a software interrupt** — Edited arguments are substituted directly, and recipient construction uses headers and substring filtering. The excerpts do not establish the identity or authority of an interrupt resumer or independent content and recipient validation. Functions: Prepare and send email replies. Workflows: Draft, interrupt and send reply. Underwriting inquiry; source support 2/3; ID ev-7ffbb2b4fcfc133a87cdeb1dd73b5202. | If an incorrect draft, unauthorized edit or inappropriate recipient set is executed, a reply could disclose information or communicate an unintended commitment. | Inspect interrupt authentication and authorization, actual review procedures, recipient previews, address-parsing tests, prompt-injection evaluations and sent-message audit records. Requests: Q13. |
| R7 / high | **Feedback can change instructions used in later actions** — Category restrictions are included as model instructions; the shown replacement write has no separate approval or content validation. Successful updates and rollback are not established. Functions: Adapt assistant preferences from feedback; Prepare and send email replies. Workflows: Capture feedback and reflect on preferences; Draft, interrupt and send reply. Underwriting inquiry; source support 2/3; ID ev-8cce1c1225ca696a7241295180260535. | If feedback or reflection produces an inappropriate instruction and it is stored, later drafts or scheduling proposals could repeatedly reflect that instruction. | Review feedback authorization, category validation, instruction-change audit logs, versioning, rollback, monitoring and controlled tests of misleading feedback. Requests: Q14. |
| R8 / high | **Lookback and per-message errors may leave mail unprocessed** — The supplied excerpts do not show reconciliation for skipped messages or messages outside the lookback; the schedule request alone does not establish an active schedule. Functions: Triage incoming email. Workflows: Ingest and triage mailbox. Underwriting inquiry; source support 2/3; ID ev-f3493008e196f7b367b4e16a7acde3ab. | An outage longer than the effective lookback or a persistent processing exception could leave relevant mail untriaged unless another process recovers it. | Obtain effective schedules and lookbacks, error and backlog alerts, outage history, replay procedures and evidence of independent mailbox reconciliation. Requests: Q15. |
| R9 / high | **Model routing can remove the unread signal** — The instruction to notify when uncertain is prompt guidance; the shown routes do not independently validate whether a message needs attention before requesting the label change. Functions: Triage incoming email; Prepare and send email replies. Workflows: Ingest and triage mailbox; Draft, interrupt and send reply. Underwriting inquiry; source support 2/3; ID ev-f374909fef1a11d24561f98250056333. | If an important message is incorrectly routed and the label modification succeeds, reliance on unread status could make it less visible. | Obtain the approved triage mandate, classification evaluations by message type, mailbox monitoring practices and a recovery method for incorrectly marked messages. Requests: Q16. |
| R10 / normal | **Shared credentials and external providers define a broad boundary** — The code requests broad scopes, but the supplied excerpts do not establish actual grants, provider creation, authorized users or effective deployment access controls. Functions: Triage incoming email; Prepare and send email replies; Assist with meeting scheduling. Workflows: Ingest and triage mailbox; Draft, interrupt and send reply; Find availability and propose an invite. Underwriting inquiry; source support 2/3; ID ev-9e2cf9296c1a424961634b5ea566729e. | If broad grants are active and credentials or action authorization are mismanaged, the potential effects could extend across mailbox and calendar operations. | Obtain actual OAuth grants, user-to-credential mappings, provider configuration, access reviews, revocation procedures and audit coverage without sharing credentials. Requests: Q17. |
| R11 / normal | **Some draft selections may not reach an intended action** — The corrective path can return to drafting, while the bounded retry does not ensure a valid final tool call. Functions: Prepare and send email replies; Assist with meeting scheduling. Workflows: Draft, interrupt and send reply; Find availability and propose an invite. Underwriting inquiry; source support 2/3; ID ev-f5dcc56e063a6fc297f291a8feecbb44. | If these paths occur without effective recovery, a requested draft or scheduling proposal may be delayed or left incomplete. | Run controlled tests for new-thread requests, invalid model outputs and repeated corrective routing; inspect graph timeouts, alerts and user-visible failure handling. Requests: Q18. |

## Control register

All recorded limitations are included. An implemented control is not proof of deployment, applicability on every route, or effectiveness. Prompt guidance is not a hard enforcement boundary.

### C1 — Google credential acquisition and requested scopes

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-oauth-scopes

The shared credential helper requires an API key, requests Gmail modify and Calendar scopes for the configured user, checks for a returned token and closes the authentication client. Provider setup checks for an existing Google provider before attempting creation.

**Recorded limitations:**
- The requested scopes are broad; actual grants, provider configuration and least-privilege enforcement are unknown.
- A failed provider-list check is reported but setup proceeds to attempt creation. Provider and exception objects are printed; their contents and log protections are unknown.
- Unresolved control applicability: gmail, google-calendar, langchain-auth. Target relationships not established by discovery.

### C2 — All-or-nothing configuration selection

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-configuration-selection

If the runtime configurable mapping contains an email key, the helper uses that whole mapping; otherwise it loads local YAML with safe\_load. It does not merge the sources.

**Recorded limitations:**
- The helper does not validate completeness of the selected mapping. Effective values and change controls are unknown.

### C3 — Lookback query and scheduled-ingest configuration

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-ingest-window

Mailbox ingestion queries a caller-supplied lookback and paginates matching messages. A setup script requests a ten-minute cron with a default 60-minute lookback; individual message-processing exceptions are logged and skipped.

**Recorded limitations:**
- An active schedule and complete processing are not established. Messages missed outside the lookback or skipped on errors have no demonstrated reconciliation path.
- The comment about messages under an hour old is not accompanied by a separate one-hour check in the processing loop.
- Unresolved control applicability: gmail. Target relationships not established by discovery.

### C4 — Thread mapping and seen-message check

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-ingest-dedup

Cron and manual ingestion derive stable graph thread IDs, compare the stored latest email ID, end thread state for detected user responses and request rollback multitasking. Manual ingestion also exposes early-stop and rerun options.

**Recorded limitations:**
- The cron loop breaks on a matching message instead of only skipping it, so completeness depends on fetch ordering. Manual rerun options can alter duplicate handling.
- Metadata is updated before run creation; a failure between those operations can leave a seen marker without a corresponding run. Rollback multitasking is requested, not proof that external effects are reversed.
- Ending state on an observed user response is not proof of a fresh mailbox check immediately before an action; missed or delayed ingestion can leave a pending proposal stale.
- Unresolved control applicability: langgraph. Target relationships not established by discovery.

### C5 — Structured triage and routing

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-triage-routing

Triage requests a structured category and prompts the model to notify when unsure. The graph routes email and question to drafting, notify to an interrupt, and no directly to mark-as-read.

**Recorded limitations:**
- Notify-on-uncertainty is prompt guidance, not a deterministic confidence threshold or independent accuracy check.
- The no route marks read without an interrupt; classification quality and actual label modification are not verified.
- Unresolved control applicability: openai, gmail. Target relationships not established by discovery.

### C6 — Draft tool selection and bounded retry

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-draft-tool-routing

Drafting requests a tool call with parallel calls disabled and retries outputs without exactly one call up to five invocations. The router rejects a non-single call and routes unrecognized names to a corrective path.

**Recorded limitations:**
- The last response is returned even if all five attempts have invalid call counts; the router then raises rather than ensuring a successful action.
- NewEmailDraft is offered to the model but has no dedicated action route. Ignore can route directly to mark-read without an interrupt.
- A single structured call does not validate its facts, recipients, authorization or business outcome.
- Unresolved control applicability: openai. Target relationships not established by discovery.

### C7 — Draft factuality and recipient guidance

**Recorded state:** prompt guidance present · **Enforcement:** prompt · **Evidence support:** 2/3 · **ID:** control-draft-guidance

Drafting prompts ask the model to seek missing information, avoid fabrication and add new recipients only when explicitly requested. Rewrite prompts ask it to preserve information while changing tone.

**Recorded limitations:**
- These are model instructions, not independent checks of consent, factual equivalence or recipient authorization. The rewritten content replaces the draft content.
- Email content and stored preferences enter prompts; model-provider handling and resistance to instructions embedded in email are not established.
- Unresolved control applicability: openai. Target relationships not established by discovery.

### C8 — Interrupts before reply and invite actions

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-interrupt

The main graph routes rewritten replies and proposed invitations through interrupt handlers offering accept, edit, response and ignore options. Accept retains the proposal, edits substitute supplied arguments, and feedback routes back to drafting.

**Recorded limitations:**
- A software pause does not prove a person reviewed the action, the resume was authenticated or authorized, or the approval remained fresh when executed.
- The inspected action path shows no independent recheck of mailbox or calendar state immediately before execution. Triage no and drafting Ignore have separate mark-read paths without this gate.
- Edits are accepted as supplied arguments; independent validation of edited content and recipients is not shown.
- Unresolved control applicability: langgraph. Target relationships not established by discovery.

### C9 — Reply recipient construction

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-reply-recipients

The Gmail helper combines original To, Cc and From headers with additional recipients, removes entries containing the configured mailbox string, and constructs a threaded reply.

**Recorded limitations:**
- Substring filtering and header-derived recipients do not establish recipient authorization or accurate address parsing.
- The send call's return is not independently reconciled to delivery. The graph subsequently marks the message read; no compensation for a completed send followed by mark-read failure is shown.
- Unresolved control applicability: gmail. Target relationships not established by discovery.

### C10 — Calendar lookup and scheduling guidance

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-calendar-availability

A meeting agent has a primary-calendar event lookup tool and is prompted to check availability, use the configured timezone, respect stated preferences and avoid slots shorter than 15 minutes.

**Recorded limitations:**
- The minimum slot and availability rules are prompt guidance, not deterministic validation. No independent conflict or freshness check before insertion is shown.
- Queries use UTC day boundaries while formatting defaults to US/Pacific; alignment with the effective configured timezone is not demonstrated.
- Unresolved control applicability: google-calendar, openai. Target relationships not established by discovery.

### C11 — Calendar insertion error handling

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-calendar-error-handling

The calendar helper catches insertion exceptions, logs them and returns false; the graph node separately catches exceptions escaping the helper.

**Recorded limitations:**
- The graph ignores the helper's boolean and reports success if no exception escapes, including when the helper returned false.
- No independent event read-back, attendee-notification verification, reconciliation or compensation for partial provider effects is shown. A success message is not proof of the business outcome.
- The helper defaults the event timezone to PST; effective timezone behavior is unverified.
- Unresolved control applicability: google-calendar. Target relationships not established by discovery.

### C12 — Memory switch, namespaces and example limits

**Recorded state:** implemented · **Enforcement:** code · **Evidence support:** 2/3 · **ID:** control-memory-scope

Selected interrupt responses condition example storage and reflection submission on the memory setting. Examples are stored and searched under an assistant-ID namespace; retrieval requests at most five examples and formats at most 400 characters of each example body.

**Recorded limitations:**
- The lookup uses the email ID while writes use random UUIDs, so the shown check may not prevent duplicate examples.
- The limit applies to retrieved and formatted examples, not stored email size or retention. Search uses the email as a query; store isolation, embedding and retention are unknown.
- The default assistant ID is shared when no ID is supplied. Disabling new memory writes does not by itself demonstrate that existing examples are not retrieved.
- Unresolved control applicability: langgraph-store. Target relationships not established by discovery.

### C13 — Conditional preference reflection

**Recorded state:** implemented · **Enforcement:** mixed · **Evidence support:** 2/3 · **ID:** control-reflection

A model selects candidate preference categories mapped to store keys and category instructions. A structured model response controls whether replacement instructions are written; drafting and rewriting read stored preferences.

**Recorded limitations:**
- Category restrictions are model instructions. The shown write has no separate approval or content validation, so later behavior can change based on model-generated instructions.
- The updater assumes an existing store result; initialization, successful updates, version history, rollback and monitoring are not established.
- The selector's initial OpenAI assignment is overwritten by Anthropic. Actual provider calls and data handling are unverified.
- Unresolved control applicability: langgraph-store, openai, anthropic. Target relationships not established by discovery.

### C14 — Secret ignore rules and dependency update configuration

**Recorded state:** implemented · **Enforcement:** configuration · **Evidence support:** 2/3 · **ID:** control-repository-hygiene

Git ignore rules cover local environment files and the secrets directory. Dependabot configuration requests weekly grouped checks for root pip and GitHub Actions dependencies.

**Recorded limitations:**
- Ignore rules do not remove already tracked files or establish secure storage. Configuration does not prove Dependabot ran or that updates were reviewed or applied.
- Unresolved control applicability: repo-14199e9db5e1, github-dependabot. Target relationships not established by discovery.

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
| Q8 (ev-83b06626c36f0195d3e8ab2ba6566353) | high / deployment and business | R1 | Operations / incident response; business owner as needed |
| Q9 (ev-d9338a6ad6e459fd8ffd7dd70e2117a1) | high / deployment and business | R2 | Operations / incident response; business owner as needed |
| Q10 (ev-9cf0751874d27fa6984f2bca1b9a3e4d) | high / deployment and business | R3 | Operations / incident response; business owner as needed |
| Q11 (ev-9266ab2475b537d2eb471737ce46ce78) | high / deployment and business | R4 | Privacy / security; business owner as needed |
| Q12 (ev-2b4d2b196a54727632e6a49e0ebc943a) | high / deployment and business | R5 | Agent engineering / security; business owner as needed |
| Q13 (ev-1fdf4b20c2bd87a9a6280ac77d78d497) | high / deployment and business | R6 | Workflow owner / engineering; business owner as needed |
| Q14 (ev-68fa47ec675a3a5d5442c287c0025c64) | high / deployment and business | R7 | Agent engineering / security; business owner as needed |
| Q15 (ev-ccb52115384aa73d53f780e916ba84cb) | high / deployment and business | R8 | Security / operations; business owner as needed |
| Q16 (ev-aa1e41457187ea7fa72bc0987db7422e) | high / deployment and business | R9 | System owner / product engineering; business owner as needed |
| Q17 (ev-c8981f58c05eb81199e22dea62d59a34) | normal / deployment and business | R10 | Security / IAM; business owner as needed |
| Q18 (ev-e31ad6b22d6b3507ff01b2ac4f36d5a5) | normal / deployment and business | R11 | Operations / workflow owner; business owner as needed |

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
- Only supplied numbered excerpts were examined; the source identity is repo-14199e9db5e1, and no full repository or file content hashes were supplied.
- No runtime execution, test results, production configuration, active schedule, actual provider grants, human review, delivery or event creation was evidenced.
- The approved business mandate, volumes, impacts, deployment boundaries and recovery arrangements remain unverified; review priority indicates follow-up priority, not risk severity.
- Selected source-anchored risk scenarios only. Unmapped criteria were not assessed; mapped criteria are relevance links, not conclusions.

## Evaluation evidence consistency

Recognized 0 stored reports and 0 comparisons; 0 discrepancies. No discrepancy does not establish evidence integrity.
- Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.
- Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established.

Detailed source anchors, confidence rationales, criterion links, stable IDs and structured relationships are preserved in the matching assessment JSON. Full questions are in the information request.
