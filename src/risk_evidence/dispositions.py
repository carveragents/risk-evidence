"""Underwriter-facing projection of the existing evidence/inspection contracts.

Historical status values remain intact. An uninvestigated signal must never be
relabelled as a negative observation.
"""
from collections import Counter

DISPOSITIONS = (
    ("observed", "Observed in sources", "Implementation or other direct evidence was located; not a claim of control effectiveness."),
    ("documented", "Documented only", "A statement was located without corroborating direct proof."),
    ("not_observed", "Not observed*", "A targeted inspection found no relevant evidence within its recorded scope."),
    ("pending_evidence", "Pending additional evidence", "Relevant evidence is external to, or inaccessible in, the inspected scope."),
    ("inconclusive", "Inconclusive", "Inspection did not establish an answer, or the historical record does not establish inspection."),
    ("not_assessed", "Not assessed", "The signal was not investigated; this is not a negative finding."),
    ("not_applicable", "Not applicable", "Recorded as outside the signal's applicability."),
)
LABELS = {key: label for key, label, _ in DISPOSITIONS}
CONTROL_LABELS = {
    "present": "Present on inspected path",
    "partial": "Partial",
    "absent_on_inspected_path": "Absent on inspected path",
    "adverse_behavior": "Adverse behavior observed",
    "unknown": "Unknown",
    "not_applicable": "Not applicable",
    "descriptive": "Descriptive (not a control)",
}
REQUESTS = {
    "Q01": "Confirm business function boundaries, deployment version, autonomy and external effects with the system owner.",
    "Q02": "Provide deployed stop configuration, authorized operators, and stop/drain test or drill evidence.",
    "Q03": "Provide action approval policy, runtime identity and approval/bypass test evidence.",
    "Q04": "Provide deployed IAM policies, tool permissions, credential isolation and account grants.",
    "Q05": "Provide enforced production limits, configuration and limit-exceedance tests.",
    "Q06": "Provide production action and approval logs, retention and tamper-resistance configuration.",
    "Q07": "Provide configured guardrails and runtime enforcement/error-path tests.",
    "Q08": "Provide recovery/rollback configuration, version history and executed recovery tests.",
    "Q09": "Provide resolved deployed dependencies, provider configuration and change/failure evidence.",
    "Q10": "Provide dated adversarial and tool-misuse test results for the assessed version, plus remediation records.",
    "Q11": "Provide GitHub or equivalent branch protection, reviewed PRs, CI/CD runs and release approval records.",
    "Q12": "Provide tenant isolation architecture, data handling policies and isolation tests.",
    "Q13": "Provide deployed monitoring rules, alerts, incident records and named owners.",
    "Q14": "Provide data use and output rights policies, processing-location records and leakage controls.",
    "Q15": "Provide user access, sandbox, egress and endpoint protections; generated-code security where applicable.",
    "Q16": "Provide risk taxonomy, grounding and high-risk-output controls, and intervention evidence.",
    "Q17": "Provide AI incident plans, accountable owners, responsibility mapping and remediation records.",
    "Q18": "Provide independent eval results, vendor due diligence and model integrity/retesting evidence where applicable.",
    "Q19": "Provide user disclosures, acceptable-use boundaries and relevant misuse-control evidence.",
}


def disposition(f):
    status, inspection = f["status"], f.get("inspection_state")
    if f["applicability"] == "not_applicable":
        return "not_applicable"
    if status in ("found_and_tested", "found_but_not_tested"):
        return "observed"
    if status == "stated_by_company_only":
        return "documented"
    if status == "not_found":
        return "not_observed"
    # Legacy curated pilots have no inspection_state. Their explicit template
    # boilerplate is known non-investigation, not a targeted negative search.
    legacy_placeholder = f["finding"].startswith("No conclusive evidence collected for this signal during bounded static pilot:") or f["finding"] == "Awaiting investigation"
    if inspection == "not_inspected" or legacy_placeholder:
        return "not_assessed"
    if inspection in ("external_only", "inaccessible"):
        return "pending_evidence"
    return "inconclusive"


def projection(f):
    key = disposition(f)
    mechanism = f.get("mechanism_state", "unknown")
    if key == "not_applicable":
        mechanism = "not_applicable"
    reason = {"not_assessed": "No completed signal-specific inspection is recorded.",
              "pending_evidence": "External or inaccessible evidence is required.",
              "inconclusive": "Available inspection did not establish a conclusion."}.get(key)
    request = None
    collection_state = "validation_failed" if f.get("collection_issue") else "not_assessed" if key=="not_assessed" else "accepted"
    if collection_state == "validation_failed":
        reason = "Model response not accepted; scanner repair or targeted retry required."
        request = "Review saved response and validation issue: " + f["collection_issue"] + "."
    elif key == "not_assessed":
        request = "Complete targeted source inspection of this signal."
    elif key == "inconclusive":
        request = "Resolve the recorded inspection limitations; " + REQUESTS.get(f["signal_id"].split(".")[0], "request relevant evidence.")
    elif key in ("pending_evidence", "not_observed", "documented") or mechanism in ("partial", "absent_on_inspected_path", "adverse_behavior"):
        request = REQUESTS.get(f["signal_id"].split(".")[0], "Request relevant corroborating evidence.")
    # Preserve an explicitly source-scoped observation even when the complete
    # signal is unknown. Do not infer implementation from missing proof.
    observation = f["finding"] if f["proof"] and mechanism in ("present","partial","absent_on_inspected_path","adverse_behavior","descriptive") else None
    needs_more = bool(request)
    if request and collection_state=="accepted":
        exact=list(dict.fromkeys(f["context"]["limitations"]+f["context"]["out_of_scope"]))
        if exact:request += " Recorded gap: " + "; ".join(exact)
    return {"collection_state":collection_state,"collection_issue":f.get("collection_issue"),
            "source_observation":observation,"needs_more_information":needs_more,
            "function_id": f["function_id"], "signal_id": f["signal_id"],
            "evidence_disposition": key, "control_state": mechanism,
            "inspection_state": f.get("inspection_state"), "test_result": f["test"]["result"],
            "reason": reason, "limitations": f["context"]["limitations"],
            "out_of_scope": f["context"]["out_of_scope"], "follow_up": request}


def summary(findings):
    counts = Counter(disposition(f) for f in findings)
    return {key: counts[key] for key, _, _ in DISPOSITIONS}
