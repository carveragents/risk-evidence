"""Small reviewable underwriting summary. No model calls or raw excerpts."""
from collections import defaultdict
from copy import deepcopy
from .contracts import validate, versioned_artifact
from .findings_markdown import plain
from .security import reject_secrets
from .materiality import for_flow, for_legacy, LABELS, FAILURE
from . import brief_workflows

MAX_RISKS=12

def _criteria(doc):
    return {s["id"]:{"signal_id":s["id"],"question":s["question"],"reference_codes":g.get("insurer_reference_codes",[])}
            for g in doc["criteria"]["groups"] for s in g["signals"]}

def _proof(records, locations):
    return [{"evidence_id":e["id"],"classification":e["classification"],
             "locations":[{k:s[k] for k in ("source_id","path","commit","line_start","line_end","content_hash") if k in s}
                          for s in e["sources"]] if locations else []} for e in records]

def _legacy_request(signal_id):
    from .dispositions import REQUESTS
    from .information_request import TARGETED
    if signal_id in TARGETED:return TARGETED[signal_id][0]
    return REQUESTS.get(signal_id.split(".")[0],"Request relevant operational evidence and the approved business mandate.")

def project(doc, *, recipient=None, include_locations=False):
    criteria=_criteria(doc)
    o=doc["ontology"]; functions=o["discovery"].get("functions",[])
    if not functions: functions=[e for e in o["entities"] if e["type"] in ("business_function","ai_function")]
    evidence={e["id"]:e["record"] for e in doc["evidence"] if e["scope"]=="codebase"}
    index=brief_workflows.indexed_sources(doc)
    risks=[]; flow=doc.get("analysis_mode")=="flow_first"
    if flow:
        from .control_assessment import project_links
        controls={c["id"]:c for c in doc["controls"]["controls"]}
        ranked=sorted((e for e in evidence.values() if "flow_risk" in e["attributes"]),
                      key=lambda e:(for_flow(e["attributes"]["flow_risk"])["classification"]!=FAILURE,
                                    e["attributes"]["flow_risk"]["review_priority"]!="high",e["id"]))
        for e in ranked[:MAX_RISKS]:
            r=e["attributes"]["flow_risk"]
            risks.append({"id":e["id"],"title":r["title"],"function_ids":r["function_ids"],"action_ids":r["action_ids"],
                          "workflow_ids":r["workflow_ids"],"control_ids":r["control_ids"],"flow_steps":r["steps"],
                          "observation":r["observation"],"conditional_consequence":r["conditional_consequence"],
                          "follow_up":r["follow_up"],"kind":"source_scoped_hypothesis","review_priority":r["review_priority"],
                          "underwriting":for_flow(r),
                          "triggered_criteria":[{**criteria[m["signal_id"]],"rationale":m["rationale"]} for m in r["triggered_signals"]],
                          "proof":_proof([e],include_locations),
                          "confidence":brief_workflows.evidence_confidence(e["sources"],index)})
            if doc.get("evidence_quality") is not None:
                risks[-1]["control_assessments"]=project_links(r,e["sources"],controls,index)
        selection_count=len(ranked)
    else:
        states={"adverse_behavior":0,"absent_on_inspected_path":1,"partial":2}
        eligible=[r for r in doc["findings"] if r["scope"]=="codebase" and
                  r["projection"]["control_state"] in states and r["projection"]["source_observation"] and
                  all(p["evidence_id"] in evidence for p in r["finding"]["proof"])]
        usage=defaultdict(int); groups=set()
        # Prioritize adverse paths; diversify control families and functions.
        while eligible and len(risks)<8:
            eligible.sort(key=lambda r:(states[r["projection"]["control_state"]],usage[r["finding"]["function_id"]],r["id"]))
            row=next((r for r in eligible if r["finding"]["signal_id"].split(".")[0] not in groups),None)
            if row is None:break
            eligible.remove(row)
            f=row["finding"]; sid=f["signal_id"]; groups.add(sid.split(".")[0]);usage[f["function_id"]]+=1
            risks.append({"id":row["id"],"title":criteria[sid]["question"],"function_ids":[f["function_id"]],
                          "action_ids":[],"workflow_ids":[],"control_ids":[],"flow_steps":[],
                          "observation":row["projection"]["source_observation"],
                          "conditional_consequence":"Potential exposure if the observed pathway is deployed and relied upon; no actual event or loss is established.",
                          "follow_up":_legacy_request(sid),
                          "kind":"selected_source_observation","review_priority":"high" if states[row["projection"]["control_state"]]<2 else "normal",
                          "underwriting":for_legacy(row["projection"]["control_state"]),
                          "triggered_criteria":[{**criteria[sid],"rationale":"Existing source finding for this criterion; not independent verification."}],
                          "proof":_proof([evidence[p["evidence_id"]] for p in f["proof"]],include_locations),
                          "confidence":brief_workflows.evidence_confidence([s for p in f["proof"] for s in evidence[p["evidence_id"]]["sources"]],index)})
        selection_count=len(doc["exposures"])
    for r in risks:
        r["exposure_confidence"]={"score":0,"basis":"Production behavior, business reliance and loss materiality are not independently established by this scan."}
    def fields(rows,keys):return brief_workflows.claims(rows,keys,index,include_locations)
    from .information_request import build,document
    requested=build(doc,risks,functions)
    names={f["id"]:f["name"] for f in functions}
    for request in requested:request["function_names"]=[names[i] for i in request["function_ids"]]
    quality=deepcopy(doc.get("evidence_quality"))
    result=versioned_artifact({"schema_version":("1.5" if flow else "1.4") if quality is not None else "1.3","report_kind":"underwriting_brief","recipient":recipient,
            "system_id":doc["system_id"],"run_id":doc["run_id"],"assessment_id":doc["assessment_id"],
            "mode":"flow_first" if flow else "selected_legacy_observations","catalog_version":doc["criteria"]["version"],
            "created_at":doc["created_at"],"snapshot_status":doc["baseline_snapshot_status"],
            "sources":[{"id":s["id"],"commit":s["commit"],"indexed_files":len(s["files"]),"complete_census":s["complete"]} for s in doc["sources"] if s["kind"]=="repository"],
            "scope_summary":doc["scope_summary"],"stage_coverage":doc["stage_coverage"],
            "functions":fields(functions,("id","name","description")),
            "agents":fields(o["discovery"].get("agents",[]),("id","name","kind","description","function_ids")),
            "workflows":fields(o["discovery"].get("workflows",[]),("id","name","description","function_ids","agent_ids")),
            "capabilities":fields(o["capabilities"].get("actions",[]),("id","name","description","function_ids","workflow_ids","agent_ids","target","effect","autonomy")),
            "controls":fields(doc["controls"].get("controls",[]),("id","name","description","enforcement","implementation_state","target_ids","limitations")),
            "risks":risks,"available_risk_observations":selection_count,"requests":requested,
            "human_review":"not_checked","source_locations_included":include_locations,
            "limitations":["A selected summary, not a complete assessment or underwriting decision. No code or tests were executed by the scanner.",
                           "Insurance materiality is not established by source observations. Classifications distinguish a source-supported failure hypothesis from an underwriting inquiry; review priority is not a risk rating.",
                           "Production deployment and business mandate are not independently verified; contextual responses are not included.",
                           "Mapped criteria are relevance leads, not compliance or applicability determinations. Unlisted items do not establish absence of risk.",
                           "Selected legacy observations are a deterministic prioritization, not a new flow-first analysis." if not flow else "Light scan reviews bounded excerpts; uninspected pathways and criteria remain unresolved."]+doc.get("flow_limitations",[])})
    if o["discovery"].get("workflow_scope_review"):
        result["limitations"].extend(x for x in o["discovery"]["limitations"] if "workflow scope requires review" in x)
    technical_names={e["id"]:e["name"] for e in o["discovery"].get("entities",[])}
    technical_by_control={c["id"]:c.get("technical_target_ids",[]) for c in doc["controls"].get("controls",[])}
    for c in result["controls"]:
        targets=technical_by_control[c["id"]]
        if result["schema_version"]=="1.5":
            c["technical_target_ids"]=targets
            c["unresolved_target_count"]=len(controls[c["id"]].get("unresolved_targets",[]))
        if targets:
            c["description"] += " Technical targets: "+", ".join(technical_names.get(t,t) for t in targets)+"."
    if quality is not None:
        for q in quality["observations"]:
            if not include_locations:q["sources"]=[]
        result["evidence_quality"]=quality
    result["confidence_rubric"]=brief_workflows.RUBRIC
    result["function_assessments"]=brief_workflows.workflow_links(result)
    reject_secrets(result)
    validate(brief_schema(result["schema_version"]),result)
    brief_workflows.validate_links(result)
    document(result)  # Validate the standalone request projection and scenario links.
    return result

def brief_schema(version):
    return "underwriting-brief" if version=="1.4" else "underwriting-brief-v"+version


def render(doc, *, private=False, portable=False):
    if doc["schema_version"] in ("1.3","1.4","1.5"):return brief_workflows.render(doc,private=private,portable=portable)
    from .flow_risk import MAPPING_UNAVAILABLE
    mapping_unavailable=MAPPING_UNAVAILABLE in doc["limitations"]
    names={f["id"]:f["name"] for f in doc["functions"]}
    lines=["# AI risk evidence — underwriting brief","",
           f"**System:** {plain(doc['system_id'])} · **Run:** {plain(doc['run_id'])} · **Assessment:** {plain(doc['assessment_id'])}",
           f"**Snapshot:** {plain(doc['snapshot_status'])} · **Method:** {plain(doc['mode'])} · **Catalog:** {plain(doc['catalog_version'])}","",
           "**Private review draft.**" if private else "**Prepared for "+plain(doc["recipient"] or "review")+".** Share only after approval of the exact package.",
           "Machine-generated source assessment; not human-verified, production-certified or an underwriting decision.","",
           "## Scope and system overview","","| Scope | Coverage |","|---|---|"]
    for s in doc["scope_summary"]:lines.append(f"| {plain(s['scope'])} | {plain(s['state'])} |")
    lines+=["",f"{len(doc['functions'])} business functions · {len(doc['agents'])} agents/applications · {len(doc['workflows'])} workflows · {len(doc['capabilities'])} capabilities · {len(doc['controls'])} mapped controls",""]
    for f in doc["functions"]:lines.append(f"- **{plain(f['name'])}:** {plain(f.get('description',''))}")
    lines+=["","Source revisions:"]
    for s in doc["sources"]:lines.append(f"- {plain(s['id'])}: {s['commit'] or 'local bytes'} ({s['indexed_files']} indexed files)")
    classified=doc["schema_version"]=="1.2"
    if classified:
        hypotheses=sum(r["underwriting"]["classification"]==FAILURE for r in doc["risks"])
        lines+=["","## Source observations and underwriting inquiries","",
                f"{len(doc['risks'])} selected items: {hypotheses} source-supported failure hypotheses and {len(doc['risks'])-hypotheses} underwriting inquiries. Insurance materiality is not established for either class.","",
                "**Review priority** directs follow-up; it does not represent loss severity or an underwriting decision.",""]
        if any(r["underwriting"]["classification_method"]=="conservative_default" for r in doc["risks"]):
            lines+=["Earlier observations without an explicit classification are conservatively presented as underwriting inquiries, not retrospectively rated as failures.",""]
    else:
        lines+=["","## Material observations and risk scenarios","",
                f"{len(doc['risks'])} selected items out of {doc['available_risk_observations']} available risk observations. Other controls and risks may be relevant.",""]
    if mapping_unavailable:lines += ["**Criteria mapping unavailable.** Source observations and information requests are retained; relevance to insurer criteria has not been determined.",""]
    for r in doc["risks"]:
        lines += [f"### {plain(r['title'])}",""]
        if classified:
            u=r["underwriting"]
            lines += [f"**Classification:** {LABELS[u['classification']]} — insurance materiality not established."]
            if u["classification_method"]!="conservative_default":lines.append(f"**Basis:** {plain(u['basis'])}")
            lines.append("")
        lines += [f"**Functions:** {plain(', '.join(names.get(f,f) for f in r['function_ids']))}",
                  f"**Source observation:** {plain(r['observation'])}",""]
        if r["flow_steps"]:lines+=["**Flow:** "+plain(" → ".join(r["flow_steps"])),""]
        lines += [f"**Conditional exposure:** {plain(r['conditional_consequence'])}",
                  "**Relevant criteria:** "+("Not mapped — provider rejected the mapping input." if mapping_unavailable else plain("; ".join(c["signal_id"]+" ["+", ".join(c["reference_codes"])+"]" for c in r["triggered_criteria"]))),"",
                  (f"**Evidence to request:** {plain(r['follow_up'])}" if doc["schema_version"]=="1.0" else "**Follow-up:** see the linked information request below."),""]
        if classified and r["underwriting"]["classification_method"]=="model_source_analysis":
            lines += [f"**Materiality question:** {plain(r['underwriting']['materiality_question'])}",""]
        for proof in r["proof"]:
            lines.append(f"- Evidence: {proof['evidence_id']} ({plain(', '.join(proof['classification']))})")
            for loc in proof["locations"]:
                lines.append(f"  - {plain(loc['source_id'])}: {plain(loc['path'])}"+(f":{loc['line_start']}–{loc['line_end']}" if "line_start" in loc and "line_end" in loc else ""))
        lines.append("")
    lines+=["## Implemented or described control inventory","","Presence and effectiveness are distinct; enforcement and limitations are recorded in JSON.","",
             "| Control | Recorded enforcement | State |","|---|---|---|"]
    for c in doc["controls"]:lines.append(f"| {plain(c['name'])} | {plain(c.get('enforcement','unknown'))} | {plain(c.get('implementation_state','unknown'))} |")
    if doc["schema_version"]=="1.0":
        # Preserve byte-for-byte rendering of earlier disclosure packages.
        lines+=["","## Priority follow-up","","| Scope | Request | Suggested owner |","|---|---|---|"]
        for q in doc["requests"]:lines.append(f"| {plain(q['scope'])} | {plain(q['question'])} | {plain(q['suggested_owner_role'])} |")
    else:
        from .information_request import document,section
        lines+=[""]+section(document(doc),compact=True)
    lines+=["","## Limitations",""]+["- "+plain(l) for l in doc["limitations"]]
    return "\n".join(lines)+"\n"
