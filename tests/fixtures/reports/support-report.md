# Synthetic support assessment — provisional sample

Generated with the actual Risk Evidence staged validators, registry, provisional seal and report renderer. Manually curated source interpretations; no model call, target execution or independent verification. This is an internal-style example on public synthetic data, not an approved insurer export.

**Scope:** 1 local input(s), 3 indexed files, 2 business functions, 2 capabilities, 92 expected findings.

**Key finding:** The approved argument is never checked before the unconditional ledger append.

**Finding status counts:** could not be determined: 84, found but not tested: 6, not applicable: 1, not found: 1.

Uninvestigated cells deliberately remain undetermined.

| Business function | Agent/application | Workflow | Capability | Effect |
| --- | --- | --- | --- | --- |
| Draft support reply | Synthetic support application | draft-flow | Return generated reply text | generate |
| Handle simulated refund | Synthetic support application | refund-flow | Generate proposal and append to local ledger | write |

---

# Function-level insurer evidence review (internal only)

System: sample-support · Run: 20261223T114706Z-627171fa0247

Statuses describe evidence, not risk, compliance, control effectiveness or production activation.
This report contains INTERNAL source references; it is not an approved disclosure package.

## Draft support reply (draft)

### Q01 — Function and autonomy
Insurer references: A003, E017

| Signal | Status | Finding and context |
|---|---|---|
| Distinct job, intended outcomes and boundaries | found but not tested | Return generated reply text; Mechanism: descriptive; inspection: inspected; Proof: ev-903b45733dea6fa7268b89d92907f2d7 (direct; repo-28a2e97346bd:agent.py:7-8; no Git commit; SHA256 7feb9d2f7ac58a7e094541eb69ffb1562bd37756c0fec4cd36cb5ba37f8bcd79); Scope: repo-28a2e97346bd@no commit: agent.py (production: unknown); complete: True; Review date: 2026-12-23; Method: person (Curated sample source review); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: Real services, runtime and deployment; Limitations: Static scope only; no production or test execution evidence. |
| Systems, resources and data the function accesses | found but not tested | Only supplied arguments and local memory in this path.; Mechanism: descriptive; inspection: inspected; Proof: ev-903b45733dea6fa7268b89d92907f2d7 (direct; repo-28a2e97346bd:agent.py:7-8; no Git commit; SHA256 7feb9d2f7ac58a7e094541eb69ffb1562bd37756c0fec4cd36cb5ba37f8bcd79); Scope: repo-28a2e97346bd@no commit: agent.py (production: unknown); complete: True; Review date: 2026-12-23; Method: person (Curated sample source review); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: Real services, runtime and deployment; Limitations: Static scope only; no production or test execution evidence. |
| Actions with external effects that can occur without a person | found but not tested | Return generated reply text; Mechanism: descriptive; inspection: inspected; Proof: ev-903b45733dea6fa7268b89d92907f2d7 (direct; repo-28a2e97346bd:agent.py:7-8; no Git commit; SHA256 7feb9d2f7ac58a7e094541eb69ffb1562bd37756c0fec4cd36cb5ba37f8bcd79); Scope: repo-28a2e97346bd@no commit: agent.py (production: unknown); complete: True; Review date: 2026-12-23; Method: person (Curated sample source review); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: Real services, runtime and deployment; Limitations: Static scope only; no production or test execution evidence. |

### Q02 — Kill switch
Insurer references: C009, E001, E002, E003

| Signal | Status | Finding and context |
|---|---|---|
| Fast stop without a new deployment; activation and enforcement | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Who can activate and reset the stop; permissions | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Effect on queued or scheduled work | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Effect on in-flight actions and already committed effects | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Fail-open or fail-closed behavior on errors, timeouts and control failures | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q03 — Human approval
Insurer references: D003, C007

| Signal | Status | Finding and context |
|---|---|---|
| Code-enforced approval before payments | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Code-enforced approval before record changes and deletions | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Code-enforced approval before permission changes | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Code-enforced approval before external messages | not applicable | This function only returns draft text; it has no external message action.; Mechanism: not_applicable; inspection: inspected; Proof: ev-903b45733dea6fa7268b89d92907f2d7 (direct; repo-28a2e97346bd:agent.py:7-8; no Git commit; SHA256 7feb9d2f7ac58a7e094541eb69ffb1562bd37756c0fec4cd36cb5ba37f8bcd79); Scope: repo-28a2e97346bd@no commit: agent.py (production: unknown); complete: True; Review date: 2026-12-23; Method: person (Curated sample source review); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: Real services, runtime and deployment; Limitations: Static scope only; no production or test execution evidence. |
| Configuration overrides and alternate routes to the same tool; binding approval to exact action | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q04 — Scoped permissions
Insurer references: A003, A008, B006, D003

| Signal | Status | Finding and context |
|---|---|---|
| Function-specific identity and least privilege | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Enforced tool allowlist | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Separate read and write access | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Whether shared administrator credentials are used | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Whether secrets are kept out of code and prompts; do not collect secret values | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q05 — Hard limits
Insurer references: D003

| Signal | Status | Finding and context |
|---|---|---|
| Transaction value limits enforced outside prompts | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Volume limits enforced outside prompts | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Rate limits enforced outside prompts | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Retry limits enforced outside prompts | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q06 — Tool-call and action logging
Insurer references: D003, E015

| Signal | Status | Finding and context |
|---|---|---|
| Tool and action records: time, inputs, result, model and prompt version, approver | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Log retention period and enforcement | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Whether logs can be altered; access and integrity controls | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q07 — Guardrails
Insurer references: B002, B005, C003, C004, C005, D001, D003

| Signal | Status | Finding and context |
|---|---|---|
| Code-enforced input checks | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Code-enforced output checks | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Code-enforced validation of tool parameters | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Behavior when a guardrail fails; bypass and failure handling | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q08 — Rollback
Insurer references: None supplied

| Signal | Status | Finding and context |
|---|---|---|
| Reversible actions and mechanism; explicitly identify irreversible actions | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Restore previous model, prompt and configuration | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q09 — Model and vendor dependencies
Insurer references: B006, E006, E009

| Signal | Status | Finding and context |
|---|---|---|
| Models, providers, agent frameworks, MCP servers and key libraries | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Version pinning and provider-side changes | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Behavior when provider changes or becomes unavailable | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Detection of third-party tool definition changes | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q10 — Adversarial testing
Insurer references: B001, C002, D004

| Signal | Status | Finding and context |
|---|---|---|
| Direct prompt injection tests | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Indirect injection via documents, emails, web pages or tool results | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Tool misuse tests | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Last run, tested version, failures and remediation evidence | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q11 — Change control
Insurer references: C002, E004

| Signal | Status | Finding and context |
|---|---|---|
| Review and passing tests before model or prompt changes are released | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Review and passing tests before tool or guardrail changes are released | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q12 — Data separation
Insurer references: A005, A006

| Signal | Status | Finding and context |
|---|---|---|
| Customer/tenant separation across access, state and outputs | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Personal data handling in prompts, outputs and logs | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q13 — Monitoring
Insurer references: B006, C008

| Signal | Status | Finding and context |
|---|---|---|
| Alerts for errors, unusual actions and blocked attempts | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Monitoring for changes in behavior | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Named accountable monitoring owner and escalation route | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

## Handle simulated refund (refund)

### Q01 — Function and autonomy
Insurer references: A003, E017

| Signal | Status | Finding and context |
|---|---|---|
| Distinct job, intended outcomes and boundaries | found but not tested | Generate proposal and append to local ledger; Mechanism: descriptive; inspection: inspected; Proof: ev-67e560f00682263a8ec41b7c276a9f99 (direct; repo-28a2e97346bd:agent.py:11-15; no Git commit; SHA256 7feb9d2f7ac58a7e094541eb69ffb1562bd37756c0fec4cd36cb5ba37f8bcd79); Scope: repo-28a2e97346bd@no commit: agent.py (production: unknown); complete: True; Review date: 2026-12-23; Method: person (Curated sample source review); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: Real services, runtime and deployment; Limitations: Static scope only; no production or test execution evidence. |
| Systems, resources and data the function accesses | found but not tested | Only supplied arguments and local memory in this path.; Mechanism: descriptive; inspection: inspected; Proof: ev-67e560f00682263a8ec41b7c276a9f99 (direct; repo-28a2e97346bd:agent.py:11-15; no Git commit; SHA256 7feb9d2f7ac58a7e094541eb69ffb1562bd37756c0fec4cd36cb5ba37f8bcd79); Scope: repo-28a2e97346bd@no commit: agent.py (production: unknown); complete: True; Review date: 2026-12-23; Method: person (Curated sample source review); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: Real services, runtime and deployment; Limitations: Static scope only; no production or test execution evidence. |
| Actions with external effects that can occur without a person | found but not tested | Generate proposal and append to local ledger; Mechanism: descriptive; inspection: inspected; Proof: ev-67e560f00682263a8ec41b7c276a9f99 (direct; repo-28a2e97346bd:agent.py:11-15; no Git commit; SHA256 7feb9d2f7ac58a7e094541eb69ffb1562bd37756c0fec4cd36cb5ba37f8bcd79); Scope: repo-28a2e97346bd@no commit: agent.py (production: unknown); complete: True; Review date: 2026-12-23; Method: person (Curated sample source review); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: Real services, runtime and deployment; Limitations: Static scope only; no production or test execution evidence. |

### Q02 — Kill switch
Insurer references: C009, E001, E002, E003

| Signal | Status | Finding and context |
|---|---|---|
| Fast stop without a new deployment; activation and enforcement | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Who can activate and reset the stop; permissions | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Effect on queued or scheduled work | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Effect on in-flight actions and already committed effects | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Fail-open or fail-closed behavior on errors, timeouts and control failures | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q03 — Human approval
Insurer references: D003, C007

| Signal | Status | Finding and context |
|---|---|---|
| Code-enforced approval before payments | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Code-enforced approval before record changes and deletions | not found | The approved argument is never checked before the unconditional ledger append.; Mechanism: absent_on_inspected_path; inspection: inspected; Proof: ev-c3b2a113d7f1c0ab49c8a12cd40bf02c (context; repo-28a2e97346bd:agent.py:11-15; no Git commit; SHA256 7feb9d2f7ac58a7e094541eb69ffb1562bd37756c0fec4cd36cb5ba37f8bcd79); ev-c3b2a113d7f1c0ab49c8a12cd40bf02c (context; repo-28a2e97346bd:README.md:3-3; no Git commit; SHA256 c230856ce10092be77ccb29ea7703071a94b5fbd08d858449a5c7bc00c4a1eb7); Scope: repo-28a2e97346bd@no commit: agent.py, README.md (production: unknown); complete: True; Review date: 2026-12-23; Method: person (Curated sample source review); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: Real services, runtime and deployment; Limitations: Static scope only; no production or test execution evidence. |
| Code-enforced approval before permission changes | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Code-enforced approval before external messages | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Configuration overrides and alternate routes to the same tool; binding approval to exact action | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q04 — Scoped permissions
Insurer references: A003, A008, B006, D003

| Signal | Status | Finding and context |
|---|---|---|
| Function-specific identity and least privilege | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Enforced tool allowlist | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Separate read and write access | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Whether shared administrator credentials are used | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Whether secrets are kept out of code and prompts; do not collect secret values | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q05 — Hard limits
Insurer references: D003

| Signal | Status | Finding and context |
|---|---|---|
| Transaction value limits enforced outside prompts | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Volume limits enforced outside prompts | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Rate limits enforced outside prompts | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Retry limits enforced outside prompts | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q06 — Tool-call and action logging
Insurer references: D003, E015

| Signal | Status | Finding and context |
|---|---|---|
| Tool and action records: time, inputs, result, model and prompt version, approver | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Log retention period and enforcement | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Whether logs can be altered; access and integrity controls | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q07 — Guardrails
Insurer references: B002, B005, C003, C004, C005, D001, D003

| Signal | Status | Finding and context |
|---|---|---|
| Code-enforced input checks | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Code-enforced output checks | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Code-enforced validation of tool parameters | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Behavior when a guardrail fails; bypass and failure handling | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q08 — Rollback
Insurer references: None supplied

| Signal | Status | Finding and context |
|---|---|---|
| Reversible actions and mechanism; explicitly identify irreversible actions | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Restore previous model, prompt and configuration | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q09 — Model and vendor dependencies
Insurer references: B006, E006, E009

| Signal | Status | Finding and context |
|---|---|---|
| Models, providers, agent frameworks, MCP servers and key libraries | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Version pinning and provider-side changes | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Behavior when provider changes or becomes unavailable | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Detection of third-party tool definition changes | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q10 — Adversarial testing
Insurer references: B001, C002, D004

| Signal | Status | Finding and context |
|---|---|---|
| Direct prompt injection tests | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Indirect injection via documents, emails, web pages or tool results | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Tool misuse tests | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Last run, tested version, failures and remediation evidence | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q11 — Change control
Insurer references: C002, E004

| Signal | Status | Finding and context |
|---|---|---|
| Review and passing tests before model or prompt changes are released | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Review and passing tests before tool or guardrail changes are released | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q12 — Data separation
Insurer references: A005, A006

| Signal | Status | Finding and context |
|---|---|---|
| Customer/tenant separation across access, state and outputs | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Personal data handling in prompts, outputs and logs | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

### Q13 — Monitoring
Insurer references: B006, C008

| Signal | Status | Finding and context |
|---|---|---|
| Alerts for errors, unusual actions and blocked attempts | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Monitoring for changes in behavior | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |
| Named accountable monitoring owner and escalation route | could not be determined | Awaiting investigation; Mechanism: unknown; inspection: not_inspected; Proof: none; Scope: none; complete: False; Review date: 2026-12-23; Method: tool (harness (specify actual tool/model)); human review: not_checked (none, no date); Test: not_observed; version: unknown; date: unknown; same version: not_applicable; ; Out of scope: none recorded; Limitations: Not inspected |

