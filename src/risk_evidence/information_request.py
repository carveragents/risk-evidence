"""Targeted follow-up from selected source-backed hypotheses and inquiries, not a fresh questionnaire.

Requests do not assert a missing or ineffective control. Preserve the question
and finding references for contextual refinement; unlinked risks are still
requestable and can be answered through an attributed offline response.
"""
from collections import defaultdict
from .contracts import stable_id, validate
from .findings_markdown import plain
from .security import reject_secrets

GUIDANCE = [
    "For each request, respond with the request ID, accountable owner, date, relevant workflow, environment and deployed revision (where applicable).",
    "Supply a redacted artifact or link with the relevant section/record, or an attributed written answer. If unavailable or not applicable, state why.",
    "Do not provide API keys, credentials, customer personal data or unrestricted production logs. Partial answers are welcome; disclosure and verification remain separate.",
]

BASELINE = [
    ("deployment-scope", "deployment", "Which environments, versions and live integrations implement the identified workflows? Distinguish simulated and real-world effects.",
     "Establish the actual deployment boundary before relying on any isolated-codebase observation.",
     "System owner / product engineering", ["Architecture and integration inventory", "Deployment manifest with version/commit and environment", "Relevant deployment code or redacted configuration"], "Q01"),
    ("deployment-permissions", "deployment", "For each deployed workflow, which agent, service and tool identities are used, and what effective data, tool and system permissions do they have? Include shared credentials, delegated access and alternate execution paths where applicable.",
     "Source-level checks do not establish the effective grants or credential boundaries in an environment.",
     "Deployment owner / identity and access management", ["Redacted effective IAM and service-account grants", "Agent and tool identity inventory", "Tool allowlist and credential ownership"], "Q04"),
    ("deployment-approval", "deployment", "Which deployed consequential actions require human approval, who may approve them, and where is approval enforced? Include alternate paths and action binding; identify actions or workflows for which approval is not applicable.",
     "An approval gate visible in source may be disabled, bypassed or limited to different actions in deployment.",
     "Workflow owner / deployment engineering", ["Redacted approval policy and deployed configuration", "Action-bound approval and alternate-path evidence", "Authorized approver matrix"], "Q03"),
    ("deployment-stop", "deployment", "How can an authorized operator stop and reset each deployed workflow without a release, and what happens to new, queued and in-progress work? Include timeout and failure behavior, and identify where a stop is not applicable or unavailable.",
     "A source-visible stop does not establish that it is active or effective for work already underway.",
     "Operations owner / incident response", ["Deployed stop configuration and operator runbook", "Dated stop, queue and in-progress drill results", "Stop and reset authority matrix"], "Q02"),
    ("deployment-control-verification", "deployment", "Which guardrails are active in each deployed workflow and environment, where are they enforced, and what recent revision- and configuration-bound test or operational evidence shows their behavior, including failures and bypass attempts?",
     "A control identified in code is not proof that it is active or effective in a deployed environment.",
     "Deployment owner / quality engineering", ["Deployed guardrail configuration", "Versioned control test results", "Redacted operational evidence and exception records"], "Q07"),
    ("business-mandate", "business", "Confirm the approved business outcomes, authority boundaries, escalation rules and acceptable operating limits for the identified functions. Which obligations or material decisions depend on them, and what frequency, impact and recovery limits make a failure material?",
     "Code describes possible behavior, not the business mandate, accountability or tolerance for loss.",
     "Business owner / accountable leader", ["Approved PRD or workflow mandate", "Authority and escalation policy", "Attributed owner review"], "Q01"),
    ("change-history", "deployment", "Provide a representative recent change to a model, prompt, tool or control, with its review, test results and deployed revision. Identify the owner and cadence for ongoing evidence review.",
     "Establish change provenance for later scans; a source snapshot cannot establish release approval or control drift.",
     "Release engineering / system owner", ["Redacted PR and review records", "CI/CD run and release provenance", "Change-control policy or monitoring cadence"], "Q11"),
]

# A small deterministic set of artifact-specific prompts for historical
# questionnaire findings. New flow-first risks retain their own specific
# follow-up from the source investigation. These are requests, not claims.
TARGETED = {
    "Q07.outputs": ("Provide redacted traces of successful and failed actions showing the intended outcome, returned success message, actual resulting state and how mismatches are detected or corrected.", ["Redacted action/response and resulting-state traces","Outcome reconciliation or mismatch tests"]),
    "Q03.record_changes": ("Provide approval and bypass-test evidence showing that the exact record change, deletion or cancellation is bound to the authorized approver and action parameters.", ["Redacted action-bound approval trace","Approval and alternate-route tests"]),
    "Q09.tool_definition_drift": ("Provide versioned tool definitions and evidence of detecting or reviewing changed tool schemas or behavior, including third-party tools where used.", ["Tool definition/version inventory","Change-detection or change-review record"]),
    "Q05.transaction_value": ("Confirm whether a deployed action can move money or other value. If so, provide the authorized transaction caps and evidence of enforcement and limit-exceedance behavior; otherwise explain why not applicable.", ["Business transaction authority/cap","Runtime limit configuration","Limit-exceedance test"]),
    "Q04.read_write": ("Provide effective read versus write grants for each relevant agent/tool identity, including alternate write paths and the credential boundary.", ["Redacted effective IAM grants","Tool permission and identity inventory"]),
    "Q02.stop_without_release": ("Provide the deployed operator stop mechanism and most recent drill demonstrating its effect on queued and in-progress work, including authority to activate and reset it.", ["Stop/queue-drain runbook","Deployed stop configuration","Dated drill result"]),
    "Q06.tamper_resistance": ("Provide redacted action/audit records and evidence of log write, deletion, retention and integrity controls, including who can alter or remove records.", ["Redacted action log","Log access, retention and integrity settings"]),
    "Q13.alerts": ("Provide configured alerts and representative records for errors, blocked attempts, unusual actions or behavioral changes, including the assigned responder and escalation path.", ["Alert rule and redacted alert sample","On-call/escalation ownership"]),
}

def _uniq(items):
    return list(dict.fromkeys(items))

def _target_state(question, finding_ids, claims):
    fids=set(finding_ids)
    linked=[c for c in claims if c["question_id"]==question["id"] and fids.intersection(c["finding_ids"])]
    if any(c["stance"]=="dispute" for c in linked):return "disputed"
    answered={fid for c in linked if c["stance"]!="unknown" for fid in c["finding_ids"]}&fids
    return "answered_unverified" if answered==fids else "partially_answered" if answered else "open"

def _question_refs(questions, findings=None, *, claims=()):
    refs=[]
    for q in questions:
        fids=q["finding_ids"] if findings is None else sorted(set(q["finding_ids"]) & findings)
        if fids:
            refs.append({"question_id":q["id"],"finding_ids":fids,"state":_target_state(q,fids,claims)})
    return refs

def _state(refs):
    # Prior related answers are context, not resolution of this particular request.
    return "review_prior_response" if any(r["state"]!="open" for r in refs) else "open"

def build(doc, risks, functions):
    system=doc["system_id"]
    qlist=[q for q in doc["open_questions"] if q["scope"] in ("deployment","business")]
    rows_by_evidence=defaultdict(set)
    findings={r["id"]:r for r in doc["findings"]}
    for r in findings.values():
        for p in r["finding"]["proof"]:
            rows_by_evidence[p["evidence_id"]].add(r["id"])
    claims=doc["context_claims"]
    q_by_id={q["id"]:q for q in qlist}
    requests=[]
    # These universal questions are needed even when the bounded scan maps no
    # criteria or finds no material risk scenarios.
    for key,scope,question,why,owner,artifacts,group in BASELINE:
        qs=[q for q in qlist if q["scope"]==scope and q["group"]==group]
        refs=_question_refs(qs,claims=claims)
        requests.append({"id":stable_id(system,"information-request",key),"kind":"shared_context","scope":scope,
                         "priority":"high" if group in ("Q01","Q02","Q03","Q04","Q07") else "normal","question":question,
                         "why":[why],"suggested_owner_role":owner,"state":_state(refs),"candidate_artifacts":artifacts,
                         "risk_ids":[],"function_ids":[f["id"] for f in functions],"signal_ids":[],
                         "related_questions":refs})
    # Group repeated requests to the same scope, based on exact normalized
    # request text. Different scenarios are never merged merely by clause.
    grouped={}
    for r in risks:
        fids={r["id"]} if r["id"] in findings else set(rows_by_evidence[r["id"]])
        groups={c["signal_id"].split(".")[0] for c in r["triggered_criteria"]}
        qs=sorted((q for q in qlist if q["group"] in groups and fids.intersection(q["finding_ids"])),key=lambda q:(q["scope"]!="deployment",q["group"]))
        scopes={q["scope"] for q in qs}
        scope=next(iter(scopes)) if len(scopes)==1 else "deployment_and_business"
        refs=_question_refs(qs,fids,claims=claims)
        question=r["follow_up"]
        specific=[]
        if r["kind"]=="selected_source_observation":
            targeted=next((TARGETED[c["signal_id"]] for c in r["triggered_criteria"] if c["signal_id"] in TARGETED),None)
            if targeted:question,specific=targeted
        underwriting=r.get("underwriting",{})
        if underwriting.get("classification_method")=="model_source_analysis":
            scope="deployment_and_business"
            question += " Materiality: "+underwriting["materiality_question"]
            specific=specific+["Approved business workflow mandate and failure-impact or loss-tolerance assessment"]
        evidence=_uniq(specific+[a for q in qs for a in q["candidate_artifacts"]])
        if not evidence:
            evidence=["Relevant versioned configuration, test result or redacted outcome record","Attributed workflow/system-owner response"]
        # The risk-specific question survives even if criteria mapping is empty.
        # The owner suggestion follows the recorded scope where possible.
        owner=next((q["suggested_owner_role"] for q in qs if q["scope"]=="deployment"),
                   next((q["suggested_owner_role"] for q in qs),"Workflow/system owner"))
        if scope=="deployment_and_business":owner+="; business owner as needed"
        key=(scope," ".join(question.split()).casefold())
        item=grouped.setdefault(key,{"kind":"risk_specific","scope":scope,"priority":"normal","question":question,
                                     "why":[],"suggested_owner_role":owner,"candidate_artifacts":[],"risk_ids":[],
                                     "function_ids":[],"signal_ids":[],"related_questions":[]})
        if r["review_priority"]=="high":item["priority"]="high"
        item["why"]=_uniq(item["why"]+[r["observation"]])
        item["candidate_artifacts"]=_uniq(item["candidate_artifacts"]+evidence)
        item["risk_ids"]=_uniq(item["risk_ids"]+[r["id"]])
        item["function_ids"]=_uniq(item["function_ids"]+r["function_ids"])
        item["signal_ids"]=_uniq(item["signal_ids"]+[c["signal_id"] for c in r["triggered_criteria"]])
        by_question={q["question_id"]:q for q in item["related_questions"]}
        for ref in refs:
            existing=by_question.get(ref["question_id"])
            if existing:
                existing["finding_ids"]=_uniq(existing["finding_ids"]+ref["finding_ids"])
                existing["state"]=_target_state(q_by_id[ref["question_id"]],existing["finding_ids"],claims)
            else:item["related_questions"].append(ref)
    for row in grouped.values():
        row["id"]=stable_id(system,"information-request","risk:"+":".join(sorted(row["risk_ids"])))
        row["state"]=_state(row["related_questions"])
        # Keep evidence types usable rather than an exhaustive control checklist.
        row["candidate_artifacts"]=row["candidate_artifacts"][:5]
        requests.append(row)
    # Shared context first, then material risk follow-ups; deterministic order
    # preserves the selected observation order within priority.
    requests[len(BASELINE):]=sorted(requests[len(BASELINE):],key=lambda r:r["priority"]!="high")
    # Discrepancies describe system evidence provenance, not a specific
    # workflow unless an authoritative linkage has been established.
    for o in doc.get("evidence_quality",{}).get("observations",[]):
        requests.append({"id":stable_id(system,"information-request","evidence-quality:"+o["id"]),
                         "kind":"shared_context","scope":"deployment","priority":"high",
                         "question":o["follow_up"],"why":[o["observation"]],
                         "suggested_owner_role":"Evaluation owner / release engineering",
                         "state":"open","candidate_artifacts":["Matching versioned evaluation result and comparison record","Attributed explanation of the discrepancy"],
                         "risk_ids":[],"function_ids":[],"signal_ids":[],"related_questions":[]})
    reject_secrets(requests)
    return requests

def document(brief):
    doc={k:brief[k] for k in ("system_id","run_id","assessment_id","created_at","recipient","tool_version","producer_code_sha256")}
    doc.update(schema_version="1.1" if brief["schema_version"] in ("1.3","1.4","1.5") else "1.0",report_kind="information_request",
               response_guidance=GUIDANCE,requests=brief["requests"],
               functions=[{"id":f["id"],"name":f["name"]} for f in brief["functions"]],
               risk_titles=[{"id":r["id"],"title":r["title"]} for r in brief["risks"]])
    result=validate("information-request" if doc["schema_version"]=="1.1" else "information-request-v1.0",doc)
    validate_links(result)
    reject_secrets(result)
    return result

def validate_links(doc):
    from .contracts import EvidenceError
    names={f["id"]:f["name"] for f in doc["functions"]}
    fs=set(names); rs={r["id"] for r in doc["risk_titles"]}
    ids=set(); linked=set()
    for row in doc["requests"]:
        if row["id"] in ids or not set(row["function_ids"])<=fs or not set(row["risk_ids"])<=rs:
            raise EvidenceError("Information-request identity or scope linkage mismatch")
        if doc["schema_version"]=="1.1" and row["function_names"]!=[names[i] for i in row["function_ids"]]:
            raise EvidenceError("Information request function names do not match function IDs")
        if (row["kind"]=="risk_specific")!=bool(row["risk_ids"]):
            raise EvidenceError("Information request must distinguish shared context from linked risks")
        ids.add(row["id"]);linked.update(row["risk_ids"])
    if linked!=rs:raise EvidenceError("A selected risk lacks an information request")

def section(doc, *, compact=False):
    names={f["id"]:f["name"] for f in doc["functions"]}
    titles={r["id"]:r["title"] for r in doc["risk_titles"]}
    scopes={"codebase":"Codebase","deployment":"Deployment","business":"Business mandate","deployment_and_business":"Deployment & business"}
    lines=["## Information request","",
           "Please provide the information below to refine this source-based assessment. Requests identify uncertainty or evidence to corroborate; they do not establish failed controls.",""]
    if compact and doc["schema_version"]=="1.1":
        for r in doc["requests"]:
            target="; ".join(titles[i] for i in r["risk_ids"])
            lines += [f"- **{plain(', '.join(r['function_names']) or 'System-level / unallocated')}** — {plain(scopes[r['scope']])} / {plain(r['priority'])}",
                      f"  - {plain(r['question'])}",
                      f"  - Suggested respondent: {plain(r['suggested_owner_role'])}. Evidence: {plain('; '.join(r['candidate_artifacts'][:3]))}.",
                      f"  - Request ID: {plain(r['id'])}"+(" · Prior response: review" if r["state"]!="open" else "")]
            if target:lines.append("  - Related observations: "+plain(target))
    elif compact:
        lines += ["| Priority / scope | Information requested | Suggested owner / evidence |","|---|---|---|"]
        for r in doc["requests"]:
            target="; ".join(titles[i] for i in r["risk_ids"])
            question=r["question"]+(f" (Related risk: {target})" if target else "")
            evidence="; ".join(r["candidate_artifacts"][:3])
            lines.append("| "+" | ".join(map(plain,(r["priority"].capitalize()+" / "+scopes[r["scope"]]+(" / prior response: review" if r["state"]!="open" else ""),question,r["suggested_owner_role"]+" — "+evidence)))+" |")
    else:
        for i,r in enumerate(doc["requests"],1):
            lines += [f"### {i}. {plain(r['question'])}","",
                      f"- **Scope / priority:** {plain(scopes[r['scope']])} / {plain(r['priority'])}",
                      f"- **Suggested respondent:** {plain(r['suggested_owner_role'])}",
                      f"- **Functions:** {plain(', '.join(names[i] for i in r['function_ids']) or 'System-level')}",
                      f"- **Why:** {plain('; '.join(r['why']))}",
                      f"- **Candidate evidence:** {plain('; '.join(r['candidate_artifacts']))}",
                      f"- **State:** {plain('Prior response: review' if r['state']!='open' else 'Open')}",
                      f"- **Request ID:** {plain(r['id'])}"]
            if r["risk_ids"]:lines.append(f"- **Related risks:** {plain('; '.join(titles[i] for i in r['risk_ids']))}")
            if r["signal_ids"]:lines.append(f"- **Relevant criterion IDs:** {plain(', '.join(r['signal_ids']))}")
            lines.append("")
    lines += ["","**How to respond:**"]+["- "+plain(g) for g in doc["response_guidance"]]+[""]
    return lines

def render(doc):
    return "\n".join(["# AI risk evidence — information request","",
                       f"**System:** {plain(doc['system_id'])} · **Run:** {plain(doc['run_id'])} · **Assessment:** {plain(doc['assessment_id'])}",
                       "Prepared for "+plain(doc["recipient"] or "private review")+". Review and approve the exact disclosure package before sharing.",""]+section(doc))+"\n"
