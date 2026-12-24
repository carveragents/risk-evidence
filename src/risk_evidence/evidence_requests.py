"""Deterministic document requests; never infer an owner, control or deployment."""
from .dispositions import projection

# These are suggested sources to obtain, not claims that the artifact exists.
DOCUMENTS = {
 "Q01": ("System owner / product engineering", "PRD; architecture and integration inventory; deployment manifest"),
 "Q02": ("Operations / incident response", "Stop and queue-drain runbook; deployed stop configuration; drill results"),
 "Q03": ("Workflow owner / engineering", "Approval policy; workflow and integration diagrams; approval and bypass test results"),
 "Q04": ("Security / IAM", "Workload identities; effective IAM grants; tool permissions; redacted secret-management records"),
 "Q05": ("Operations / workflow owner", "Enforced transaction, rate, volume and retry settings; limit-exceedance tests"),
 "Q06": ("Security / operations", "Redacted action/approval logs; logging architecture; retention and integrity configuration"),
 "Q07": ("Agent engineering / security", "Guardrail configuration; parameter schemas; enforcement and error-path tests"),
 "Q08": ("Operations / release engineering", "Recovery runbook; model and prompt history; rollback exercise results"),
 "Q09": ("Platform engineering / procurement", "SBOM and lockfiles; resolved model/tool inventory; provider configuration and change records"),
 "Q10": ("Security testing", "Versioned adversarial eval report; test suite; failure/remediation records"),
 "Q11": ("Release engineering", "Branch protection; PR reviews; CI results; release/deployment provenance"),
 "Q12": ("Privacy / security", "Data-flow and tenant-isolation architecture; PII policy; isolation tests"),
 "Q13": ("Operations / monitoring owner", "Alert rules and history; behavior baselines; owner/on-call and escalation records"),
 "Q14": ("Privacy / legal / security", "Data processing agreement; input/output data policies; data-flow and residency records; leakage tests"),
 "Q15": ("Security / infrastructure", "Authentication and user/admin grants; sandbox/egress configuration; endpoint and generated-code security tests"),
 "Q16": ("Product risk / agent engineering", "Risk taxonomy; grounding and refusal specifications; output and intervention evals"),
 "Q17": ("Operations / risk owner", "Incident response plan; responsibility matrix; complaint and corrective-action records"),
 "Q18": ("Security assurance / procurement", "Independent evaluation reports; vendor assessments; model provenance, license and retest results if applicable"),
 "Q19": ("Product / trust and safety", "User-facing disclosures; acceptable-use policy; misuse guardrails and applicable test results"),
}


def requests(findings):
    """Group by question and owner, retain each affected function/signal and exact gaps."""
    groups={}
    for f in findings:
        p=projection(f)
        if not p["follow_up"]:continue
        group=f["signal_id"].split(".")[0]
        internal=p["collection_state"]!="accepted"
        kind="scanner_follow_up" if internal else "additional_evidence"
        owner,artifacts=("Assessment operator","Saved model response; indexed sources; validation diagnostics") if internal else DOCUMENTS.get(group,("System owner","Relevant source or operational artifact"))
        key=(kind,group)
        item=groups.setdefault(key,{"request_id":f"{kind}:{group}","kind":kind,"question_group":group,"suggested_owner_role":owner,"candidate_artifacts":artifacts.split("; "),"acceptance_criteria":"Resolve the specific signal with validated, function-scoped source anchors." if internal else "Provide evidence scoped to the affected function, assessed revision or deployed version, with dates and provenance; distinguish policy, implementation and executed results.","affected_findings":[]})
        item["affected_findings"].append({"function_id":f["function_id"],"signal_id":f["signal_id"],"reason":p["reason"],"collection_issue":f.get("collection_issue"),"requested_information":p["follow_up"],"recorded_limitations":p["limitations"],"out_of_scope":p["out_of_scope"]})
    return [groups[k] for k in sorted(groups)]
