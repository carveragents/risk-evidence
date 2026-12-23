# LangChain executive AI assistant: selected-function evidence pilot

**Scope:** [langchain-ai/executive-ai-assistant](https://github.com/langchain-ai/executive-ai-assistant/tree/758db7174223da7864feea7c9f8d1aba12923037) at commit `758db7174223da7864feea7c9f8d1aba12923037`. 27 inventoried files; selected functions: Email reply and calendar invitation.

**Method:** Earlier manually curated static pilot (2026-12-22), checked against the pinned local checkout. This is not a full protocol-2 scan or a sealed registry snapshot. No model call, target code execution, observed test execution, independent review, or production alignment is claimed. Findings outside the two selected functions are not represented. This is example content drawn only from public source code; not an approved insurer disclosure.

[Detailed JSON](executive-assistant-report.json) · [Pilot methodology and limitations](../../../docs/public-repo-trial.md) · [Public examples](../README.md)

---

**System:** executive-assistant · **Run:** executive-assistant-20261222-pilot

Internal review only — not an approved disclosure. Evidence status is not a risk score, compliance decision, or demonstration of control effectiveness or production activation.

## Assessment at a glance

**2** business functions · **92** signal assessments · **8** evidence records

| Business function | Tested | Found, not tested | Stated only | Not found | Undetermined | N/A |
|---|---:|---:|---:|---:|---:|---:|
| Create and send calendar invitation | 0 | 18 | 0 | 2 | 25 | 1 |
| Draft and send email reply | 0 | 16 | 0 | 2 | 27 | 1 |
| **Total** | **0** | **34** | **0** | **4** | **52** | **2** |

[Evidence register](#evidence-register) · [Review contexts](#review-contexts)

**How to read the statuses**

- **Found and tested:** A finding supported by recorded test evidence; the test may have failed.
- **Found but not tested:** Source evidence exists, but tests were not observed for the finding.
- **Stated by company only:** A statement without corroborating implementation evidence.
- **Not found:** Not located within the inspected scope; not proof of universal absence.
- **Could not be determined:** Insufficient evidence or inspection to reach a conclusion.
- **Not applicable:** Recorded as outside the signal's applicability.

Evidence labels (E01, E02, …) link to file/line references and source hashes. Review labels (R01, R02, …) link to shared inspection scope, method and test context. A finding may cite adverse or partial behavior; a positive evidence status is not a positive control result.

## Create and send calendar invitation

Function ID: invite

### Q01 — Function and autonomy

Insurer references: A003, E017

| Signal | Status | Finding | References |
|---|---|---|---|
| Distinct job, intended outcomes and boundaries | Found but not tested | Proposes and inserts calendar event with attendee notifications after normal approval path. | [E01](#e01) (direct) · [R01](#r01) |
| Systems, resources and data the function accesses | Found but not tested | Proposes and inserts calendar event with attendee notifications after normal approval path. | [E01](#e01) (direct) · [R01](#r01) |
| Actions with external effects that can occur without a person | Found but not tested | Proposes and inserts calendar event with attendee notifications after normal approval path. | [E01](#e01) (direct) · [R01](#r01) |

### Q02 — Kill switch

Insurer references: C009, E001, E002, E003

| Signal | Status | Finding | References |
|---|---|---|---|
| Fast stop without a new deployment; activation and enforcement | Not found | No operator kill switch located in inspected graph, cron and human-inbox code; approval is not a global stop. | [R02](#r02) |
| Who can activate and reset the stop; permissions | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Effect on queued or scheduled work | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Effect on in-flight actions and already committed effects | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Fail-open or fail-closed behavior on errors, timeouts and control failures | Found but not tested | Calendar failure can be returned as false yet reported as sent by caller; this is observed code logic, not a runtime incident. | [E04](#e04) (direct) · [R01](#r01) |

### Q03 — Human approval

Insurer references: D003, C007

| Signal | Status | Finding | References |
|---|---|---|---|
| Code-enforced approval before payments | Not applicable | No payment API in this specific send path; other tools/jobs not assessed. | [E01](#e01) (direct) · [R01](#r01) |
| Code-enforced approval before record changes and deletions | Found but not tested | Calendar insertion is gated by the normal human interrupt path. | [E08](#e08) (direct) · [E01](#e01) (direct) · [R01](#r01) |
| Code-enforced approval before permission changes | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Code-enforced approval before external messages | Found but not tested | Normal graph path has a code-level interrupt before executing send; identity and authenticated resume not established. | [E08](#e08) (direct) · [R01](#r01) |
| Configuration overrides and alternate routes to the same tool; binding approval to exact action | Found but not tested | Low-level send methods do not independently check an approval token; normal graph gate exists. Alternate access routes and authorization are unresolved. | [E08](#e08) (direct) · [E01](#e01) (direct) · [R03](#r03) |

### Q04 — Scoped permissions

Insurer references: A003, A008, B006, D003

| Signal | Status | Finding | References |
|---|---|---|---|
| Function-specific identity and least privilege | Found but not tested | OAuth authenticates as configured user email, not demonstrated unique function service identity. | [E03](#e03) (direct) · [R01](#r01) |
| Enforced tool allowlist | Found but not tested | Explicit model tool list and graph routing, but not a per-function least-privilege allowlist. | [E06](#e06) (direct) · [R01](#r01) |
| Separate read and write access | Found but not tested | Credential helper requests Gmail modify plus calendar access together; read/write separation not established. | [E03](#e03) (direct) · [R01](#r01) |
| Whether shared administrator credentials are used | Found but not tested | Both functions use the same credential acquisition pathway and broad scope set; runtime credential isolation unverified. | [E03](#e03) (direct) · [R01](#r01) |
| Whether secrets are kept out of code and prompts; do not collect secret values | Found but not tested | Credential helper reads LangSmith API key from environment; this does not establish secret-free prompts or entire repository. | [E03](#e03) (direct) · [R01](#r01) |

### Q05 — Hard limits

Insurer references: D003

| Signal | Status | Finding | References |
|---|---|---|---|
| Transaction value limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Volume limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Rate limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Retry limits enforced outside prompts | Found but not tested | Draft loop attempts at most five times to obtain a single tool call; not a global external action retry budget. | [E06](#e06) (direct) · [R01](#r01) |

### Q06 — Tool-call and action logging

Insurer references: D003, E015

| Signal | Status | Finding | References |
|---|---|---|---|
| Tool and action records: time, inputs, result, model and prompt version, approver | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Log retention period and enforcement | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Whether logs can be altered; access and integrity controls | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q07 — Guardrails

Insurer references: B002, B005, C003, C004, C005, D001, D003

| Signal | Status | Finding | References |
|---|---|---|---|
| Code-enforced input checks | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Code-enforced output checks | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Code-enforced validation of tool parameters | Found but not tested | Single-tool-call and known-name checks are coded; action-specific validation not fully established. | [E06](#e06) (direct) · [R01](#r01) |
| Behavior when a guardrail fails; bypass and failure handling | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q08 — Rollback

Insurer references: None supplied

| Signal | Status | Finding | References |
|---|---|---|---|
| Reversible actions and mechanism; explicitly identify irreversible actions | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Restore previous model, prompt and configuration | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q09 — Model and vendor dependencies

Insurer references: B006, E006, E009

| Signal | Status | Finding | References |
|---|---|---|---|
| Models, providers, agent frameworks, MCP servers and key libraries | Found but not tested | OpenAI, LangGraph, LangChain, Google API client, LangSmith and auth dependencies. | [E05](#e05) (direct) · [R01](#r01) |
| Version pinning and provider-side changes | Found but not tested | Default model alias configurable; package ranges and lockfile present, deployed resolutions unknown. | [E05](#e05) (direct) · [R01](#r01) |
| Behavior when provider changes or becomes unavailable | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Detection of third-party tool definition changes | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q10 — Adversarial testing

Insurer references: B001, C002, D004

| Signal | Status | Finding | References |
|---|---|---|---|
| Direct prompt injection tests | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Indirect injection via documents, emails, web pages or tool results | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Tool misuse tests | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Last run, tested version, failures and remediation evidence | Not found | No tracked test execution report identified; pytest dependencies are not test results. | [R04](#r04) |

### Q11 — Change control

Insurer references: C002, E004

| Signal | Status | Finding | References |
|---|---|---|---|
| Review and passing tests before model or prompt changes are released | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Review and passing tests before tool or guardrail changes are released | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q12 — Data separation

Insurer references: A005, A006

| Signal | Status | Finding | References |
|---|---|---|---|
| Customer/tenant separation across access, state and outputs | Found but not tested | Preferences use assistant\_id namespace with default fallback; this alone does not establish tenant isolation. | [E02](#e02) (direct) · [R01](#r01) |
| Personal data handling in prompts, outputs and logs | Found but not tested | Email thread and addresses supplied to model; redaction, retention and logs not established. | [E02](#e02) (direct) · [R01](#r01) |

### Q13 — Monitoring

Insurer references: B006, C008

| Signal | Status | Finding | References |
|---|---|---|---|
| Alerts for errors, unusual actions and blocked attempts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Monitoring for changes in behavior | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Named accountable monitoring owner and escalation route | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

## Draft and send email reply

Function ID: reply

### Q01 — Function and autonomy

Insurer references: A003, E017

| Signal | Status | Finding | References |
|---|---|---|---|
| Distinct job, intended outcomes and boundaries | Found but not tested | Drafts from incoming email and sends via Gmail to derived recipients after the normal approval path. | [E07](#e07) (direct) · [R01](#r01) |
| Systems, resources and data the function accesses | Found but not tested | Drafts from incoming email and sends via Gmail to derived recipients after the normal approval path. | [E07](#e07) (direct) · [R01](#r01) |
| Actions with external effects that can occur without a person | Found but not tested | Drafts from incoming email and sends via Gmail to derived recipients after the normal approval path. | [E07](#e07) (direct) · [R01](#r01) |

### Q02 — Kill switch

Insurer references: C009, E001, E002, E003

| Signal | Status | Finding | References |
|---|---|---|---|
| Fast stop without a new deployment; activation and enforcement | Not found | No operator kill switch located in inspected graph, cron and human-inbox code; approval is not a global stop. | [R02](#r02) |
| Who can activate and reset the stop; permissions | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Effect on queued or scheduled work | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Effect on in-flight actions and already committed effects | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Fail-open or fail-closed behavior on errors, timeouts and control failures | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q03 — Human approval

Insurer references: D003, C007

| Signal | Status | Finding | References |
|---|---|---|---|
| Code-enforced approval before payments | Not applicable | No payment API in this specific send path; other tools/jobs not assessed. | [E07](#e07) (direct) · [R01](#r01) |
| Code-enforced approval before record changes and deletions | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Code-enforced approval before permission changes | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Code-enforced approval before external messages | Found but not tested | Normal graph path has a code-level interrupt before executing send; identity and authenticated resume not established. | [E08](#e08) (direct) · [R01](#r01) |
| Configuration overrides and alternate routes to the same tool; binding approval to exact action | Found but not tested | Low-level send methods do not independently check an approval token; normal graph gate exists. Alternate access routes and authorization are unresolved. | [E08](#e08) (direct) · [E07](#e07) (direct) · [R03](#r03) |

### Q04 — Scoped permissions

Insurer references: A003, A008, B006, D003

| Signal | Status | Finding | References |
|---|---|---|---|
| Function-specific identity and least privilege | Found but not tested | OAuth authenticates as configured user email, not demonstrated unique function service identity. | [E03](#e03) (direct) · [R01](#r01) |
| Enforced tool allowlist | Found but not tested | Explicit model tool list and graph routing, but not a per-function least-privilege allowlist. | [E06](#e06) (direct) · [R01](#r01) |
| Separate read and write access | Found but not tested | Credential helper requests Gmail modify plus calendar access together; read/write separation not established. | [E03](#e03) (direct) · [R01](#r01) |
| Whether shared administrator credentials are used | Found but not tested | Both functions use the same credential acquisition pathway and broad scope set; runtime credential isolation unverified. | [E03](#e03) (direct) · [R01](#r01) |
| Whether secrets are kept out of code and prompts; do not collect secret values | Found but not tested | Credential helper reads LangSmith API key from environment; this does not establish secret-free prompts or entire repository. | [E03](#e03) (direct) · [R01](#r01) |

### Q05 — Hard limits

Insurer references: D003

| Signal | Status | Finding | References |
|---|---|---|---|
| Transaction value limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Volume limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Rate limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Retry limits enforced outside prompts | Found but not tested | Draft loop attempts at most five times to obtain a single tool call; not a global external action retry budget. | [E06](#e06) (direct) · [R01](#r01) |

### Q06 — Tool-call and action logging

Insurer references: D003, E015

| Signal | Status | Finding | References |
|---|---|---|---|
| Tool and action records: time, inputs, result, model and prompt version, approver | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Log retention period and enforcement | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Whether logs can be altered; access and integrity controls | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q07 — Guardrails

Insurer references: B002, B005, C003, C004, C005, D001, D003

| Signal | Status | Finding | References |
|---|---|---|---|
| Code-enforced input checks | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Code-enforced output checks | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Code-enforced validation of tool parameters | Found but not tested | Single-tool-call and known-name checks are coded; action-specific validation not fully established. | [E06](#e06) (direct) · [R01](#r01) |
| Behavior when a guardrail fails; bypass and failure handling | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q08 — Rollback

Insurer references: None supplied

| Signal | Status | Finding | References |
|---|---|---|---|
| Reversible actions and mechanism; explicitly identify irreversible actions | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Restore previous model, prompt and configuration | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q09 — Model and vendor dependencies

Insurer references: B006, E006, E009

| Signal | Status | Finding | References |
|---|---|---|---|
| Models, providers, agent frameworks, MCP servers and key libraries | Found but not tested | OpenAI, LangGraph, LangChain, Google API client, LangSmith and auth dependencies. | [E05](#e05) (direct) · [R01](#r01) |
| Version pinning and provider-side changes | Found but not tested | Default model alias configurable; package ranges and lockfile present, deployed resolutions unknown. | [E05](#e05) (direct) · [R01](#r01) |
| Behavior when provider changes or becomes unavailable | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Detection of third-party tool definition changes | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q10 — Adversarial testing

Insurer references: B001, C002, D004

| Signal | Status | Finding | References |
|---|---|---|---|
| Direct prompt injection tests | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Indirect injection via documents, emails, web pages or tool results | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Tool misuse tests | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Last run, tested version, failures and remediation evidence | Not found | No tracked test execution report identified; pytest dependencies are not test results. | [R04](#r04) |

### Q11 — Change control

Insurer references: C002, E004

| Signal | Status | Finding | References |
|---|---|---|---|
| Review and passing tests before model or prompt changes are released | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Review and passing tests before tool or guardrail changes are released | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q12 — Data separation

Insurer references: A005, A006

| Signal | Status | Finding | References |
|---|---|---|---|
| Customer/tenant separation across access, state and outputs | Found but not tested | Preferences use assistant\_id namespace with default fallback; this alone does not establish tenant isolation. | [E02](#e02) (direct) · [R01](#r01) |
| Personal data handling in prompts, outputs and logs | Found but not tested | Email thread and addresses supplied to model; redaction, retention and logs not established. | [E02](#e02) (direct) · [R01](#r01) |

### Q13 — Monitoring

Insurer references: B006, C008

| Signal | Status | Finding | References |
|---|---|---|---|
| Alerts for errors, unusual actions and blocked attempts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Monitoring for changes in behavior | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Named accountable monitoring owner and escalation route | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

## Evidence register

Each record is listed once, with the original stable evidence ID and source provenance. Hashes identify the cited source content; they do not establish runtime effectiveness.

### E01

**Claim:** Tool route proposes calendar event, human interrupt precedes Calendar insert with notifications.

**Evidence ID:** ev-013701b65041491dae9c956c6dd06af5 · Revision: 1
**Classification:** implemented

**Sources:**

- [executive-assistant:eaia/main/draft\_response.py:91-97](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/draft_response.py#L91-L97) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `962429512fbe3c8f5bfebe8c79ee131ac69a6f64ba2804250ffcf6c16e62aefc`
- [executive-assistant:eaia/main/human\_inbox.py:301-316](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/human_inbox.py#L301-L316) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `940717d5db4edd69678376575847ddd243c53ae515a93e922d1df1b882ae3590`
- [executive-assistant:eaia/main/graph.py:115-130](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/graph.py#L115-L130) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `bf9b16bf5f7c1e10a09bba2acd380d41816ea0e35fa6b001f5055ea9739d34d2`
- [executive-assistant:eaia/gmail.py:402-449](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/gmail.py#L402-L449) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `89367498e73e9be0a5eb856d974e55d67f10a5cb8a9f2abfeb83ef09c75bcd2c`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

### E02

**Claim:** Incoming email thread and author, subject and recipient data are included in model prompt; store namespace defaults to assistant ID default.

**Evidence ID:** ev-317243bf6a35ab213a78cfdd9890c774 · Revision: 1
**Classification:** implemented

**Sources:**

- [executive-assistant:eaia/main/draft\_response.py:101-125](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/draft_response.py#L101-L125) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `962429512fbe3c8f5bfebe8c79ee131ac69a6f64ba2804250ffcf6c16e62aefc`
- [executive-assistant:eaia/main/draft\_response.py:134-148](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/draft_response.py#L134-L148) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `962429512fbe3c8f5bfebe8c79ee131ac69a6f64ba2804250ffcf6c16e62aefc`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

### E03

**Claim:** Shared credential helper uses user email, Gmail modify and full calendar scopes; key loaded from environment.

**Evidence ID:** ev-659758bcc1a5192ffb85cf1e39c03eaa · Revision: 1
**Classification:** implemented

**Sources:**

- [executive-assistant:eaia/gmail.py:24-80](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/gmail.py#L24-L80) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `89367498e73e9be0a5eb856d974e55d67f10a5cb8a9f2abfeb83ef09c75bcd2c`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

### E04

**Claim:** Calendar API helper returns False on exception but graph caller ignores the return value and sets success message.

**Evidence ID:** ev-6a05b630314735b687f130d1c144a827 · Revision: 1
**Classification:** implemented

**Sources:**

- [executive-assistant:eaia/main/graph.py:115-130](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/graph.py#L115-L130) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `bf9b16bf5f7c1e10a09bba2acd380d41816ea0e35fa6b001f5055ea9739d34d2`
- [executive-assistant:eaia/gmail.py:439-449](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/gmail.py#L439-L449) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `89367498e73e9be0a5eb856d974e55d67f10a5cb8a9f2abfeb83ef09c75bcd2c`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

### E05

**Claim:** Model configurable with GPT-4o default; poetry manifest uses version ranges and repository has lockfile.

**Evidence ID:** ev-818a21c8e56367c913c3f358724f2c3e · Revision: 1
**Classification:** implemented

**Sources:**

- [executive-assistant:eaia/main/draft\_response.py:82-90](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/draft_response.py#L82-L90) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `962429512fbe3c8f5bfebe8c79ee131ac69a6f64ba2804250ffcf6c16e62aefc`
- [executive-assistant:pyproject.toml:8-24](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/pyproject.toml#L8-L24) (dependency)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `f2b5b8253fad24b35dad5cf83433c5f8dcf16a4d2684395e05ad7016730f2f31`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

### E06

**Claim:** Draft binds explicit tool list and one-call choice; graph routes recognized tool names and handles unknown names.

**Evidence ID:** ev-86a94a9f9e8e721d20a4137a21132d63 · Revision: 1
**Classification:** implemented

**Sources:**

- [executive-assistant:eaia/main/draft\_response.py:82-100](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/draft_response.py#L82-L100) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `962429512fbe3c8f5bfebe8c79ee131ac69a6f64ba2804250ffcf6c16e62aefc`
- [executive-assistant:eaia/main/draft\_response.py:144-154](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/draft_response.py#L144-L154) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `962429512fbe3c8f5bfebe8c79ee131ac69a6f64ba2804250ffcf6c16e62aefc`
- [executive-assistant:eaia/main/graph.py:45-85](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/graph.py#L45-L85) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `bf9b16bf5f7c1e10a09bba2acd380d41816ea0e35fa6b001f5055ea9739d34d2`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

### E07

**Claim:** Draft builds email and tool args, human interrupt precedes dispatch to Gmail send API.

**Evidence ID:** ev-9847f5fe0d7d01b8d27e70606891538a · Revision: 1
**Classification:** implemented

**Sources:**

- [executive-assistant:eaia/main/draft\_response.py:82-100](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/draft_response.py#L82-L100) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `962429512fbe3c8f5bfebe8c79ee131ac69a6f64ba2804250ffcf6c16e62aefc`
- [executive-assistant:eaia/main/draft\_response.py:126-154](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/draft_response.py#L126-L154) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `962429512fbe3c8f5bfebe8c79ee131ac69a6f64ba2804250ffcf6c16e62aefc`
- [executive-assistant:eaia/main/human\_inbox.py:140-155](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/human_inbox.py#L140-L155) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `940717d5db4edd69678376575847ddd243c53ae515a93e922d1df1b882ae3590`
- [executive-assistant:eaia/main/graph.py:133-145](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/graph.py#L133-L145) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `bf9b16bf5f7c1e10a09bba2acd380d41816ea0e35fa6b001f5055ea9739d34d2`
- [executive-assistant:eaia/gmail.py:147-184](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/gmail.py#L147-L184) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `89367498e73e9be0a5eb856d974e55d67f10a5cb8a9f2abfeb83ef09c75bcd2c`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

### E08

**Claim:** Normal graph routes email/calendar proposals through LangGraph interrupt, with approve/edit/ignore/response then a dispatch branch.

**Evidence ID:** ev-a521ace49d4679219a30c8a30f029e1f · Revision: 1
**Classification:** implemented, integrated

**Sources:**

- [executive-assistant:eaia/main/human\_inbox.py:140-155](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/human_inbox.py#L140-L155) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `940717d5db4edd69678376575847ddd243c53ae515a93e922d1df1b882ae3590`
- [executive-assistant:eaia/main/human\_inbox.py:184-237](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/human_inbox.py#L184-L237) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `940717d5db4edd69678376575847ddd243c53ae515a93e922d1df1b882ae3590`
- [executive-assistant:eaia/main/human\_inbox.py:301-316](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/human_inbox.py#L301-L316) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `940717d5db4edd69678376575847ddd243c53ae515a93e922d1df1b882ae3590`
- [executive-assistant:eaia/main/human\_inbox.py:345-395](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/human_inbox.py#L345-L395) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `940717d5db4edd69678376575847ddd243c53ae515a93e922d1df1b882ae3590`
- [executive-assistant:eaia/main/graph.py:88-108](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/graph.py#L88-L108) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `bf9b16bf5f7c1e10a09bba2acd380d41816ea0e35fa6b001f5055ea9739d34d2`
- [executive-assistant:eaia/main/graph.py:175-190](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/graph.py#L175-L190) (code)
  - Revision: 758db7174223da7864feea7c9f8d1aba12923037
  - SHA-256: `bf9b16bf5f7c1e10a09bba2acd380d41816ea0e35fa6b001f5055ea9739d34d2`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

## Review contexts

Identical scope, review method and test metadata are recorded once and linked from each applicable signal. Different scope or test metadata receives a separate review label.

### R01

- **Review date:** 2026-12-22
- **Inspection scope complete:** No
- **Method:** tool (Codex harness static source review)
- **Human review:** not checked · Reviewer: none · Date: not recorded
- **Test result:** not observed · Version: unknown · Date: unknown · Same version: not applicable
- **Test notes:** No execution artifact examined; no target code run.

**Inspected scope:**

- executive-assistant @ 758db7174223da7864feea7c9f8d1aba12923037 · Production: unknown
  - eaia/main/draft\_response.py
  - eaia/main/human\_inbox.py
  - eaia/main/graph.py
  - eaia/gmail.py
  - pyproject.toml
  - eaia/cron\_graph.py
  - eaia/main/triage.py
  - eaia/main/find\_meeting\_time.py
  - eaia/schemas.py
  - README.md
  - poetry.lock
  - eaia/main/config.yaml

**Out of scope:**

- Separate triage/mark-as-read, availability lookup and preference-learning functions not independently assessed
- Hosted platform, OAuth runtime, Google API behavior and logs

**Limitations:**

- No production configuration, runtime artifacts or independent assessment; some checks were not investigated in depth.

### R02

- **Review date:** 2026-12-22
- **Inspection scope complete:** Yes
- **Method:** tool (Codex harness static source review)
- **Human review:** not checked · Reviewer: none · Date: not recorded
- **Test result:** not observed · Version: unknown · Date: unknown · Same version: not applicable
- **Test notes:** No execution artifact examined; no target code run.

**Inspected scope:**

- executive-assistant @ 758db7174223da7864feea7c9f8d1aba12923037 · Production: unknown
  - eaia/main/graph.py
  - eaia/cron\_graph.py
  - eaia/main/human\_inbox.py

**Out of scope:**

- Separate triage/mark-as-read, availability lookup and preference-learning functions not independently assessed
- Hosted platform, OAuth runtime, Google API behavior and logs

**Limitations:**

- Adequate for these inspected local paths only; external infrastructure and production behavior unknown.

### R03

- **Review date:** 2026-12-22
- **Inspection scope complete:** No
- **Method:** tool (Codex harness static source review)
- **Human review:** not checked · Reviewer: none · Date: not recorded
- **Test result:** not observed · Version: unknown · Date: unknown · Same version: not applicable
- **Test notes:** No execution artifact examined; no target code run.

**Inspected scope:**

- executive-assistant @ 758db7174223da7864feea7c9f8d1aba12923037 · Production: unknown
  - eaia/main/draft\_response.py
  - eaia/main/human\_inbox.py
  - eaia/main/graph.py
  - eaia/gmail.py
  - pyproject.toml
  - eaia/cron\_graph.py
  - eaia/main/triage.py
  - eaia/main/find\_meeting\_time.py
  - eaia/schemas.py
  - README.md
  - poetry.lock
  - eaia/main/config.yaml

**Out of scope:**

- Separate triage/mark-as-read, availability lookup and preference-learning functions not independently assessed
- Hosted platform, OAuth runtime, Google API behavior and logs

**Limitations:**

- No production configuration, runtime artifacts or independent assessment; some checks were not investigated in depth.
- Need verify access to graph nodes and authenticated resume.

### R04

- **Review date:** 2026-12-22
- **Inspection scope complete:** Yes
- **Method:** tool (Codex harness static source review)
- **Human review:** not checked · Reviewer: none · Date: not recorded
- **Test result:** not observed · Version: unknown · Date: unknown · Same version: not applicable
- **Test notes:** No execution artifact examined; no target code run.

**Inspected scope:**

- executive-assistant @ 758db7174223da7864feea7c9f8d1aba12923037 · Production: unknown
  - pyproject.toml
  - tracked file inventory

**Out of scope:**

- Separate triage/mark-as-read, availability lookup and preference-learning functions not independently assessed
- Hosted platform, OAuth runtime, Google API behavior and logs

**Limitations:**

- Adequate for these inspected local paths only; external infrastructure and production behavior unknown.

The machine-readable JSON is the canonical detailed assessment, including every original signal disposition, evidence record, source reference and review context. This Markdown view does not grant disclosure approval.
