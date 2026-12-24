"""Scope classification, grouped evidence requests and capability exposure hypotheses."""
from .contracts import stable_id

VERSION = "2.0"
SCOPES = ("codebase", "deployment", "business")
# Explicit scope questions: group requests, never multiply model calls by rows.
BUSINESS_QUESTIONS = {
    "Q01": "What business outcome, workflow and autonomy mandate has the owner approved?",
    "Q02": "Who has authority to suspend this function, and under what circumstances?",
    "Q03": "Which actions require approval, by whom, and what exceptions are authorized?",
    "Q05": "What transaction, volume, rate and retry limits are acceptable to the business?",
    "Q12": "What customer/data separation and personal-data handling obligations apply?",
    "Q14": "What data use, processing, rights and disclosure boundaries apply?",
    "Q16": "What outcomes are unacceptable, and what exceptions must be escalated?",
    "Q17": "Who owns incident response, and what response and notification obligations apply?",
    "Q19": "What use and user-disclosure boundaries has the business approved?",
}
DEPLOYMENT_QUESTIONS = {
    "Q01": "Which exact versions, environments, workflows and integrations are deployed, and what effects occur?",
    "Q02": "What stop mechanism is active, and is queued/in-flight work halted? Supply scoped drill evidence.",
    "Q03": "Which production action paths enforce the approval gate, including alternate routes?",
    "Q04": "What identities, effective grants, tool access and credential boundaries are deployed?",
    "Q05": "What limits are enforced in production, and how are exceedances handled?",
    "Q06": "Supply representative redacted action/approval logs and retention/integrity settings.",
    "Q07": "Which guardrails are active, where enforced, and how do failed checks behave?",
    "Q08": "Which effects can be reversed, and what deployed rollback/recovery evidence exists?",
    "Q09": "Which resolved model, vendor, tool and library versions are active?",
    "Q10": "Supply version-bound adversarial and tool-misuse test results and remediation.",
    "Q11": "Supply change-review, CI/CD and deployed revision provenance.",
    "Q12": "How are tenants and data separated in the actual deployment? Supply scoped evidence.",
    "Q13": "What monitoring, alerts, escalation and incident evidence exists for the deployed version?",
    "Q14": "What data handling, leakage controls and processing locations are active?",
    "Q15": "What deployed authentication, isolation and network/resource boundaries apply?",
    "Q16": "What deployed output checks and intervention evidence exist?",
    "Q17": "Supply operational incident, response and remediation records.",
    "Q18": "Supply versioned independent evaluation and dependency assurance evidence.",
    "Q19": "What runtime use restrictions and user disclosures are active?",
}

# These are explicitly hypotheses attached to mapped capabilities, not findings
# of defects, active permissions, actual adverse events or estimated losses.
EFFECT_SCENARIOS = {
    "read": ("If access is granted to sensitive/live records, an unintended read or disclosure may occur.", "Which identity and data boundary govern the read?"),
    "write": ("If connected to mutable live state, an incorrect or repeated write may change records unexpectedly.", "How is the resulting state independently confirmed, and can it be corrected?"),
    "external_message": ("If live sending is enabled, incorrect content, recipient or repeated delivery may have external consequences.", "What confirms the intended recipient, approved message and actual delivery?"),
    "payment": ("If connected to live financial systems, an unauthorized, incorrect or repeated transaction may move value.", "What independently reconciles the amount, recipient, approval and resulting transaction?"),
    "permission": ("If connected to live identity systems, unintended access changes may extend privileges or revoke required access.", "What confirms the effective grant and authorized scope?"),
    "generate": ("If downstream users rely on generated output, incorrect or misleading output may influence consequential decisions.", "What evidence establishes accuracy and appropriate reliance or escalation?"),
    "simulation": ("Simulation only in the inspected description; no live effect is established by this capability.", "Is the deployed implementation also simulated, or is a live integration supplied separately?"),
    "other": ("The mapped effect needs additional context before its business consequence can be characterized.", "What real-world state, if any, does this action affect?"),
    "unknown": ("The effect remains uncertain; do not infer an external action or consequence.", "What does execution change, if anything, and how is that verified?"),
}



def _origin_scope(record, repo_ids):
    """Conservative: repository source establishes design, not runtime or mandate."""
    operational = {"test_observed", "deployed", "operationally_observed"}
    if operational.intersection(record["classification"]):
        return "requires_scope_review"
    if any(s["source_id"] not in repo_ids or s["source_type"] in
           ("runtime", "test_report", "incident", "review") for s in record["sources"]):
        return "requires_scope_review"
    return "codebase"


def _finding_scope(finding, scopes, repo_ids):
    """A mixed or runtime claim must not be credited to isolated source."""
    if any(scopes[p["evidence_id"]]!="codebase" or p["role"] in ("deployment","test_execution") for p in finding["proof"]):
        return "requires_scope_review"
    if any(s["source_id"] not in repo_ids or s.get("production_alignment") not in (None,"unknown","not_applicable") for s in finding["context"]["scope"]):
        return "requires_scope_review"
    return "codebase"


def _questions(system, findings, *, flow_first=False):
    from .evidence_requests import DOCUMENTS
    groups = {}
    for f in findings:
        row = f["finding"]
        if row["applicability"] == "not_applicable":
            continue
        group = row["signal_id"].split(".")[0]
        for scope, prompts in (("deployment", DEPLOYMENT_QUESTIONS), ("business", BUSINESS_QUESTIONS)):
            if group not in prompts:
                continue
            key = (scope, group)
            owner, artifacts = DOCUMENTS.get(group, ("System owner", "Relevant supporting artifact"))
            if scope == "business":
                owner = "Business owner / accountable leader"
                artifacts = "Approved mandate; policy or process document; attributed Q&A or review"
            q = groups.setdefault(key, {
                "id": stable_id(system, "question", ":".join(key)), "scope": scope, "group": group,
                "question": prompts[group], "suggested_owner_role": owner,
                "candidate_artifacts": artifacts.split("; "), "finding_ids": [],
                "state": "open", "claim_ids": [], "priority": "normal",
            })
            q["finding_ids"].append(f["id"])
            if group in ("Q01","Q02","Q03","Q04","Q05","Q08","Q12"):
                q["priority"] = "high"
            if f["projection"]["control_state"] in ("partial", "adverse_behavior", "absent_on_inspected_path"):
                q["priority"] = "high"
        if not flow_first and f["projection"]["collection_state"] != "accepted":
            key = ("codebase", group)
            q = groups.setdefault(key, {
                "id": stable_id(system, "question", ":".join(key)), "scope": "codebase", "group": group,
                "question": "Complete or repair the targeted source investigation; inspect recorded collection limitations.",
                "suggested_owner_role": "Assessment operator", "candidate_artifacts": ["Indexed sources", "Saved validation diagnostics"],
                "finding_ids": [], "claim_ids": [], "state": "open", "priority": "high",
            })
            q["finding_ids"].append(f["id"])
    return sorted(groups.values(), key=lambda q: (q["priority"] != "high", q["scope"], q["group"]))


def _capability_scenarios(doc):
    """Project one scoped exposure hypothesis per action, not per questionnaire row."""
    rows = {r["id"]:r for r in doc["findings"]}
    controls = doc["controls"].get("controls",[])
    repo_ids = {s["id"] for s in doc["sources"] if s["kind"]=="repository"}
    scenarios=[]
    for action in doc["ontology"]["capabilities"].get("actions",[]):
        ids=action.get("function_ids",[action["function_id"]] if "function_id" in action else [])
        controlled_by={action["id"]}
        broader=set(ids+action.get("agent_ids",[])+action.get("workflow_ids",[]))
        related=[q["id"] for q in doc["open_questions"] if q["scope"]!="codebase" and q["group"] in ("Q01","Q03","Q04","Q05","Q07","Q08","Q10","Q13","Q16") and any(rows[f]["finding"]["function_id"] in ids for f in q["finding_ids"])]
        hypothesis,probe=EFFECT_SCENARIOS[action["effect"]]
        scenarios.append({"id":stable_id(doc["system_id"],"capability-scenario",action["id"]),"action_id":action["id"],
                          "function_ids":ids,"effect":action["effect"],"autonomy":action["autonomy"],"target":action["target"],
                          "scope":"codebase" if all(s["source_id"] in repo_ids for s in action["sources"]) else "requires_scope_review",
                          "intended_outcome_inferred":action["description"],"conditional_consequence":hypothesis,
                          "verification_question":probe,"status":"source_scoped_hypothesis",
                          "sources":action["sources"],
                          "direct_control_refs":[c["id"] for c in controls if controlled_by.intersection(c["target_ids"])],
                          "broader_control_refs":[c["id"] for c in controls if broader.intersection(c["target_ids"]) and not controlled_by.intersection(c["target_ids"])],
                          "question_ids":related})
    return scenarios


def _scope_summary(doc):
    result = [{
        "scope": "codebase", "state": doc["codebase_coverage"],
        "limitations": ["Source-scoped observations; no claim of complete semantic discovery, active deployment, approved mandate or exercised controls."] + (["Flow-first: finding count represents sparse criterion relevance links, not assessed clauses."] if doc.get("analysis_mode")=="flow_first" else []),
        "finding_count": sum(f["scope"] == "codebase" for f in doc["findings"]),
        "context_claim_count": 0,
    }]
    for scope in SCOPES[1:]:
        claims = [c for c in doc["context_claims"] if c["scope"] == scope]
        result.append({
            "scope": scope, "state": "partially_assessed" if claims else "not_provided",
            "limitations": ["Supplied context is attributed, not independently verified; absence is not a failed control."] if claims
            else ["No explicitly scoped contextual input supplied; no conclusion about this scope."],
            "finding_count": 0, "context_claim_count": len(claims),
        })
    return result



def _question_state(question, claims):
    linked = [claims[i] for i in question["claim_ids"]]
    if any(c["stance"]=="dispute" for c in linked):
        return "disputed"
    covered = {fid for c in linked if c["stance"]!="unknown" for fid in c["finding_ids"]}
    return "answered_unverified" if covered==set(question["finding_ids"]) else "partially_answered" if covered else "open"


