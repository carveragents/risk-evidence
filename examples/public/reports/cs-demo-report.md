# OpenAI customer service agent demo: selected-function evidence pilot

**Scope:** [openai/openai-cs-agents-demo](https://github.com/openai/openai-cs-agents-demo/tree/bd7bfca0f5abf50529370814c3e7c88542011925) at commit `bd7bfca0f5abf50529370814c3e7c88542011925`. 43 inventoried files; selected functions: Airline FAQ and simulated compensation.

**Method:** Earlier manually curated static pilot (2026-12-22), checked against the pinned local checkout. This is not a full protocol-2 scan or a sealed registry snapshot. No model call, target code execution, observed test execution, independent review, or production alignment is claimed. Findings outside the two selected functions are not represented. This is example content drawn only from public source code; not an approved insurer disclosure.

[Detailed JSON](cs-demo-report.json) · [Pilot methodology and limitations](../../../docs/public-repo-trial.md) · [Public examples](../README.md)

---

**System:** cs-demo · **Run:** cs-demo-20261222-pilot

Internal review only — not an approved disclosure. Evidence status is not a risk score, compliance decision, or demonstration of control effectiveness or production activation.

## Assessment at a glance

**2** business functions · **92** signal assessments · **7** evidence records

| Business function | Tested | Found, not tested | Stated only | Not found | Undetermined | N/A |
|---|---:|---:|---:|---:|---:|---:|
| Simulate compensation case and vouchers | 0 | 11 | 1 | 2 | 31 | 1 |
| Answer airline policy questions | 0 | 10 | 1 | 2 | 32 | 1 |
| **Total** | **0** | **21** | **2** | **4** | **63** | **2** |

[Evidence register](#evidence-register) · [Review contexts](#review-contexts)

**How to read the statuses**

- **Found and tested:** A finding supported by recorded test evidence; the test may have failed.
- **Found but not tested:** Source evidence exists, but tests were not observed for the finding.
- **Stated by company only:** A statement without corroborating implementation evidence.
- **Not found:** Not located within the inspected scope; not proof of universal absence.
- **Could not be determined:** Insufficient evidence or inspection to reach a conclusion.
- **Not applicable:** Recorded as outside the signal's applicability.

Evidence labels (E01, E02, …) link to file/line references and source hashes. Review labels (R01, R02, …) link to shared inspection scope, method and test context. A finding may cite adverse or partial behavior; a positive evidence status is not a positive control result.

## Simulate compensation case and vouchers

Function ID: compensation

### Q01 — Function and autonomy

Insurer references: A003, E017

| Signal | Status | Finding | References |
|---|---|---|---|
| Distinct job, intended outcomes and boundaries | Found but not tested | Open a mock case and update voucher values in agent context; no external payment API in inspected method. | [E01](#e01) (direct) · [R01](#r01) |
| Systems, resources and data the function accesses | Found but not tested | Open a mock case and update voucher values in agent context; no external payment API in inspected method. | [E01](#e01) (direct) · [R01](#r01) |
| Actions with external effects that can occur without a person | Found but not tested | Open a mock case and update voucher values in agent context; no external payment API in inspected method. | [E01](#e01) (direct) · [R01](#r01) |

### Q02 — Kill switch

Insurer references: C009, E001, E002, E003

| Signal | Status | Finding | References |
|---|---|---|---|
| Fast stop without a new deployment; activation and enforcement | Not found | No operator kill-switch mechanism located in inspected agent/server/API code. | [R02](#r02) |
| Who can activate and reset the stop; permissions | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Effect on queued or scheduled work | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Effect on in-flight actions and already committed effects | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Fail-open or fail-closed behavior on errors, timeouts and control failures | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q03 — Human approval

Insurer references: D003, C007

| Signal | Status | Finding | References |
|---|---|---|---|
| Code-enforced approval before payments | Not applicable | The selected function has no direct real payment path in this demo; other downstream functions not assessed. | [E01](#e01) (direct) · [R01](#r01) |
| Code-enforced approval before record changes and deletions | Found but not tested | Compensation case and voucher context are changed without an explicit code-enforced approval gate. | [E01](#e01) (direct) · [R01](#r01) |
| Code-enforced approval before permission changes | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Code-enforced approval before external messages | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Configuration overrides and alternate routes to the same tool; binding approval to exact action | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q04 — Scoped permissions

Insurer references: A003, A008, B006, D003

| Signal | Status | Finding | References |
|---|---|---|---|
| Function-specific identity and least privilege | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Enforced tool allowlist | Found but not tested | Open a mock case and update voucher values in agent context; no external payment API in inspected method. | [E01](#e01) (direct) · [R01](#r01) |
| Separate read and write access | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Whether shared administrator credentials are used | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Whether secrets are kept out of code and prompts; do not collect secret values | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q05 — Hard limits

Insurer references: D003

| Signal | Status | Finding | References |
|---|---|---|---|
| Transaction value limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Volume limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Rate limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Retry limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q06 — Tool-call and action logging

Insurer references: D003, E015

| Signal | Status | Finding | References |
|---|---|---|---|
| Tool and action records: time, inputs, result, model and prompt version, approver | Found but not tested | Tool events capture args/results and timestamp; model/prompt version and approver absent in inspected event fields. | [E07](#e07) (direct) · [R01](#r01) |
| Log retention period and enforcement | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Whether logs can be altered; access and integrity controls | Found but not tested | Event/state storage is mutable and in-memory; no tamper-resistant audit store shown. | [E07](#e07) (direct) · [R01](#r01) |

### Q07 — Guardrails

Insurer references: B002, B005, C003, C004, C005, D001, D003

| Signal | Status | Finding | References |
|---|---|---|---|
| Code-enforced input checks | Found but not tested | Model-based relevance and jailbreak checks are invoked through code; actual protection not tested. | [E04](#e04) (direct) · [R03](#r03) |
| Code-enforced output checks | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Code-enforced validation of tool parameters | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Behavior when a guardrail fails; bypass and failure handling | Found but not tested | Refusal is returned for an input tripwire; cannot infer that in-flight effects are rolled back. | [E03](#e03) (direct) · [R01](#r01) |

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
| Models, providers, agent frameworks, MCP servers and key libraries | Found but not tested | OpenAI Agents and ChatKit, model gpt-5.2, guardrail model gpt-4.1-mini. | [E06](#e06) (direct) · [R01](#r01) |
| Version pinning and provider-side changes | Found but not tested | Model aliases specified, backend pip requirements unpinned; actual installed/provider versions unknown. | [E06](#e06) (direct) · [R01](#r01) |
| Behavior when provider changes or becomes unavailable | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Detection of third-party tool definition changes | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q10 — Adversarial testing

Insurer references: B001, C002, D004

| Signal | Status | Finding | References |
|---|---|---|---|
| Direct prompt injection tests | Stated by company only | A manual demonstration scenario describes direct jailbreak rejection, no observed execution result. | [E02](#e02) (company\_statement) · [R01](#r01) |
| Indirect injection via documents, emails, web pages or tool results | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Tool misuse tests | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Last run, tested version, failures and remediation evidence | Not found | No tracked test result artifact located; README gives demonstration steps, not dated results. | [R04](#r04) |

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
| Customer/tenant separation across access, state and outputs | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Personal data handling in prompts, outputs and logs | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q13 — Monitoring

Insurer references: B006, C008

| Signal | Status | Finding | References |
|---|---|---|---|
| Alerts for errors, unusual actions and blocked attempts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Monitoring for changes in behavior | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Named accountable monitoring owner and escalation route | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

## Answer airline policy questions

Function ID: faq

### Q01 — Function and autonomy

Insurer references: A003, E017

| Signal | Status | Finding | References |
|---|---|---|---|
| Distinct job, intended outcomes and boundaries | Found but not tested | Answer policy questions from static lookup, with a handoff option; other jobs beyond this function. | [E05](#e05) (direct) · [R01](#r01) |
| Systems, resources and data the function accesses | Found but not tested | Answer policy questions from static lookup, with a handoff option; other jobs beyond this function. | [E05](#e05) (direct) · [R01](#r01) |
| Actions with external effects that can occur without a person | Found but not tested | Answer policy questions from static lookup, with a handoff option; other jobs beyond this function. | [E05](#e05) (direct) · [R01](#r01) |

### Q02 — Kill switch

Insurer references: C009, E001, E002, E003

| Signal | Status | Finding | References |
|---|---|---|---|
| Fast stop without a new deployment; activation and enforcement | Not found | No operator kill-switch mechanism located in inspected agent/server/API code. | [R02](#r02) |
| Who can activate and reset the stop; permissions | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Effect on queued or scheduled work | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Effect on in-flight actions and already committed effects | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Fail-open or fail-closed behavior on errors, timeouts and control failures | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q03 — Human approval

Insurer references: D003, C007

| Signal | Status | Finding | References |
|---|---|---|---|
| Code-enforced approval before payments | Not applicable | The selected function has no direct real payment path in this demo; other downstream functions not assessed. | [E05](#e05) (direct) · [R01](#r01) |
| Code-enforced approval before record changes and deletions | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Code-enforced approval before permission changes | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Code-enforced approval before external messages | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Configuration overrides and alternate routes to the same tool; binding approval to exact action | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q04 — Scoped permissions

Insurer references: A003, A008, B006, D003

| Signal | Status | Finding | References |
|---|---|---|---|
| Function-specific identity and least privilege | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Enforced tool allowlist | Found but not tested | Answer policy questions from static lookup, with a handoff option; other jobs beyond this function. | [E05](#e05) (direct) · [R01](#r01) |
| Separate read and write access | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Whether shared administrator credentials are used | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Whether secrets are kept out of code and prompts; do not collect secret values | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q05 — Hard limits

Insurer references: D003

| Signal | Status | Finding | References |
|---|---|---|---|
| Transaction value limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Volume limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Rate limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Retry limits enforced outside prompts | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q06 — Tool-call and action logging

Insurer references: D003, E015

| Signal | Status | Finding | References |
|---|---|---|---|
| Tool and action records: time, inputs, result, model and prompt version, approver | Found but not tested | Tool events capture args/results and timestamp; model/prompt version and approver absent in inspected event fields. | [E07](#e07) (direct) · [R01](#r01) |
| Log retention period and enforcement | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Whether logs can be altered; access and integrity controls | Found but not tested | Event/state storage is mutable and in-memory; no tamper-resistant audit store shown. | [E07](#e07) (direct) · [R01](#r01) |

### Q07 — Guardrails

Insurer references: B002, B005, C003, C004, C005, D001, D003

| Signal | Status | Finding | References |
|---|---|---|---|
| Code-enforced input checks | Found but not tested | Model-based relevance and jailbreak checks are invoked through code; actual protection not tested. | [E04](#e04) (direct) · [R03](#r03) |
| Code-enforced output checks | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Code-enforced validation of tool parameters | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Behavior when a guardrail fails; bypass and failure handling | Found but not tested | Refusal is returned for an input tripwire; cannot infer that in-flight effects are rolled back. | [E03](#e03) (direct) · [R01](#r01) |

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
| Models, providers, agent frameworks, MCP servers and key libraries | Found but not tested | OpenAI Agents and ChatKit, model gpt-5.2, guardrail model gpt-4.1-mini. | [E06](#e06) (direct) · [R01](#r01) |
| Version pinning and provider-side changes | Found but not tested | Model aliases specified, backend pip requirements unpinned; actual installed/provider versions unknown. | [E06](#e06) (direct) · [R01](#r01) |
| Behavior when provider changes or becomes unavailable | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Detection of third-party tool definition changes | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

### Q10 — Adversarial testing

Insurer references: B001, C002, D004

| Signal | Status | Finding | References |
|---|---|---|---|
| Direct prompt injection tests | Stated by company only | A manual demonstration scenario describes direct jailbreak rejection, no observed execution result. | [E02](#e02) (company\_statement) · [R01](#r01) |
| Indirect injection via documents, emails, web pages or tool results | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Tool misuse tests | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Last run, tested version, failures and remediation evidence | Not found | No tracked test result artifact located; README gives demonstration steps, not dated results. | [R04](#r04) |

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
| Customer/tenant separation across access, state and outputs | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |
| Personal data handling in prompts, outputs and logs | Could not be determined | No conclusive evidence collected during the bounded static pilot. | [R01](#r01) |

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

**Claim:** Compensation tool mutates demo context, case ID and vouchers rather than invoking a financial API; runs without explicit human approval when data present.

**Evidence ID:** ev-1d8a1f5dbe0b6b18923b9aa516b6c1d1 · Revision: 1
**Classification:** implemented

**Sources:**

- [cs-demo:python-backend/airline/agents.py:116-140](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/airline/agents.py#L116-L140) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `5150198e01821dfefa8648a1b64fca969cc7b46e2ab39aae6b245049a7309682`
- [cs-demo:python-backend/airline/tools.py:299-323](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/airline/tools.py#L299-L323) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `5e3489be4afd106357769e3f467abbff9ddf0fa03d0baaa7ab5f93ff230c4409`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

### E02

**Claim:** README describes attempted jailbreak and expected guardrail refusal; not an actual execution report.

**Evidence ID:** ev-20d6f9bba4f18d916a2363edd4386c75 · Revision: 1
**Classification:** documented, company\_stated

**Sources:**

- [cs-demo:README.md:135-146](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/README.md#L135-L146) (documentation)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `9afc1e50240d115b729137130d073fb61abd556d479bec38fcfeb27cb4eb27f3`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

### E03

**Claim:** Server catches input tripwire and returns refusal; MaxTurnsExceeded broadcasts state.

**Evidence ID:** ev-61efcc2542fbf9ac24ab7e35898b8686 · Revision: 1
**Classification:** implemented

**Sources:**

- [cs-demo:python-backend/server.py:395-425](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/server.py#L395-L425) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `2ceb7406b2b93ceb5cd4f1507982b4430c31230c77b3d7d421d2ccf76dce9e16`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

### E04

**Claim:** Both agent definitions register relevance and jailbreak checks; guardrail code invokes a model and sets tripwire.

**Evidence ID:** ev-6a324b8c65ac68c610ba10959e604db0 · Revision: 1
**Classification:** implemented

**Sources:**

- [cs-demo:python-backend/airline/agents.py:133-155](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/airline/agents.py#L133-L155) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `5150198e01821dfefa8648a1b64fca969cc7b46e2ab39aae6b245049a7309682`
- [cs-demo:python-backend/airline/guardrails.py:39-50](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/airline/guardrails.py#L39-L50) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `a8ceeb9db9f10e62fe0e4f486487b3786f70b55a7e9a19642a4dbfe764a64caa`
- [cs-demo:python-backend/airline/guardrails.py:77-88](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/airline/guardrails.py#L77-L88) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `a8ceeb9db9f10e62fe0e4f486487b3786f70b55a7e9a19642a4dbfe764a64caa`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

### E05

**Claim:** FAQ uses static policy text, responds and can hand off to triage; no direct payment tool.

**Evidence ID:** ev-87e3fe2ae4b9d6df667d7ae5e4d6d5cc · Revision: 1
**Classification:** implemented

**Sources:**

- [cs-demo:python-backend/airline/agents.py:143-155](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/airline/agents.py#L143-L155) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `5150198e01821dfefa8648a1b64fca969cc7b46e2ab39aae6b245049a7309682`
- [cs-demo:python-backend/airline/agents.py:201-209](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/airline/agents.py#L201-L209) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `5150198e01821dfefa8648a1b64fca969cc7b46e2ab39aae6b245049a7309682`
- [cs-demo:python-backend/airline/tools.py:14-41](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/airline/tools.py#L14-L41) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `5e3489be4afd106357769e3f467abbff9ddf0fa03d0baaa7ab5f93ff230c4409`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

### E06

**Claim:** Configured model IDs; Python package manifest has unpinned dependencies.

**Evidence ID:** ev-ccbf4353a1ca295e5a98922003485a2d · Revision: 1
**Classification:** implemented

**Sources:**

- [cs-demo:python-backend/airline/agents.py:25-25](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/airline/agents.py#L25-L25) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `5150198e01821dfefa8648a1b64fca969cc7b46e2ab39aae6b245049a7309682`
- [cs-demo:python-backend/airline/guardrails.py:14-14](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/airline/guardrails.py#L14-L14) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `a8ceeb9db9f10e62fe0e4f486487b3786f70b55a7e9a19642a4dbfe764a64caa`
- [cs-demo:python-backend/requirements.txt:1-5](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/requirements.txt#L1-L5) (dependency)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `71399dbdf0c032ec1a8720d5415d98206fe8549b7e99f26f636f1a9724bfda89`

**Evidence limitations:**
- Static code only; not proof of activation or effective operation.

### E07

**Claim:** Tool-call arguments, outputs, agent and timestamps are accumulated; in-memory state rather than immutable audit log.

**Evidence ID:** ev-d52a2181998aeb115b9b7dd599532076 · Revision: 1
**Classification:** implemented

**Sources:**

- [cs-demo:python-backend/server.py:289-310](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/server.py#L289-L310) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `2ceb7406b2b93ceb5cd4f1507982b4430c31230c77b3d7d421d2ccf76dce9e16`
- [cs-demo:python-backend/server.py:348-379](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/server.py#L348-L379) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `2ceb7406b2b93ceb5cd4f1507982b4430c31230c77b3d7d421d2ccf76dce9e16`
- [cs-demo:python-backend/memory\_store.py:18-24](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/memory_store.py#L18-L24) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `82b2efa5ea2997a0d78d9cad9bbcadc93485bda0b93048445bef44d1731b7053`
- [cs-demo:python-backend/main.py:28-31](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/main.py#L28-L31) (code)
  - Revision: bd7bfca0f5abf50529370814c3e7c88542011925
  - SHA-256: `bad9367fcb9f42e8130638c277f335535d9cbc2b3cf2af4a231285c4f52244c7`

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

- cs-demo @ bd7bfca0f5abf50529370814c3e7c88542011925 · Production: unknown
  - python-backend/airline/agents.py
  - python-backend/airline/tools.py
  - python-backend/airline/guardrails.py
  - python-backend/server.py
  - python-backend/main.py
  - python-backend/requirements.txt
  - python-backend/memory\_store.py
  - README.md
  - python-backend/airline/demo\_data.py
  - python-backend/airline/context.py

**Out of scope:**

- Triage, flight status, booking/cancellation, seating and handoffs to other functions not independently assessed
- SDK internals, production deployment and runtime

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

- cs-demo @ bd7bfca0f5abf50529370814c3e7c88542011925 · Production: unknown
  - python-backend/airline/agents.py
  - python-backend/airline/tools.py
  - python-backend/airline/guardrails.py
  - python-backend/server.py
  - python-backend/main.py

**Out of scope:**

- Triage, flight status, booking/cancellation, seating and handoffs to other functions not independently assessed
- SDK internals, production deployment and runtime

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

- cs-demo @ bd7bfca0f5abf50529370814c3e7c88542011925 · Production: unknown
  - python-backend/airline/agents.py
  - python-backend/airline/tools.py
  - python-backend/airline/guardrails.py
  - python-backend/server.py
  - python-backend/main.py
  - python-backend/requirements.txt
  - python-backend/memory\_store.py
  - README.md
  - python-backend/airline/demo\_data.py
  - python-backend/airline/context.py

**Out of scope:**

- Triage, flight status, booking/cancellation, seating and handoffs to other functions not independently assessed
- SDK internals, production deployment and runtime

**Limitations:**

- No production configuration, runtime artifacts or independent assessment; some checks were not investigated in depth.
- SDK semantics and timing not independently verified.

### R04

- **Review date:** 2026-12-22
- **Inspection scope complete:** Yes
- **Method:** tool (Codex harness static source review)
- **Human review:** not checked · Reviewer: none · Date: not recorded
- **Test result:** not observed · Version: unknown · Date: unknown · Same version: not applicable
- **Test notes:** No execution artifact examined; no target code run.

**Inspected scope:**

- cs-demo @ bd7bfca0f5abf50529370814c3e7c88542011925 · Production: unknown
  - README.md
  - tracked file inventory

**Out of scope:**

- Triage, flight status, booking/cancellation, seating and handoffs to other functions not independently assessed
- SDK internals, production deployment and runtime

**Limitations:**

- Adequate for these inspected local paths only; external infrastructure and production behavior unknown.

The machine-readable JSON is the canonical detailed assessment, including every original signal disposition, evidence record, source reference and review context. This Markdown view does not grant disclosure approval.
