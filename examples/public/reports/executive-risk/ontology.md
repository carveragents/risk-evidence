# executive-risk ontology

Version 1 · draft at scan time · 53 concepts · 80 relationships

Arrows show containment from domain to business function to workflow. A standalone node has no direct parent shown here.

```mermaid
flowchart TD
    n0["Domain · Executive correspondence and scheduling"]
    n1["Business Function · Correspondence assistance"]
    n2["Business Function · Meeting coordination"]
    n3["Workflow · Email handling"]
    n4["Workflow · Feedback reflection"]
    n5["Workflow · Mailbox ingestion"]
    n0 --> n1
    n0 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n2 --> n3
```

Source commit 758db7174223da7864feea7c9f8d1aba12923037 · [Full evidence and identifiers](ontology.json) · [Schema](ontology.schema.json)

## Review questions

### Ambiguities (8)

- The mailbox user is the intended recipient of interrupt requests, but the supplied code does not establish who can actually resume a run or whether that person is authenticated.
- An accept or edit response can route a proposed reply or invitation toward execution; it is not evidence that a person approved a particular action.
- Prompt instructions about recipient selection, factuality, availability and preference categories are guidance, not independently demonstrated validation.
- The calendar lookup uses UTC day boundaries and defaults event formatting to US/Pacific; invitation creation defaults to PST. Alignment with the effective user timezone is unresolved.
- The example lookup uses an email ID while new examples are stored under random identifiers, so duplicate prevention is uncertain.
- The mailbox user is the intended recipient of interrupt requests, but the code shown does not establish the identity of a person supplying a response.
- The meeting availability prompt describes scheduling, while the implementation returns model-generated availability to the drafting workflow; invitation creation is a separate path.
- The user-response marker is inferred from a sender-header substring match and does not independently authenticate the sender.

### Contradictions (5)

- repo-14199e9db5e1:eaia/main/draft\_response.py lines 89–96 offers NewEmailDraft, while repo-14199e9db5e1:eaia/main/graph.py lines 53–68 has no dedicated route for it and sends unrecognized tools to bad-tool handling. The draft\_new\_email concept is marked CONFLICTING.
- repo-14199e9db5e1:eaia/gmail.py lines 439–449 returns false when event insertion fails, but repo-14199e9db5e1:eaia/main/graph.py lines 113–128 reports success without checking that result. Invitation creation concepts are marked CONFLICTING.
- repo-14199e9db5e1:eaia/gmail.py lines 439-449 return false on a caught calendar insertion error, but repo-14199e9db5e1:eaia/main/graph.py lines 113-128 reports that the invitation was sent without checking that return value. The invitation creation capability and action remain conflicting.
- repo-14199e9db5e1:eaia/main/draft\_response.py lines 89-96 offers NewEmailDraft, but repo-14199e9db5e1:eaia/main/graph.py lines 57-68 has no dedicated branch for it and routes it to bad-tool handling. The new-email draft action remains conflicting.
- repo-14199e9db5e1:eaia/gmail.py lines 270-272 comments that only messages less than an hour old are processed, but the shown loop performs no separate one-hour check; the query uses the caller-supplied lookback at lines 195-200.

### Limitations (19)

- This first pass returns concepts and review notes only; relationships and unmapped reference IDs are deferred.
- The supplied scope is an isolated repository and semantic inventory. It does not establish an approved business mandate, actual deployment, effective configuration, API grants, successful external effects or human review.
- No repository code was executed. No test execution or test results were supplied; scripts described as tests are definitions, not proof of execution.
- The cron ingestion path breaks on a matching recent email, so completeness depends on message ordering. Thread metadata is updated before run creation.
- The fetcher logs and skips per-message exceptions. Invite insertion catches errors, and the graph's success message may not reflect the helper result.
- No independent evidence establishes model accuracy, recipient verification, resume authorization, data retention, store isolation or provider data-handling terms. Request configuration, access-control, operational and evaluation evidence for those questions.
- repo-14199e9db5e1:scripts/run\_single.py, configuration and setup material, dependency metadata and repository housekeeping were considered through the semantic inventory; not all were read directly. No claim of exhaustive endpoint or control coverage is made.
- Static source inspection only: no code was executed, no tests or operational outcomes were verified, and configured integrations or schedules do not establish deployment.
- The inventory has no action for receiving or submitting an interrupt response, so no mailbox-user PERFORMS edge was invented. Interrupts do not prove human review, authentication or authorization.
- The inventory has no action for ending processing after a detected mailbox-user response. repo-14199e9db5e1:eaia/cron\_graph.py lines 25-35 shows the marker can end existing thread state, but no event-to-action edge can be expressed using the fixed keys.
- The reflection selector calls Anthropic in repo-14199e9db5e1:eaia/reflection\_graphs.py lines 145-161, but the fixed inventory lacks a category-selection action. No unsupported direct action-to-integration edge was added.
- The meeting agent invokes OpenAI to generate availability, but the fixed inventory lacks an action for generating availability information. Calendar retrieval is linked only to its actual calendar and authentication boundaries.
- Drafting can propose an invitation, but the fixed inventory lacks a distinct action for generating that proposal. A request to insert an event is not evidence that an event was created.
- repo-14199e9db5e1:eaia/cron\_graph.py lines 37-39 breaks ingestion on a matching recent message; completeness depends on fetch ordering. The manual ingestion path has different early-stop and rerun options.
- repo-14199e9db5e1:eaia/main/human\_inbox.py lines 60-69 checks an example by email ID but writes under a random UUID; duplicate prevention is uncertain. Store retention and isolation are not established.
- repo-14199e9db5e1:eaia/gmail.py lines 333-340 queries UTC day boundaries, while lines 357-374 default event formatting to US/Pacific. Alignment with the effective configured timezone is not established.
- Prompt instructions and requested OAuth scopes are not proof of enforced factuality, recipient authorization, granted permissions or effective controls. Request effective configuration, access and data-handling evidence, operational records, and test results for those questions.
- No separate API routes, migrations or actual test results were established in the supplied catalog; dependency test metadata and the single-run script are not execution evidence.
- The supplied semantic index is bounded and may omit cross-file behavior; the unmapped sources were not all independently opened in this pass.

### Hierarchy Gaps (2)

- anthropic\_models — isolated integration
- mailbox\_user — isolated actor

Unmapped evidence references in the JSON file — 12.

## How the assessment uses these concepts

| Assessment node | Ontology concepts | Reason |
| --- | --- | --- |
| Triage incoming email | Email ingestion, Email triage | The cron graph starts processing for fetched mail, and the triage source classifies message content for routing. |
| Prepare and send email replies | Response composition, Mailbox updates | The drafting and graph sources show response composition and the separate threaded-send and mark-read paths. |
| Assist with meeting scheduling | Meeting coordination, Calendar availability assistance, Calendar invitation creation | The meeting agent uses calendar lookup to formulate availability, while the graph separately routes and attempts calendar invitations. |
| Adapt assistant preferences from feedback | Assistant preference memory | The inbox and reflection sources show example storage and conditional updates to stored instructions for later assistant behavior. |
| Executive AI Assistant | Executive AI Assistant application | The main and cron graph sources show the application coordinating ingestion and email-processing paths. |
| Main email assistant | Executive email assistant agent | The main graph coordinates triage, drafting and action selection, matching the proposed executive assistant agent within the application. |
| Meeting-time agent | Meeting availability agent | The meeting source creates a model-driven agent with a calendar-events tool and returns its result to drafting. |
| Preference reflection graphs | Unmatched | The reflection graphs select memory categories and conditionally update stored instructions; the proposed vocabulary has no corresponding reflection agent concept. |
| Ingest and triage mailbox | Mailbox ingestion, Email handling | The cron and main graph sources cover both mailbox ingestion and the subsequent triage and routing portions of email handling. |
| Draft, interrupt and send reply | Unmatched | The sources show a draft-to-interrupt-to-send workflow. The proposed email-handling concept covers triage and routing but does not describe this complete reply sequence. |
| Find availability and propose an invite | Unmatched | The sources show availability lookup and a separate invitation-interrupt and insertion path; no proposed workflow concept covers that scheduling sequence. |
| Capture feedback and reflect on preferences | Feedback reflection | The inbox source launches reflection from selected feedback and the reflection source selects and potentially updates instructions. The workflow also includes example storage, which is broader than the proposed reflection concept. |

## Domain

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Executive correspondence and scheduling | Email assistance and meeting coordination for a mailbox user. | inferred | README.md:1-3 |

## Business Function

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Correspondence assistance | Help a mailbox user sort and respond to correspondence. | implemented | eaia/main/graph.py:159-190 |
| Meeting coordination | Assist with identifying meeting availability and creating invitations. | implemented | eaia/main/graph.py:169-190, eaia/main/find\_meeting\_time.py:65-96 |

## Workflow

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Email handling | Triage an email and route it to drafting, notification or a mailbox action. | implemented | eaia/main/graph.py:159-190, eaia/main/graph.py:29-40 |
| Feedback reflection | Use feedback and agent trajectories to select and potentially update stored assistant instructions. | implemented | eaia/main/human\_inbox.py:164-189, eaia/reflection\_graphs.py:61-90 |
| Mailbox ingestion | Fetch recent messages, associate them with graph threads and start or end processing. | implemented | eaia/cron\_graph.py:17-46, scripts/run\_ingest.py:12-73 |

## Agent

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Executive email assistant agent | Software participant that classifies email and selects drafting or scheduling actions. | implemented | eaia/main/triage.py:46-72, eaia/main/draft\_response.py:81-99 |
| Meeting availability agent | Model-driven participant that uses calendar events to formulate availability information. | implemented | eaia/main/find\_meeting\_time.py:65-96 |

## Application

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Executive AI Assistant application | Configured graph application coordinating email, ingestion and reflection processing. | implemented | langgraph.json:6-10 |

## Actor

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Mailbox user | Person whose correspondence and calendar the assistant is configured to support. | inferred | README.md:48-59, eaia/main/human\_inbox.py:34-36 |

## Capability

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Assistant preference memory | Store and retrieve examples and instructions used in future assistant behavior. | implemented | eaia/reflection\_graphs.py:61-90, eaia/main/fewshot.py:32-40, eaia/main/human\_inbox.py:60-69 |
| Calendar availability assistance | Retrieve calendar events and generate meeting-availability information. | implemented | eaia/main/find\_meeting\_time.py:65-96, eaia/gmail.py:309-355 |
| Calendar invitation creation | Request creation of a calendar event with attendees and notifications. | conflicting | eaia/gmail.py:401-449, eaia/main/graph.py:113-128 |
| Email ingestion | Retrieve recent mailbox messages and initiate processing. | implemented | eaia/gmail.py:188-285, eaia/cron\_graph.py:17-46 |
| Email triage | Classify an email for response, notification, question or no response. | implemented | eaia/schemas.py:20-24, eaia/main/triage.py:46-72 |
| Interrupt interaction | Pause processing with a request for a response to a question, notification or proposed action. | implemented | eaia/main/human\_inbox.py:141-156, eaia/main/human\_inbox.py:300-314 |
| Mailbox updates | Send a threaded email reply or mark a message read through Gmail. | implemented | eaia/gmail.py:291-303, eaia/gmail.py:150-185 |
| Response composition | Generate and adjust proposed email responses using message context and preferences. | implemented | eaia/main/draft\_response.py:81-99, eaia/main/rewrite.py:34-79 |

## Action

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Classify email | Obtain a structured triage choice for an email. | implemented | eaia/main/triage.py:46-72 |
| Create calendar invitation | Request insertion of an event with attendees, notifications and conference data. | conflicting | eaia/gmail.py:401-449, eaia/main/graph.py:113-128 |
| Draft new email | Generate a proposed new-thread email through the offered draft tool. | conflicting | eaia/main/draft\_response.py:89-96, eaia/main/graph.py:43-68 |
| Draft reply | Generate a proposed threaded response, distinct from sending it. | implemented | eaia/schemas.py:27-31, eaia/main/draft\_response.py:81-96 |
| Fetch recent email | Query the mailbox for messages within a configured lookback and extract eligible message details. | implemented | eaia/gmail.py:188-283 |
| Mark email read | Remove Gmail's unread label from a message. | implemented | eaia/main/graph.py:29-40, eaia/gmail.py:291-303 |
| Present proposed invitation | Pause with an invitation proposal offering accept, edit, response and ignore choices. | implemented | eaia/main/human\_inbox.py:300-314, eaia/main/human\_inbox.py:359-395 |
| Present proposed reply | Pause with a reply proposal offering accept, edit, response and ignore choices. | implemented | eaia/main/human\_inbox.py:141-156, eaia/main/human\_inbox.py:204-240 |
| Request user input | Present a question or notification through an interrupt and receive a response or ignore choice. | implemented | eaia/main/human\_inbox.py:244-259, eaia/main/human\_inbox.py:72-100 |
| Retrieve calendar events | Query the primary calendar for events on requested days. | implemented | eaia/gmail.py:309-355 |
| Retrieve triage examples | Search stored examples using the email as a query for inclusion in triage context. | implemented | eaia/main/fewshot.py:32-40 |
| Rewrite reply | Replace proposed reply content with model-rewritten content. | implemented | eaia/main/rewrite.py:34-79 |
| Send threaded reply | Send a reply to an existing Gmail thread using original and additional recipients. | implemented | eaia/main/graph.py:131-145, eaia/gmail.py:150-185 |
| Start email processing | Create a main-graph run for a fetched email and its associated thread. | implemented | eaia/cron\_graph.py:36-46 |
| Store triage example | Save an email and a triage label for later example retrieval. | implemented | eaia/main/human\_inbox.py:60-69 |
| Update assistant instructions | Conditionally replace stored preference instructions with model-generated text. | implemented | eaia/reflection\_graphs.py:61-90 |

## Constraint

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Recipient and factuality prompt guidance | Drafting instructions tell the model not to fabricate information or add unrequested recipients. | implemented | eaia/main/draft\_response.py:29-45 |
| Requested Google OAuth scopes | Credential acquisition requests Gmail modification and Calendar access scopes. | implemented | eaia/gmail.py:24-28, eaia/gmail.py:46-54 |
| Single draft tool call requirement | The action router requires exactly one tool call in a draft prediction. | implemented | eaia/main/graph.py:53-56, eaia/main/draft\_response.py:144-154 |

## Entity

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Assistant preference | Stored or configured instructions governing drafting, tone, background or scheduling. | implemented | eaia/main/draft\_response.py:100-123, eaia/reflection\_graphs.py:100-116 |
| Calendar event | Calendar item with a title, times and potentially attendees. | implemented | eaia/gmail.py:411-436 |
| Calendar invitation proposal | Proposed meeting title, times and attendee addresses before calendar insertion. | implemented | eaia/schemas.py:66-77, eaia/main/human\_inbox.py:300-314 |
| Email draft | Proposed email content and recipients before an external send. | implemented | eaia/schemas.py:27-38 |
| Email message | Message with identifiers, participants, subject, body and send time. | implemented | eaia/schemas.py:10-17 |
| Email thread | Mailbox conversation identified by a thread identifier and associated with a processing thread. | implemented | eaia/cron\_graph.py:21-24, eaia/gmail.py:216-235 |
| Interrupt response | Response data indicating acceptance, editing, feedback or ignoring a request. | implemented | eaia/main/human\_inbox.py:34-36 |
| Triage example | Stored email and handling label used as an example in later classification. | implemented | eaia/main/fewshot.py:18-29, eaia/main/human\_inbox.py:60-69 |
| Triage result | Structured classification and rationale for handling an email. | implemented | eaia/schemas.py:20-24 |

## Event

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Mailbox user response detected | Fetcher observation that the latest message in a thread appears to be from the mailbox user. | implemented | eaia/gmail.py:221-240, eaia/cron\_graph.py:25-35 |

## Integration

| Concept | Definition | Evidence status | Sources |
| --- | --- | --- | --- |
| Anthropic model service | External model boundary used to select reflection memory categories. | implemented | eaia/reflection\_graphs.py:145-161 |
| Gmail API | External mailbox boundary for fetching, sending and modifying messages. | implemented | eaia/gmail.py:160-185, eaia/gmail.py:195-208 |
| Google Calendar API | External calendar boundary for event lookup and event insertion. | implemented | eaia/gmail.py:439-449, eaia/gmail.py:325-353 |
| LangChain Auth | External authentication boundary used to obtain Google credentials. | implemented | eaia/gmail.py:31-79 |
| LangGraph service | Graph-service boundary used to manage threads, runs and scheduled ingestion requests. | implemented | scripts/setup\_cron.py:8-18, scripts/run\_ingest.py:24-73 |
| OpenAI model service | External model boundary used for classification, drafting, rewriting and reflection. | implemented | eaia/main/triage.py:46-68, eaia/reflection\_graphs.py:61-79 |

## Relationships

| From | Relationship | To | Sources |
| --- | --- | --- | --- |
| Executive AI Assistant application | performs | Assistant preference memory | eaia/reflection\_graphs.py:61-90, eaia/main/human\_inbox.py:60-69 |
| Executive AI Assistant application | performs | Email ingestion | eaia/cron\_graph.py:17-46 |
| Executive AI Assistant application | performs | Interrupt interaction | eaia/main/graph.py:159-190 |
| Executive AI Assistant application | performs | Calendar invitation creation | eaia/main/graph.py:113-128 |
| Executive AI Assistant application | performs | Mailbox updates | eaia/main/graph.py:131-151 |
| Assistant preference memory | contains | Retrieve triage examples | eaia/main/fewshot.py:32-40 |
| Assistant preference memory | contains | Store triage example | eaia/main/human\_inbox.py:60-69 |
| Assistant preference memory | contains | Update assistant instructions | eaia/reflection\_graphs.py:61-90 |
| Calendar availability assistance | contains | Retrieve calendar events | eaia/main/find\_meeting\_time.py:65-69 |
| Classify email | acts on | Email message | eaia/main/triage.py:46-65 |
| Classify email | integrates with | OpenAI model service | eaia/main/triage.py:46-68 |
| Classify email | produces | Triage result | eaia/main/triage.py:65-72 |
| Correspondence assistance | contains | Email handling | eaia/main/graph.py:159-190 |
| Correspondence assistance | contains | Feedback reflection | eaia/main/human\_inbox.py:164-189 |
| Correspondence assistance | contains | Mailbox ingestion | eaia/cron\_graph.py:17-46 |
| Create calendar invitation | acts on | Calendar invitation proposal | eaia/main/graph.py:113-124 |
| Create calendar invitation | integrates with | Google Calendar API | eaia/gmail.py:439-449 |
| Create calendar invitation | integrates with | LangChain Auth | eaia/gmail.py:42-54, eaia/gmail.py:402-407 |
| Create calendar invitation | produces | Calendar event | eaia/gmail.py:411-449 |
| Draft new email | integrates with | OpenAI model service | eaia/main/draft\_response.py:81-96 |
| Draft new email | produces | Email draft | eaia/main/draft\_response.py:89-96, eaia/schemas.py:34-38 |
| Draft reply | acts on | Email message | eaia/main/draft\_response.py:132-141 |
| Draft reply | integrates with | OpenAI model service | eaia/main/draft\_response.py:81-96, eaia/main/draft\_response.py:144-154 |
| Draft reply | produces | Email draft | eaia/main/draft\_response.py:89-96, eaia/main/draft\_response.py:144-154 |
| Email handling | contains | Executive AI Assistant application | langgraph.json:6-10 |
| Email handling | contains | Executive email assistant agent | eaia/main/graph.py:159-175 |
| Email handling | contains | Meeting availability agent | eaia/main/graph.py:63-66, eaia/main/graph.py:178-179 |
| Email ingestion | contains | Fetch recent email | eaia/cron\_graph.py:17-21 |
| Email ingestion | contains | Start email processing | eaia/cron\_graph.py:36-46 |
| Email triage | contains | Classify email | eaia/main/triage.py:46-72 |
| Executive email assistant agent | performs | Email triage | eaia/main/triage.py:46-72 |
| Executive email assistant agent | performs | Response composition | eaia/main/draft\_response.py:81-99 |
| Executive correspondence and scheduling | contains | Correspondence assistance | eaia/main/graph.py:159-190 |
| Executive correspondence and scheduling | contains | Meeting coordination | eaia/main/find\_meeting\_time.py:65-96 |
| Feedback reflection | contains | Executive AI Assistant application | langgraph.json:6-10 |
| Fetch recent email | integrates with | Gmail API | eaia/gmail.py:195-225 |
| Fetch recent email | integrates with | LangChain Auth | eaia/gmail.py:42-54, eaia/gmail.py:188-197 |
| Fetch recent email | produces | Email message | eaia/gmail.py:242-283 |
| Fetch recent email | produces | Mailbox user response detected | eaia/gmail.py:221-240 |
| Requested Google OAuth scopes | constrains | Gmail API | eaia/gmail.py:46-54, eaia/gmail.py:24-28 |
| Requested Google OAuth scopes | constrains | Google Calendar API | eaia/gmail.py:46-54, eaia/gmail.py:24-28 |
| Interrupt interaction | contains | Present proposed invitation | eaia/main/human\_inbox.py:300-314 |
| Interrupt interaction | contains | Present proposed reply | eaia/main/human\_inbox.py:141-156 |
| Interrupt interaction | contains | Request user input | eaia/main/human\_inbox.py:244-259, eaia/main/human\_inbox.py:72-87 |
| Calendar invitation creation | contains | Create calendar invitation | eaia/gmail.py:401-449 |
| Mailbox updates | contains | Mark email read | eaia/gmail.py:291-303 |
| Mailbox updates | contains | Send threaded reply | eaia/gmail.py:150-185 |
| Mailbox ingestion | contains | Executive AI Assistant application | langgraph.json:6-10 |
| Mark email read | acts on | Email message | eaia/gmail.py:291-303 |
| Mark email read | integrates with | Gmail API | eaia/gmail.py:299-303 |
| Mark email read | integrates with | LangChain Auth | eaia/gmail.py:42-54, eaia/gmail.py:291-300 |
| Meeting availability agent | performs | Calendar availability assistance | eaia/main/find\_meeting\_time.py:65-87 |
| Meeting coordination | contains | Email handling | eaia/main/graph.py:57-68 |
| Present proposed invitation | acts on | Calendar invitation proposal | eaia/main/human\_inbox.py:300-314 |
| Present proposed invitation | produces | Interrupt response | eaia/main/human\_inbox.py:307-322 |
| Present proposed reply | acts on | Email draft | eaia/main/human\_inbox.py:141-156 |
| Present proposed reply | produces | Interrupt response | eaia/main/human\_inbox.py:149-164 |
| Recipient and factuality prompt guidance | constrains | Draft reply | eaia/main/draft\_response.py:29-45 |
| Request user input | produces | Interrupt response | eaia/main/human\_inbox.py:78-100 |
| Response composition | contains | Draft new email | eaia/main/draft\_response.py:89-96 |
| Response composition | contains | Draft reply | eaia/main/draft\_response.py:81-96 |
| Response composition | contains | Rewrite reply | eaia/main/graph.py:57-60, eaia/main/graph.py:182-185 |
| Retrieve calendar events | acts on | Calendar event | eaia/gmail.py:325-355 |
| Retrieve calendar events | integrates with | Google Calendar API | eaia/gmail.py:324-351 |
| Retrieve calendar events | integrates with | LangChain Auth | eaia/gmail.py:320-326, eaia/gmail.py:42-54 |
| Retrieve triage examples | acts on | Triage example | eaia/main/fewshot.py:32-40 |
| Rewrite reply | acts on | Email draft | eaia/main/rewrite.py:34-38, eaia/main/rewrite.py:60-79 |
| Rewrite reply | integrates with | OpenAI model service | eaia/main/rewrite.py:34-36, eaia/main/rewrite.py:57-60 |
| Send threaded reply | acts on | Email draft | eaia/main/graph.py:131-145 |
| Send threaded reply | acts on | Email thread | eaia/gmail.py:160-185 |
| Send threaded reply | integrates with | Gmail API | eaia/gmail.py:145-185 |
| Send threaded reply | integrates with | LangChain Auth | eaia/gmail.py:42-54, eaia/gmail.py:150-160 |
| Single draft tool call requirement | constrains | Response composition | eaia/main/graph.py:43-56 |
| Start email processing | acts on | Email message | eaia/cron\_graph.py:36-46 |
| Start email processing | acts on | Email thread | eaia/cron\_graph.py:21-24, eaia/cron\_graph.py:36-46 |
| Start email processing | integrates with | LangGraph service | eaia/cron\_graph.py:36-46 |
| Store triage example | acts on | Email message | eaia/main/human\_inbox.py:60-69 |
| Store triage example | produces | Triage example | eaia/main/human\_inbox.py:60-69 |
| Update assistant instructions | acts on | Assistant preference | eaia/reflection\_graphs.py:61-90 |
| Update assistant instructions | integrates with | OpenAI model service | eaia/reflection\_graphs.py:61-79 |
