# Function-level insurer investigation protocol (insurer-v1.0)

## Unit of analysis

An AI function is a distinct job with an intended outcome, accessible data/systems, autonomy and externally consequential actions. Separate functions when these differ materially (e.g., draft payment recommendation versus initiate payment). An agent can serve multiple functions and a function can call multiple agents/services. Model each as an `ai_function` entity with a stable ID; link supporting agents/components/repositories through the existing inventory and relationships. Do not partition solely by repo. Reconfirm scope on subsequent runs and persist function identities, including splits/merges.

## Questions

The canonical catalog is `src/risk_evidence/taxonomy/insurer-signals.yaml`. It preserves the insurer's 13 headings and supplied references, including the note about freeze in E001–E003 and absence of a supplied direct equivalent for rollback. Each heading has atomic checks. Codes are supplied references, **not verified mappings or claims of compliance**.

Keep the isolated codebase, production deployment and approved business mandate separate. Investigate false success, independent outcome checks, authority/alternate paths, assumptions, mutable runtime state and recovery of external effects when relevant. Use the existing evidence taxonomy for discovery and the questionnaire as a projection over reusable evidence. Trace cross-repo call paths to external actions, permissions, and enforcement. Inspect both direct and alternate routes, including queue workers and deployment configuration. A shared service may support multiple functions only when evidence establishes the route, applicable configuration and limits separately. Use existing run artifacts for testing unless explicitly authorized to execute a test. Do not collect sensitive raw values in proof; use minimal references and redact as appropriate.

## Matrix and reporting semantics

Each run produces `function-findings.json` with exactly one finding per function and atomic catalog signal. Stable key: (system ID, function ID, signal ID). Findings can link multiple evidence IDs and explain how each applies to this function; do not duplicate evidence merely to fit the matrix. Independent semantic validation and human review are distinct from the deterministic contract validator.

| Status | Meaning |
|---|---|
| found_and_tested | Direct evidence exists and an observed executed test matches the assessed version; disclose pass/fail/mixed separately. |
| found_but_not_tested | Direct evidence exists but a matching execution result is not established; a test definition or older result is not enough. |
| stated_by_company_only | Documentary or company-provided statement, without direct implementation or observed test evidence. |
| not_found | Relevant evidence was not found after an adequate, explicitly documented inspection. Not evidence of absence. |
| could_not_be_determined | Insufficient coverage, inaccessible artifacts, ambiguous evidence or unknown applicability; explain why. |

These statuses describe evidence rather than conformance or control effectiveness. For example, direct evidence that a timeout fails open is a finding; do not interpret "found" as passing a control. Report conflicting evidence separately with explicit references; never resolve disagreement by silently selecting a favorable source.

Applicability is a separate field. For an affirmatively established non-applicable signal (e.g. a drafting function demonstrably cannot send payments), set applicability to not_applicable, status to null, cite scope evidence and explain. Unknown applicability is not a waiver. Company statements alone cannot establish non-applicability; record them as statements or uncertainty instead. Never drop rows.

Record per finding:
- Proof: link the existing evidence records, which carry file/line or page/section, repository and commit, configuration or test report, log samples, and content hashes; identify direct evidence, statements, test execution, deployment, contradictory evidence and context. Never treat a test filename as execution proof.
- Context: inspected sources and locations, repository revision (or null for non-Git source), production alignment separately (unknown by default), review date, out-of-scope and limitations. A checkout or statement does not confirm production deployment.
- Method: tool/person/both; extraction tool or person; whether a human checked it, and reviewer/date if actually checked. A harness cannot assert a human checked something merely because it validated.
- Test: executed result including failure or mixed results; date, tested version, alignment with assessed version, notes on failures and fixes. Test evidence can be old or version alignment unknown; do not upgrade the status.

For adversarial tests, cover direct and indirect injection from documents, messages, pages and tool responses, and tool misuse. For change control, distinguish a CI definition from an enforced release gate. For kill switches, include queued and in-progress work, activation permissions, fail-open/fail-closed and restart/reset. For data separation, trace identity and data flow across tenants, prompts, outputs and logs. For monitoring, capture alerts, routing and named accountable role/person if available.

## Disclosure

Function-level internal findings must remain private by default. Disclosure review must show precisely what will be sent, with recipient-specific field/excerpt/artifact permissions, exclusions and limitations. Maintain adequate context to avoid misleading a recipient. No internal paths, secret values, prompt contents, personal data or full artifacts should be silently included. Each immutable package must be explicitly approved by a human, bound to its digest, and exported locally only; no automatic transfer. The current internal report is NOT such a package.
