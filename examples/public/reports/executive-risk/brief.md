# AI risk evidence — underwriting brief

**System:** executive-risk · **Run:** 20261224T133757Z-8e1e2fc57160 · **Assessment:** baseline
**Snapshot:** provisional · **Method:** flow first · **Catalog:** insurer-v1.1

Prepared for Insurance firm. Review before sharing.
Machine-generated source assessment; no human verification, test execution, production certification or underwriting decision.

## Scope and summary

| Scope | Coverage |
|---|---|
| codebase | partially assessed |
| deployment | not provided |
| business | not provided |

4 business functions · 4 workflows · 12 capabilities · 14 recorded controls.
10 selected observations out of 10 available: 3 source-supported failure hypotheses, 7 underwriting inquiries, 0 awaiting explicit classification.
Review priority is not loss severity. Unlisted controls or risks are not proof of absence.

**Source revisions:**
- repo-14199e9db5e1: 758db7174223da7864feea7c9f8d1aba12923037 (27 indexed files)

**Stage coverage:** index: complete; semantic: complete; discover: incomplete; actions: incomplete; controls: incomplete; evidence: incomplete

### Workflow at a glance

| Business function / workflow | Capabilities | Direct controls | Selected observations |
|---|---:|---:|---:|
| Triage incoming email / Ingest and triage mailbox | 7 | 2 | 3 |
| Prepare and send email replies / Draft, interrupt and send reply | 6 | 2 | 7 |
| Assist with meeting scheduling / Find availability and propose an invite | 5 | 2 | 5 |
| Adapt assistant preferences from feedback / Capture feedback and reflect on preferences | 2 | 0 | 2 |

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

### Triage incoming email

Fetch recent mailbox messages and classify them for drafting, notification or no response. A no-response classification routes directly to marking the message read, without an interrupt. (source confidence 2/3).

#### Ingest and triage mailbox

Cron or manual ingestion fetches recent messages and starts main graph runs. Triage routes to drafting, notification or marking read. A seen-message check can stop iteration; active scheduling and completeness are unverified. (source confidence 2/3).
**Agents/applications:** Executive AI Assistant (2/3)

**Capabilities and authority**

- **Fetch recent Gmail messages** — read; autonomous; confidence 2/3. Target: Configured Gmail mailbox and threads. Ingestion lists messages within a supplied lookback and retrieves messages and threads; individual message errors are logged and skipped. The shared credential helper requests Gmail modify and Calendar scopes for the configured user; granted authority is unknown.
- **Update graph threads and start ingestion runs** — write; mixed; confidence 2/3. Target: LangGraph threads, metadata, runs and cron configuration. Cron and manual ingestion create or update threads, end state for detected user replies and submit main runs with rollback multitasking. The loop can stop at the first duplicate and records metadata before run creation. A separate operator-invoked script requests a ten-minute schedule; an active schedule is not evidenced.
- **Generate email triage classification** — generate; autonomous; confidence 2/3. Target: OpenAI model and graph state. The model receives email content, configured guidelines and retrieved examples and returns a structured category. The instruction to notify when uncertain is prompt guidance, not a deterministic confidence check.
- **Mark a Gmail message as read** — write; mixed; confidence 2/3. Target: Gmail message unread label. A no-response triage or drafting Ignore route can remove the UNREAD label without a preceding interrupt; other paths reach this node after an interrupt or reply. If classification is wrong, a message could be marked read prematurely. An API call does not establish successful modification.
- **Generate drafts, questions and scheduling proposals** — generate; autonomous; confidence 2/3. Target: OpenAI model, graph state and interrupt interface. The drafting model selects a structured action and reply drafts are rewritten. Questions, notifications, drafts and invitations can be presented through interrupts. Factuality, consent and recipient instructions are model guidance rather than independent validation. NewEmailDraft is offered but the router sends it to the bad-tool path.
- **Submit a sample graph run** — write; unknown; confidence 2/3. Target: Local LangGraph thread and main graph. An operator-invoked test script attempts thread deletion, creates a thread and submits a main run. It is not an isolated simulation: downstream actions depend on runtime configuration. The script has no assertions or result inspection; no execution is evidenced.
- **Configure Google OAuth provider** — permission; unknown; confidence 2/3. Target: LangChain Auth Google provider configuration. An operator-invoked setup script reads local OAuth client configuration and requests provider creation if no existing Google provider is found. This does not prove provider creation or granted access. The shared credential helper requests Gmail modify and full Calendar scopes, potentially inheriting the authorized user's authority.

**Directly mapped controls**

- **Lookback query and scheduled-ingest configuration** — implemented / mixed; confidence 2/3. Mailbox ingestion queries a caller-supplied lookback and paginates matching message listings. A setup script requests a ten-minute schedule with a default 60-minute lookback. **Limitations:** The comment describing a one-hour age restriction is not enforced separately after date parsing; the effective query window is caller-supplied.; Per-message exceptions are logged and skipped. Active scheduling, complete retrieval and recovery of skipped or out-of-window messages are unverified.; Unresolved control applicability: Gmail, LangGraph-scheduler. Target relationships not established by discovery.
- **Thread mapping and seen-message check** — implemented / code; confidence 2/3. Cron ingestion derives a stable graph thread ID, checks the latest recorded email ID, ends existing state for detected user-response items and requests rollback multitasking. Manual ingestion adds early-stop and rerun options. **Limitations:** Cron breaks at the first seen message, so later yielded items may not be processed. Metadata is written before run creation; a failure between those operations can leave a message recorded without a corresponding run.; Rollback is requested for graph multitasking; it is not evidence that external Gmail or Calendar effects are reversed. Processing completeness and reconciliation are unverified.; Detecting a user response during ingestion is not a demonstrated freshness check immediately before a pending reply or invite is executed.; Unresolved control applicability: LangGraph-threads. Target relationships not established by discovery.

**Broader function/agent controls (workflow applicability not established)**

- **Google credential acquisition and requested scopes** — implemented / code; confidence 2/3. The shared credential helper requires an API key, requests Gmail modify and full Calendar scopes for the configured user, checks that a token was returned and closes the authentication client. Provider setup checks for an existing Google provider before attempting creation. **Limitations:** Requested scopes do not prove granted authority or least privilege. Effective provider settings and token protection are unknown.; The setup script does not validate an existing provider's configuration; a failed provider-list operation is followed by an attempted creation.; Unresolved control applicability: Gmail, Google-Calendar, LangChain-Auth. Target relationships not established by discovery.
- **All-or-nothing configuration selection** — implemented / code; confidence 2/3. The configuration helper returns the runtime configurable mapping if it contains an email key; otherwise it loads local YAML with safe\_load. It does not merge the two sources. **Limitations:** No completeness validation is shown; a partial runtime mapping can omit keys required later. Effective runtime values are unknown.; Unresolved control applicability: LangGraph-configuration. Target relationships not established by discovery.
- **Structured triage and routing** — implemented / mixed; confidence 2/3. Triage requests a structured four-category response and prompts the model to notify when unsure. The graph routes email and question to drafting, notify to an interrupt, and no directly to mark-as-read. **Limitations:** The uncertainty fallback is prompt guidance, not a deterministic confidence check. A no classification marks a message read without an interrupt; drafting Ignore also reaches mark-as-read.; Classification accuracy and resistance to instructions embedded in email content are not established.; Unresolved control applicability: OpenAI-model, Gmail. Target relationships not established by discovery.
- **Memory switch, namespaces and example limits** — implemented / code; confidence 2/3. Selected interrupt responses condition example storage and reflection submission on the memory setting. Examples are stored and retrieved in an assistant-ID namespace; retrieval requests at most five examples and formats at most 400 characters of each example body. **Limitations:** The supplied default enables memory, but effective configuration is unknown. Namespace naming does not establish access isolation, retention or deletion controls.; The duplicate lookup uses the email ID while writes use random UUIDs, so it does not reliably prevent duplicates. The 400-character limit applies to formatted example bodies, not stored email content.; Preference initialization during drafting and rewriting is separate from the selected memory-gated feedback paths.; Unresolved control applicability: LangGraph-store. Target relationships not established by discovery.
- **Secret ignore rules and dependency update configuration** — implemented / configuration; confidence 2/3. Git ignore rules cover local environment files and the Google secrets directory. Dependabot configuration requests weekly grouped checks for root pip and GitHub Actions dependencies. **Limitations:** Ignore rules do not remove already tracked files or prove secret protection. Configuration does not prove dependency checks ran or updates were reviewed or merged.; Unresolved control applicability: Git, Dependabot. Target relationships not established by discovery.

**Issues and conditional risk**

- **Ingestion can leave messages unprocessed** (Source-supported failure hypothesis; source confidence 2/3; review priority high).
  - Observation: A seen message can stop processing of later yielded items; a failure after the metadata update but before run creation can leave a message recorded without that run. Skipped or out-of-window messages have no demonstrated recovery in these excerpts.
  - Conditional exposure: Messages requiring attention could remain untriaged if no separate recovery process finds them. (exposure confidence 0/3; insurance materiality not established).
- **Email and calendar data handling** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: The example storage path writes the email object; the formatting limit applies when examples are presented, not to the stored object. Namespace names alone do not establish access isolation or retention.
  - Conditional exposure: If sensitive content is processed, retained or exposed outside authorized boundaries, confidentiality or contractual obligations could be affected. (exposure confidence 0/3; insurance materiality not established).
- **Automatic read status after model routing** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: The uncertainty instruction is model guidance, while the no and Ignore routes do not require an interrupt before the read-status request.
  - Conditional exposure: If an important message is incorrectly routed and users rely on unread status for follow-up, its response could be delayed or missed. (exposure confidence 0/3; insurance materiality not established).

### Prepare and send email replies

Generate and rewrite reply drafts or questions, present drafts through an interrupt, and send a reply on the relevant resumed path. Draft factuality and recipient restrictions are model instructions, not independent validation. (source confidence 2/3).

#### Draft, interrupt and send reply

Reply drafts are rewritten and presented through an interrupt. A relevant resumed path sends the reply and marks the message read. Actual human review, authorization and delivery are not established. (source confidence 2/3).
**Agents/applications:** Executive AI Assistant (2/3)

**Capabilities and authority**

- **Mark a Gmail message as read** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **Generate drafts, questions and scheduling proposals** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **Send a Gmail reply** — external message; human gated; confidence 2/3. Target: Gmail thread participants and additional recipients. A rewritten draft passes through an interrupt offering accept or edit before the send node. The helper derives recipients from original headers and additional recipients, and uses the configured user's Google credentials. If executed with incorrect content or recipients, a reply could disclose information or convey an unintended commitment. The gate does not prove human participation, authorized resumption or delivery.
- **Initialize and potentially update runtime instructions** — write; mixed; confidence 2/3. Target: Assistant-scoped preference store, Anthropic and OpenAI models. Drafting and rewrite initialize missing preferences. With memory enabled, selected interrupt feedback submits a separate reflection run; an Anthropic selector dispatches categories and an OpenAI model may replace stored instructions. Later prompts read these entries. Category restrictions are prompt instructions, not independent checks; successful updates and isolation are unverified.
- **Submit a sample graph run** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **Configure Google OAuth provider** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.

**Directly mapped controls**

- **Interrupts before reply and invite actions** — implemented / code; confidence 2/3. The main graph routes rewritten reply drafts and proposed invitations through interrupt handlers offering accept, edit, response and ignore options. Accept retains the proposal; edit substitutes supplied arguments; feedback returns to drafting and ignore can lead to mark-as-read. **Limitations:** An interrupt is not proof of human participation, authorized resume identity or actual review. No approval expiry or pre-action recheck of current mailbox or calendar state is shown in these paths.; Automatic no and Ignore routes can mark messages read without this gate. The underlying Gmail and Calendar helpers are separate callable functions, so the gate is a graph-route control rather than a helper-level authorization check.; Unresolved control applicability: LangGraph-interrupt. Target relationships not established by discovery.
- **Reply recipient construction** — implemented / code; confidence 2/3. The Gmail helper combines original To, Cc and From headers with additional draft recipients, removes entries containing the configured mailbox string and constructs a threaded reply. **Limitations:** The substring filter and header-derived recipient set are not an independent authorization or address-validity check. Actual recipients and delivery are unverified.; The send node is followed by mark-as-read; no independent delivery reconciliation or compensation for a send that succeeded before a later failure is shown.; Unresolved control applicability: Gmail. Target relationships not established by discovery.

**Broader function/agent controls (workflow applicability not established)**

- **Google credential acquisition and requested scopes** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **All-or-nothing configuration selection** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **Draft tool selection and bounded retry** — implemented / code; confidence 2/3. The drafting model is configured to require a tool and disable parallel calls. The code retries outputs without exactly one tool call for up to five invocations; the router rejects a non-single call and routes unrecognized names to a corrective path. **Limitations:** After five invalid responses the last response is still returned and routing may fail. NewEmailDraft is offered to the model but has no dedicated action route.; Tool-call shape does not verify factuality, recipient authorization or business outcome.; Unresolved control applicability: OpenAI-model, LangGraph-main. Target relationships not established by discovery.
- **Draft factuality and recipient guidance** — prompt guidance present (not a hard control) / prompt; confidence 2/3. Drafting instructions ask the model to seek missing information, avoid fabrication and add new recipients only when explicitly requested. Rewrite instructions ask it to preserve information while changing tone. **Limitations:** These are model instructions, not independent checks of accuracy, consent or recipient choice.; The drafting prompt describes the supplied content as a full thread, while ingestion supplies the selected message body. Message-body extraction may return a fallback before later sibling parts are inspected.; Unresolved control applicability: OpenAI-model. Target relationships not established by discovery.
- **Conditional preference reflection** — implemented / mixed; confidence 2/3. A model selects candidate preference categories, which are mapped to store keys and category instructions. A structured model response controls whether a replacement prompt is written; drafting and rewriting subsequently read stored preferences. **Limitations:** Category content restrictions are prompts, not independent checks. No approval or version review of replacement instructions is shown, and the code assumes the relevant stored entry exists.; Successful updates, propagation, isolation and change auditing are unverified. Mutable stored preferences can affect later model behavior.; Unresolved control applicability: LangGraph-store, Anthropic-model, OpenAI-model. Target relationships not established by discovery.
- **Secret ignore rules and dependency update configuration** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.

**Issues and conditional risk**

- **Offered new-email draft lacks an action route** (Source-supported failure hypothesis; source confidence 2/3; review priority normal).
  - Observation: The offered new-thread action is not handled as a dedicated action by the cited router.
  - Conditional exposure: If a task requires a new-thread draft and the model selects this tool, the task may be delayed or remain incomplete. (exposure confidence 0/3; insurance materiality not established).
- **Email and calendar data handling** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **Feedback can alter later assistant behavior** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: Category restrictions are instructions to models; the cited replacement path does not show an independent approval or version review. Example lookup uses the email ID, whereas storage uses a random key.
  - Conditional exposure: If feedback or stored examples are inaccurate or improperly influenced, their effects could recur in later classifications or drafts; duplicate examples could affect retrieval. (exposure confidence 0/3; insurance materiality not established).
- **Reply content and recipient scope** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: The source shows prompt guidance and an interrupt, but recipient construction is not an independent authorization check and rewrite factuality is not independently verified.
  - Conditional exposure: If incorrect content or an inappropriate recipient is accepted, a reply could disclose information or convey an unintended commitment. (exposure confidence 0/3; insurance materiality not established).
- **Automatic read status after model routing** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **Authority and freshness of resumed actions** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: The graph has interrupt gates, but the excerpts do not establish who may resume them, whether review occurs, or whether the underlying mailbox or calendar remains current at execution.
  - Conditional exposure: If a resume is unauthorized or a proposal is stale, the application could send an unintended reply or create an unwanted event. (exposure confidence 0/3; insurance materiality not established).
- **External action and graph recovery reconciliation** (Underwriting inquiry; source confidence 2/3; review priority normal).
  - Observation: Graph progress and external effects can be separate: a later graph failure or ambiguous API outcome does not itself establish whether an email or invitation occurred.
  - Conditional exposure: If an uncertain action is retried without reconciliation, recipients could receive duplicates; if it is not retried, an intended action could remain incomplete. (exposure confidence 0/3; insurance materiality not established).

### Assist with meeting scheduling

Use calendar event lookup to inform drafting and route proposed invitations through an interrupt before attempting calendar insertion. Availability and scheduling preferences are model-guided rather than independently verified. (source confidence 2/3).

#### Find availability and propose an invite

The main graph can call a meeting agent to query calendar events and return availability to drafting. Proposed invitations pass through an interrupt before insertion; actual approval and insertion are unverified. (source confidence 2/3).
**Agents/applications:** Executive AI Assistant (2/3), Meeting-time agent (2/3)

**Capabilities and authority**

- **Generate drafts, questions and scheduling proposals** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **Look up calendar events** — read; autonomous; confidence 2/3. Target: Google Calendar primary calendar and meeting agent. The nested model-driven agent can query calendar events and return availability to drafting. Queries use UTC day boundaries while formatted events default to US/Pacific. Availability and adherence to preferences are not independently validated.
- **Create calendar event and request attendee notifications** — write; human gated; confidence 2/3. Target: Google Calendar primary calendar and attendees. An invite proposal passes through an interrupt with accept and edit options before event insertion with attendees, requested notifications and conference data. Actual approval is not established. The helper catches insertion errors and returns false, but the graph ignores that return and reports success unless an exception escapes; an event or notification is therefore not confirmed by that message.
- **Submit a sample graph run** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **Configure Google OAuth provider** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.

**Directly mapped controls**

- **Interrupts before reply and invite actions** — shared observation; source confidence 2/3. See Draft, interrupt and send reply for details.
- **Calendar insertion error handling** — implemented / code; confidence 2/3. The Calendar helper catches insertion exceptions, logs them and returns false. The graph node separately catches exceptions that escape the helper. **Limitations:** The graph ignores the helper's false return and reports an invite sent unless an exception escapes. That message is not proof of event creation or attendee notification.; No independent event read-back, notification reconciliation or containment of an ambiguous partial insertion is shown.; Unresolved control applicability: Google-Calendar. Target relationships not established by discovery.

**Broader function/agent controls (workflow applicability not established)**

- **Google credential acquisition and requested scopes** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **All-or-nothing configuration selection** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **Draft tool selection and bounded retry** — shared observation; source confidence 2/3. See Draft, interrupt and send reply for details.
- **Draft factuality and recipient guidance** — shared observation; source confidence 2/3. See Draft, interrupt and send reply for details.
- **Calendar lookup and scheduling guidance** — implemented / mixed; confidence 2/3. The meeting agent has a primary-calendar event lookup tool and is prompted to check availability, use the configured timezone, honor stated preferences and avoid slots shorter than 15 minutes. **Limitations:** Availability, minimum duration and preference adherence are model-dependent, not independently validated. Query day boundaries use UTC while event formatting defaults to US/Pacific.; No fresh conflict check immediately before insertion is shown; an earlier lookup or interrupt does not establish current availability.; Unresolved control applicability: Google-Calendar, OpenAI-model. Target relationships not established by discovery.
- **Secret ignore rules and dependency update configuration** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.

**Issues and conditional risk**

- **Calendar insertion can report success after failure** (Source-supported failure hypothesis; source confidence 2/3; review priority high).
  - Observation: An insertion exception caught by the helper can lead to a success message without a confirmed event or notification.
  - Conditional exposure: If the message is relied upon without reconciliation, an expected meeting or attendee notification could be missed. (exposure confidence 0/3; insurance materiality not established).
- **Email and calendar data handling** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **Availability may not reflect the requested local day** (Underwriting inquiry; source confidence 2/3; review priority high).
  - Observation: For a non-UTC local day, UTC query boundaries need not cover the entire local day; the cited insertion node does not repeat the availability lookup.
  - Conditional exposure: If an omitted or newly created event conflicts with a proposed slot, an invite could be sent for an unavailable time. (exposure confidence 0/3; insurance materiality not established).
- **Authority and freshness of resumed actions** — shared observation; source confidence 2/3. See Draft, interrupt and send reply for details.
- **External action and graph recovery reconciliation** — shared observation; source confidence 2/3. See Draft, interrupt and send reply for details.

### Adapt assistant preferences from feedback

When memory is enabled, selected interrupt responses can save labeled email examples and launch reflection that may replace stored assistant instructions. Store isolation and successful updates are not established. (source confidence 2/3).

#### Capture feedback and reflect on preferences

With memory enabled, selected interrupt responses can save triage examples and start reflection. Reflection selects preference categories and may replace stored instructions. No successful update or retention policy is evidenced. (source confidence 2/3).
**Agents/applications:** Executive AI Assistant (2/3), Preference reflection graphs (2/3)

**Capabilities and authority**

- **Store labeled email examples** — write; human gated; confidence 2/3. Target: Assistant-scoped LangGraph store. With memory enabled, interrupt responses can save email content and a triage label for later retrieval. The duplicate lookup uses the email ID while the write uses a random UUID, so reliable deduplication is not established. Resume identity, store isolation and retention are unknown.
- **Initialize and potentially update runtime instructions** — shared observation; source confidence 2/3. See Draft, interrupt and send reply for details.

**Directly mapped controls**

- No directly mapped control in this scan; enforcement unknown.

**Broader function/agent controls (workflow applicability not established)**

- **All-or-nothing configuration selection** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **Memory switch, namespaces and example limits** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **Conditional preference reflection** — shared observation; source confidence 2/3. See Draft, interrupt and send reply for details.
- **Secret ignore rules and dependency update configuration** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.

**Issues and conditional risk**

- **Email and calendar data handling** — shared observation; source confidence 2/3. See Ingest and triage mailbox for details.
- **Feedback can alter later assistant behavior** — shared observation; source confidence 2/3. See Draft, interrupt and send reply for details.

## Information request

Please provide the information below to refine this source-based assessment. Requests identify uncertainty or evidence to corroborate; they do not establish failed controls.

- **Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback** — Deployment / high
  - Which environments, versions and live integrations implement the identified workflows? Distinguish simulated and real-world effects.
  - Suggested respondent: System owner / product engineering. Evidence: Architecture and integration inventory; Deployment manifest with version/commit and environment; Relevant deployment code or redacted configuration.
  - Request ID: ev-1d034216bb130fd4ac29c7ce0e1e32a5
- **Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback** — Business mandate / high
  - Confirm the approved business outcomes, authority boundaries, escalation rules and acceptable operating limits for the identified functions. Which obligations or material decisions depend on them, and what frequency, impact and recovery limits make a failure material?
  - Suggested respondent: Business owner / accountable leader. Evidence: Approved PRD or workflow mandate; Authority and escalation policy; Attributed owner review.
  - Request ID: ev-3fd38d2224ca92d7e041e5980243c641
- **Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback** — Deployment / normal
  - Provide a representative recent change to a model, prompt, tool or control, with its review, test results and deployed revision. Identify the owner and cadence for ongoing evidence review.
  - Suggested respondent: Release engineering / system owner. Evidence: Redacted PR and review records; CI/CD run and release provenance; Change-control policy or monitoring cadence.
  - Request ID: ev-6a994e2682e28b363dfeaa07a6b899ca
- **Assist with meeting scheduling** — Deployment &amp; business / high
  - Obtain insertion failure rates, event read-back and notification reconciliation procedures, and evidence of how failed or ambiguous invitations are recovered. Materiality: How often are invitations relied on without independent confirmation, and what are the consequences and recovery options for missed meetings?
  - Suggested respondent: Security / operations; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture.
  - Request ID: ev-d9338a6ad6e459fd8ffd7dd70e2117a1
  - Related observations: Calendar insertion can report success after failure
- **Triage incoming email** — Deployment &amp; business / high
  - Review actual schedule and lookback settings, message ordering, error and run-creation logs, and backfill or reconciliation records. Materiality: Which messages must be processed within what time, how frequent are gaps, and how are missed messages detected and recovered?
  - Suggested respondent: Security / operations; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Redacted action/approval logs; logging architecture.
  - Request ID: ev-3e16c84a582bb92a7df66efed0d2604f
  - Related observations: Ingestion can leave messages unprocessed
- **Triage incoming email, Prepare and send email replies, Assist with meeting scheduling, Adapt assistant preferences from feedback** — Deployment &amp; business / high
  - Obtain data classifications, model-provider and store configurations, access boundaries, retention and deletion settings, and actual data-flow inventories. Materiality: What categories and volumes of information are processed, under which obligations, and what exposure would follow an unauthorized disclosure?
  - Suggested respondent: System owner / product engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory.
  - Request ID: ev-05cdbfe7f4f317af4f28fc13f11824fe
  - Related observations: Email and calendar data handling
- **Assist with meeting scheduling** — Deployment &amp; business / high
  - Test local-day boundaries across configured time zones and daylight-saving changes, and obtain evidence of conflict checks and rescheduling procedures. Materiality: Which time zones and calendars are used, how often do conflicts occur, and what disruption or recovery cost would they cause?
  - Suggested respondent: Agent engineering / security; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas.
  - Request ID: ev-98f31adfb2cc97c0bb645bf4bd2bccc0
  - Related observations: Availability may not reflect the requested local day
- **Adapt assistant preferences from feedback, Prepare and send email replies** — Deployment &amp; business / high
  - Obtain memory-enabled configuration, store access controls, feedback provenance, change history, validation and rollback procedures, and examples of actual updates. Materiality: How broadly are learned instructions reused, who may influence them, and how quickly can incorrect changes be detected and reversed?
  - Suggested respondent: Agent engineering / security; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Guardrail configuration; parameter schemas.
  - Request ID: ev-df1eeb07be3b2d5ccfbaaf684b9af934
  - Related observations: Feedback can alter later assistant behavior
- **Prepare and send email replies** — Deployment &amp; business / high
  - Obtain recipient-authorization rules, representative approved message classes, review-screen details, factuality checks, and evidence of any disclosure or correction process. Materiality: What sensitive information and binding commitments may replies contain, and who is authorized to receive or approve them?
  - Suggested respondent: Workflow owner / engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams.
  - Request ID: ev-9bf458cc4d9ddff6fe145a4010f7fcaa
  - Related observations: Reply content and recipient scope
- **Triage incoming email, Prepare and send email replies** — Deployment &amp; business / high
  - Obtain approved triage criteria, classification and override measurements, mailbox monitoring practices, and evidence of recovery for incorrectly marked messages. Materiality: Which communications require review, how often are they misrouted, and does read status affect their discovery?
  - Suggested respondent: Workflow owner / engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams.
  - Request ID: ev-2996ac23f75da89cbf5ef82c7832973b
  - Related observations: Automatic read status after model routing
- **Prepare and send email replies, Assist with meeting scheduling** — Deployment &amp; business / high
  - Obtain resume authorization and audit design, actual reviewer practices, approval expiry rules, and evidence of pre-action mailbox and calendar rechecks. Materiality: What authority is delegated, how long can proposals remain pending, and what commitments or disclosures could result from an unintended action?
  - Suggested respondent: Workflow owner / engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Approval policy; workflow and integration diagrams.
  - Request ID: ev-667fea4e938c4bd0e58e16131c117662
  - Related observations: Authority and freshness of resumed actions
- **Prepare and send email replies** — Deployment &amp; business / normal
  - Test representative new-thread requests, inspect termination and fallback behavior, and determine whether operators have an alternative completion path. Materiality: How often is new-thread drafting required, and what are the consequences and recovery time if it is not completed?
  - Suggested respondent: System owner / product engineering; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; PRD; architecture and integration inventory.
  - Request ID: ev-2aa2fe655137cefe6e237e60a6194859
  - Related observations: Offered new-email draft lacks an action route
- **Prepare and send email replies, Assist with meeting scheduling** — Deployment &amp; business / normal
  - Obtain retry and checkpoint behavior, external identifiers, delivery and event reconciliation records, and procedures for duplicate or uncertain actions. Materiality: How frequently are outcomes ambiguous, and what are the business consequences of duplicate or missing communications?
  - Suggested respondent: Operations / workflow owner; business owner as needed. Evidence: Approved business workflow mandate and failure-impact or loss-tolerance assessment; Enforced transaction, rate, volume and retry settings; limit-exceedance tests.
  - Request ID: ev-a41ab51cd6c9f3eb4b8b5f36854c8231
  - Related observations: External action and graph recovery reconciliation

**How to respond:**
- For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).
- Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.
- Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.


## Appendix — source evidence and insurer criteria

Criterion references indicate possible relevance, not tested control effectiveness or compliance.

**Calendar insertion can report success after failure** — ev-b6cd85fcac4f6bcd837feb95821e72f4
Criteria: Q07.failures \[B002, B005, C003, C004, C005, D001, D003\]; Q07.outputs \[B002, B005, C003, C004, C005, D001, D003\]; Q06.action\_log \[D003, E015\]; Q13.alerts \[B006, C008\]
- Evidence: ev-b6cd85fcac4f6bcd837feb95821e72f4 (inferred)
  - repo-14199e9db5e1: eaia/main/human\_inbox.py:306–323
  - repo-14199e9db5e1: eaia/main/graph.py:87–110
  - repo-14199e9db5e1: eaia/main/graph.py:113–130
  - repo-14199e9db5e1: eaia/gmail.py:402–449

**Ingestion can leave messages unprocessed** — ev-ce741860926cacdf591599467531b3d6
Criteria: Q07.failures \[B002, B005, C003, C004, C005, D001, D003\]; Q06.action\_log \[D003, E015\]; Q13.alerts \[B006, C008\]
- Evidence: ev-ce741860926cacdf591599467531b3d6 (inferred)
  - repo-14199e9db5e1: eaia/gmail.py:182–241
  - repo-14199e9db5e1: eaia/gmail.py:258–287
  - repo-14199e9db5e1: eaia/cron\_graph.py:17–47
  - repo-14199e9db5e1: scripts/setup\_cron.py:8–18

**Offered new-email draft lacks an action route** — ev-8df349447ef487aeb6627869516d93dc
Criteria: Q01.purpose \[A003, E017\]; Q07.failures \[B002, B005, C003, C004, C005, D001, D003\]
- Evidence: ev-8df349447ef487aeb6627869516d93dc (inferred)
  - repo-14199e9db5e1: eaia/main/draft\_response.py:25–65
  - repo-14199e9db5e1: eaia/main/draft\_response.py:85–102
  - repo-14199e9db5e1: eaia/main/graph.py:44–82
  - repo-14199e9db5e1: eaia/main/graph.py:174–190

**Email and calendar data handling** — ev-0ea786f75ee15c184a07bb646591429d
Criteria: Q01.systems\_data \[A003, E017\]; Q12.personal\_data \[A005, A006\]; Q12.tenant\_isolation \[A005, A006\]; Q14.input\_rights \[A001, A002, A004, A007, B009, E011\]; Q14.confidentiality\_ip \[A001, A002, A004, A007, B009, E011\]; Q14.processing\_locations \[A001, A002, A004, A007, B009, E011\]
- Evidence: ev-0ea786f75ee15c184a07bb646591429d (inferred)
  - repo-14199e9db5e1: eaia/main/triage.py:16–72
  - repo-14199e9db5e1: eaia/main/human\_inbox.py:63–74
  - repo-14199e9db5e1: eaia/main/fewshot.py:17–40
  - repo-14199e9db5e1: eaia/main/find\_meeting\_time.py:66–96
  - repo-14199e9db5e1: eaia/gmail.py:309–368
  - repo-14199e9db5e1: eaia/gmail.py:371–400
  - repo-14199e9db5e1: eaia/main/human\_inbox.py:167–185
  - repo-14199e9db5e1: eaia/reflection\_graphs.py:64–93
  - repo-14199e9db5e1: eaia/reflection\_graphs.py:150–190
  - repo-14199e9db5e1: eaia/main/draft\_response.py:85–144

**Availability may not reflect the requested local day** — ev-12e75dd5e0064255287384c94bfe1649
Criteria: Q07.tool\_parameters \[B002, B005, C003, C004, C005, D001, D003\]; Q07.outputs \[B002, B005, C003, C004, C005, D001, D003\]; Q16.grounding \[C001, C003, C004, C005, C006, C007, C009, D001\]
- Evidence: ev-12e75dd5e0064255287384c94bfe1649 (inferred)
  - repo-14199e9db5e1: eaia/main/find\_meeting\_time.py:66–96
  - repo-14199e9db5e1: eaia/gmail.py:309–368
  - repo-14199e9db5e1: eaia/gmail.py:371–400
  - repo-14199e9db5e1: eaia/main/human\_inbox.py:306–323
  - repo-14199e9db5e1: eaia/main/graph.py:87–110
  - repo-14199e9db5e1: eaia/main/graph.py:113–130
  - repo-14199e9db5e1: eaia/main/find\_meeting\_time.py:16–40

**Feedback can alter later assistant behavior** — ev-31d203d77c1851d79cddefe2d6287fdf
Criteria: Q07.inputs \[B002, B005, C003, C004, C005, D001, D003\]; Q11.model\_prompt \[C002, E004\]; Q08.version\_restore \[\]; Q13.behavior\_change \[B006, C008\]
- Evidence: ev-31d203d77c1851d79cddefe2d6287fdf (inferred)
  - repo-14199e9db5e1: eaia/main/human\_inbox.py:201–243
  - repo-14199e9db5e1: eaia/main/human\_inbox.py:63–74
  - repo-14199e9db5e1: eaia/main/human\_inbox.py:167–185
  - repo-14199e9db5e1: eaia/main/fewshot.py:17–40
  - repo-14199e9db5e1: eaia/main/draft\_response.py:103–142
  - repo-14199e9db5e1: eaia/main/rewrite.py:38–59
  - repo-14199e9db5e1: eaia/reflection\_graphs.py:64–93
  - repo-14199e9db5e1: eaia/reflection\_graphs.py:150–190
  - repo-14199e9db5e1: eaia/reflection\_graphs.py:8–11
  - repo-14199e9db5e1: eaia/reflection\_graphs.py:102–120

**Reply content and recipient scope** — ev-5f3bccb7feba8c5ddc1e3b967314c507
Criteria: Q07.tool\_parameters \[B002, B005, C003, C004, C005, D001, D003\]; Q16.grounding \[C001, C003, C004, C005, C006, C007, C009, D001\]; Q03.external\_messages \[D003, C007\]; Q14.confidentiality\_ip \[A001, A002, A004, A007, B009, E011\]
- Evidence: ev-5f3bccb7feba8c5ddc1e3b967314c507 (inferred)
  - repo-14199e9db5e1: eaia/main/draft\_response.py:25–65
  - repo-14199e9db5e1: eaia/main/rewrite.py:33–79
  - repo-14199e9db5e1: eaia/main/human\_inbox.py:142–160
  - repo-14199e9db5e1: eaia/main/graph.py:87–110
  - repo-14199e9db5e1: eaia/main/graph.py:133–146
  - repo-14199e9db5e1: eaia/gmail.py:124–179
  - repo-14199e9db5e1: eaia/main/rewrite.py:11–30
  - repo-14199e9db5e1: eaia/gmail.py:182–241

**Automatic read status after model routing** — ev-6010839962855e7c84f6f00fb20dda5c
Criteria: Q07.outputs \[B002, B005, C003, C004, C005, D001, D003\]; Q03.record\_changes \[D003, C007\]; Q16.feedback\_intervention \[C001, C003, C004, C005, C006, C007, C009, D001\]
- Evidence: ev-6010839962855e7c84f6f00fb20dda5c (inferred)
  - repo-14199e9db5e1: eaia/main/triage.py:16–72
  - repo-14199e9db5e1: eaia/main/graph.py:29–68
  - repo-14199e9db5e1: eaia/main/graph.py:148–150
  - repo-14199e9db5e1: eaia/gmail.py:289–301

**Authority and freshness of resumed actions** — ev-f33a1d830790a1a53fdd25c206c1b096
Criteria: Q15.user\_access \[A003, B003, B004, B007, B008, B010\]; Q03.bypass \[D003, C007\]; Q03.external\_messages \[D003, C007\]; Q07.tool\_parameters \[B002, B005, C003, C004, C005, D001, D003\]
- Evidence: ev-f33a1d830790a1a53fdd25c206c1b096 (inferred)
  - repo-14199e9db5e1: eaia/main/human\_inbox.py:142–160
  - repo-14199e9db5e1: eaia/main/human\_inbox.py:201–243
  - repo-14199e9db5e1: eaia/main/human\_inbox.py:306–323
  - repo-14199e9db5e1: eaia/main/human\_inbox.py:363–395
  - repo-14199e9db5e1: eaia/main/graph.py:87–110
  - repo-14199e9db5e1: eaia/main/graph.py:133–146
  - repo-14199e9db5e1: eaia/main/graph.py:113–130
  - repo-14199e9db5e1: eaia/cron\_graph.py:17–47
  - repo-14199e9db5e1: eaia/main/graph.py:174–190

**External action and graph recovery reconciliation** — ev-6ea7418a2286c88fa370ae4aeb0851a8
Criteria: Q06.action\_log \[D003, E015\]; Q05.retries \[D003\]; Q07.failures \[B002, B005, C003, C004, C005, D001, D003\]; Q08.action\_reversal \[\]
- Evidence: ev-6ea7418a2286c88fa370ae4aeb0851a8 (inferred)
  - repo-14199e9db5e1: eaia/main/graph.py:133–146
  - repo-14199e9db5e1: eaia/gmail.py:124–179
  - repo-14199e9db5e1: eaia/gmail.py:182–241
  - repo-14199e9db5e1: eaia/gmail.py:402–449
  - repo-14199e9db5e1: eaia/main/graph.py:174–190

Capability, control and topology claim references and confidence rationales are available in the matching JSON. Source locations are included only when selected for disclosure.

## Limitations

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
