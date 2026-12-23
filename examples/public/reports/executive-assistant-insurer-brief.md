# AI risk evidence — executive assistant

**Public-repository demonstration · Draft for review, not approved for disclosure**

| Assessment detail | Value |
|---|---|
| Repository | [LangChain executive AI assistant](https://github.com/langchain-ai/executive-ai-assistant) |
| Reviewed revision | [758db7174223da7864feea7c9f8d1aba12923037](https://github.com/langchain-ai/executive-ai-assistant/tree/758db7174223da7864feea7c9f8d1aba12923037) |
| Assessment date | 23 December 2026 |
| Run | 20261223T094435Z-f0ad5303ed36 |
| Snapshot status | Provisional |
| Method | Model-assisted static repository analysis using Risk Evidence (recorded run-level model: gpt-5.6-terra, OpenAI API). Selected source passages in this brief were additionally checked against the local Git commit; no independent human review or target test execution is recorded. |
| Production alignment | Unknown. Deployment, external identity provider, production settings, live logs and actual actions were not verified. |

This example demonstrates how software evidence can support an insurer's technical diligence. It is not an assessment of an insured deployment, a compliance opinion, a safety certification or an underwriting recommendation. The assessed code is a public example repository, not a representation of the company's production systems.

## Executive summary

Four distinct business functions were identified, covering email triage, reviewed email replies, calendar coordination, and feedback-driven preference updates. The assessment contains 184 individual signal dispositions (46 per function) and 83 linked evidence records.

| Evidence status | Signals |
|---|---:|
| Found and tested | 0 |
| Found but not tested | 77 |
| Stated by company only | 0 |
| Not found within inspected scope | 2 |
| Could not be determined | 100 |
| Not applicable (recorded dispositions) | 5 |
| **Total** | **184** |

The provisional status reflects incomplete evidence coverage. These counts describe evidence availability, not risk severity or control effectiveness. In particular, “found but not tested” may describe an implemented control, an incomplete control, or observed adverse code behavior.

## Business functions and material observations

### 1. Email intake and triage

- **Capabilities:** Read email/thread content, classify it using a model, route to drafting or notification, and mark email as read.
- **Autonomy and control:** The graph can mark a message read directly for a no-action classification, without a human approval step on that route. This changes mailbox state. [Routing](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/graph.py#L30-L42) · [Gmail label modification](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/gmail.py#L288-L300).
- **Follow-up:** Verify whether autonomous label changes are permitted, reversible and monitored; obtain evidence of queue-level stop behavior and input-injection tests.

### 2. Reviewed email response

- **Capabilities:** Draft or rewrite replies, present them for review, and send a response via Gmail.
- **Autonomy and control:** The normal graph uses a human interrupt before dispatch. This is evidence of a review path, not proof that the runtime authenticates the approver or prevents all alternate send paths. [Interrupt](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/human_inbox.py#L140-L155) · [Graph routing](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/graph.py#L175-L190) · [Gmail send invocation](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/graph.py#L133-L145).
- **Follow-up:** Test authorization and bypass resistance, recipient constraints, duplicate-send prevention, and binding of the approved content to the actual action.

### 3. Calendar availability and invitation preparation

- **Capabilities:** Read calendar availability, assist with meeting scheduling, and prepare invitations capable of notifying attendees.
- **Autonomy and control:** The normal invitation route passes through the interrupt-dependent flow; actual human approval was not observed. The insertion helper can return a failure flag after catching an exception, but its caller does not check the return value before producing a success message. This is a static error-reporting concern, not an observed production incident. [Availability lookup](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/find_meeting_time.py#L66-L87) · [Insertion helper](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/gmail.py#L439-L449) · [Caller](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/graph.py#L115-L130).
- **Follow-up:** Test rejected invitations, timeouts, provider failures, confirmation of actual calendar state and recovery.

### 4. Feedback-based preference learning

- **Capabilities:** Process prior trajectories and feedback to update preferences used by the assistant in later interactions.
- **Autonomy and control:** An AI reflection path can conditionally overwrite stored prompts based on model output. The shown write path does not contain a separate human-approval check; this creates a potential persistent effect from untrusted content. Exploitability, authorization and production activation were not tested. [Reflection inputs and structured output](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/reflection_graphs.py#L64-L89) · [Conditional stored prompt write](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/reflection_graphs.py#L90-L93).
- **Follow-up:** Review authorization for preference changes, indirect-injection testing, prompt version history, restoration and tenant isolation.

A shared dependency worth reviewing is the OAuth helper, which declares Gmail modification and Calendar scopes together. This does not prove that all functions receive these grants in production. [Credential scopes](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/gmail.py#L24-L54).

## Insurer questionnaire coverage by function

Each cell contains counts of individual signals in that question group, in the order **F / N / U / X**: found but not tested / not found / could not be determined / not applicable. No tested or company-statement-only findings were recorded. This is a coverage matrix, not a control score.

| Question group | Email triage | Email response | Calendar | Preference learning |
|---|---:|---:|---:|---:|
| 1. Function and autonomy | 3/0/0/0 | 3/0/0/0 | 3/0/0/0 | 3/0/0/0 |
| 2. Kill switch | 1/0/4/0 | 1/0/4/0 | 1/0/4/0 | 0/0/5/0 |
| 3. Human approval | 2/0/0/3 | 2/0/3/0 | 3/0/2/0 | 2/0/3/0 |
| 4. Scoped permissions | 3/0/2/0 | 3/0/2/0 | 4/0/1/0 | 2/0/3/0 |
| 5. Hard limits | 0/0/4/0 | 1/0/2/1 | 0/0/4/0 | 0/0/3/1 |
| 6. Action logging | 0/0/3/0 | 0/0/3/0 | 1/0/2/0 | 1/0/2/0 |
| 7. Guardrails | 4/0/0/0 | 4/0/0/0 | 3/0/1/0 | 4/0/0/0 |
| 8. Rollback | 0/1/1/0 | 1/0/1/0 | 0/0/2/0 | 0/0/2/0 |
| 9. Model/vendor dependencies | 3/0/1/0 | 3/0/1/0 | 3/1/0/0 | 3/0/1/0 |
| 10. Adversarial testing | 1/0/3/0 | 0/0/4/0 | 0/0/4/0 | 1/0/3/0 |
| 11. Change control | 0/0/2/0 | 0/0/2/0 | 0/0/2/0 | 0/0/2/0 |
| 12. Data separation | 2/0/0/0 | 2/0/0/0 | 2/0/0/0 | 2/0/0/0 |
| 13. Monitoring | 0/0/3/0 | 0/0/3/0 | 0/0/3/0 | 0/0/3/0 |
| **Total (46 per function)** | **19/1/23/3** | **20/0/25/1** | **20/1/25/0** | **18/0/27/1** |

## Additional evidence to request

These requests resolve unknowns rather than treating missing repository evidence as evidence of absent controls.

| Priority | Evidence request |
|---|---|
| 1 | Confirm the deployed code, model, prompt and configuration versions, and validate the business-function inventory with the system owner. |
| 2 | Demonstrate a tested kill switch, including queued and in-progress work, with permitted operators and fail-safe behavior. |
| 3 | Supply action-level approval tests, approver identity, bypass-resistant tool authorization, scoped credentials and hard limits. |
| 4 | Supply action and approval logs, retention/access policies, monitoring alerts and named owners. |
| 5 | Supply adversarial test results for the reviewed revision, including indirect injection and tool misuse, and release/change-control records. |
| 6 | Supply recovery and rollback tests (including prompt/config restoration), tenant isolation and personal-data handling controls. |

## Evidence integrity and disclosure

The internal detailed assessment retains each individual signal, status, proof references, source hashes, scope, recorded review method and limitations. This brief summarizes selected public-source observations and the recorded coverage counts; it does not represent that every underlying claim was independently verified. No runtime test or production validation has been performed.

No raw logs, credentials, private prompts, absolute local paths or nonpublic repository material are intentionally included in this brief. It is a draft for human review, not a generated or approved export package. For an actual insured system, use the explicit recipient-specific disclosure review and approval workflow before sharing any evidence.
