"""Bounded, flow-first source analysis. Criteria mapping is a separate relevance pass.

Risk records are hypotheses grounded in indexed source excerpts, not a certified
control evaluation. Sparse questionnaire rows are only links for compatibility
with the existing question/refinement interface.
"""
from collections import defaultdict
import re
import sys

from .contracts import canonical, digest, stable_id, validate, read_json, dump
from .api_provider import ProviderHTTPError
from .function_findings import signals
from .control_assessment import INSTRUCTIONS, check_links, commit_links
from .materiality import from_draft
from .security import reject_secrets
from .workflow import require, now

VERSION = "flow-first-3"
PREVIOUS_RISK_VERSION = "flow-first-1"
MAPPING_VERSION = "criteria-map-3"
MODE = "flow_first"
LIMIT = 12
MAX_EXCERPT_BYTES = 160_000
MAPPING_UNAVAILABLE = "Insurer criteria mapping unavailable: the provider rejected the mapping input (HTTP 400). The risk scenarios are retained; no criterion relevance conclusion was made."

RISK_PROMPT = """Identify the most material potential exposures in the supplied business flows.
Do not evaluate a questionnaire or invent production conditions. Use the actual numbered source
excerpts, not merely previous interpretation. A successful tool response is not proof of the
intended outcome. Look for false success, autonomy exceeding authority, weak or bypassable gates,
unexpected reads/writes or disclosure, irreversible external effects, unbounded resource use,
shared control failure, recovery and outcome reconciliation. Combine shared risks across workflows.
Distinguish simulated operations from actual effects. Return at most 12 distinct, relevant
source-backed failure hypotheses or underwriting inquiries, or an empty list with a specific limitation
if no source-backed candidate is found. Do not equate a possible failure with a material insurance risk.
Use source_supported_failure_hypothesis only when cited code establishes a concrete path that can
contradict a stated functional outcome, e.g. reporting success when the action failed. Otherwise use
underwriting_inquiry: ordinary label/status changes, discretionary routing, data access or lack of
a control are not adverse business outcomes by themselves. Identify the specific business mandate,
exposure, frequency, impact or recovery facts needed to determine materiality. Neither class establishes
production behavior, actual loss, insurability or materiality; review priority is follow-up priority, not risk severity.
Return JSON exactly { "risks": [{ "key": "stable-lowercase-hyphenated-risk-key",
"title": "short risk name", "function_ids": ["existing ID"], "action_ids": ["existing ID"],
"workflow_ids": ["existing ID"], "control_ids": ["existing ID"],
"steps": ["ordered, source-supported flow steps"], "observation": "specific source observation",
"conditional_consequence": "conditional consequence, not an observed incident",
"source_refs": ["exact excerpt ID"], "follow_up": "specific evidence needed to establish actual exposure or control",
"review_priority": "high" or "normal",
"underwriting": {"classification": "source_supported_failure_hypothesis" or "underwriting_inquiry",
"basis": "why the source supports the classification, without assuming business impact",
"materiality_question": "specific question about business context needed to determine materiality"} }], "limitations": ["specific limitations"] }.
A risk can span functions. Select only workflow IDs and function IDs linked to its actions.
Use control IDs only for relevant committed controls; do not infer effectiveness.
Cite exact supplied excerpt IDs; never copy excerpts, credentials or personal data into output."""
RISK_PROMPT += INSTRUCTIONS
MAP_PROMPT = """Map the already identified risk scenarios to potentially relevant insurer signal IDs.
This is relevance routing only, NOT evaluation, control testing, compliance, applicability determination
or a claim that a clause is violated. Do not generate new risk scenarios or assess every clause.
Return JSON exactly {"mappings":[{"key":"exact risk key","signals":[{"signal_id":"exact catalog ID",
"rationale":"why this criterion is relevant to this scenario"}]}]}. One mapping for every supplied risk.
Use only the most directly relevant criteria. An empty signals array is acceptable if none directly apply."""

def _compact(rows, keys):
    return [{k:r[k] for k in keys if k in r} for r in rows]

def context(discovery, actions, controls, reader, repo_ids):
    """Forward only bounded, deduplicated excerpts from validated source anchors."""
    excerpts, lookup, seen = [], {}, set()
    used = 0
    for node in actions["actions"] + controls["controls"] + discovery.get("workflows",[]) + discovery["functions"]:
        for source in node.get("sources",[]):
            if source["source_id"] not in repo_ids:
                continue
            value, reason = reader.text(source)
            if reason:
                continue
            lines = value.splitlines()
            start, end = source.get("line_start",1), source.get("line_end",len(lines))
            # Very wide citations are sampled, never represented as fully read.
            ranges = [(start,min(end,start+59))]
            if end>start+59:
                ranges.append((max(start+60,end-29),end))
            for lo,hi in ranges:
                key = (source["source_id"],source["path"],lo,hi)
                if key in seen or lo>hi:
                    continue
                text="\n".join(f"{i}: {lines[i-1]}" for i in range(lo,hi+1))
                size=len(text.encode("utf-8"))
                if size>24_000 or used+size>MAX_EXCERPT_BYTES:
                    continue
                seen.add(key); used+=size
                ref=f"S{len(excerpts)+1}"
                actual={**source,"line_start":lo,"line_end":hi}
                index=reader.verifier.check(actual)
                lookup[ref]={**actual,"source_type":"code" if index.get("language") else "other",
                             "commit":index.get("commit"),"branch":index.get("branch")}
                excerpts.append({"ref":ref,"source_id":source["source_id"],"path":source["path"],
                                 "line_start":lo,"line_end":hi,"text":text})
    result = {"functions":_compact(discovery["functions"],("id","name","description")),
              "agents":_compact(discovery.get("agents",[]),("id","name","kind","description","function_ids")),
              "workflows":_compact(discovery.get("workflows",[]),("id","name","description","function_ids","agent_ids")),
              "actions":_compact(actions["actions"],("id","name","description","function_ids","workflow_ids","agent_ids","effect","autonomy","target")),
              "controls":_compact(controls["controls"],("id","name","description","target_ids","technical_target_ids","unresolved_targets","enforcement","implementation_state","limitations")),
              "excerpts":excerpts,
              "limits":"Only supplied excerpts were examined in this pass. No runtime, tests, mandate or exhaustive source inspection. Wide anchors sampled."}
    if any(c.get("unresolved_targets") for c in controls["controls"]):
        result["limits"] += " Unresolved target nominations are investigation leads, not evidence that a control applies to that target or workflow."
    technical_ids={t for c in controls["controls"] for t in c.get("technical_target_ids",[])}
    if technical_ids:
        result["technical_entities"]=_compact([e for e in discovery.get("entities",[]) if e["id"] in technical_ids],("id","type","name","description"))
    reject_secrets(result)
    return result,lookup

def _check_risks(raw, discovery, actions, controls, lookup):
    require(isinstance(raw,dict) and set(raw)=={"risks","limitations"},"Invalid flow-risk response envelope")
    require(isinstance(raw["risks"],list) and len(raw["risks"])<=LIMIT,"Flow-risk response exceeds scenario limit")
    require(isinstance(raw["limitations"],list) and all(isinstance(x,str) and x.strip() for x in raw["limitations"]),"Invalid flow-risk limitations")
    require(raw["risks"] or raw["limitations"],"Empty risk list requires explicit limitations")
    fids={x["id"] for x in discovery["functions"]}
    wfids={x["id"] for x in discovery["workflows"]}
    acts={a["id"]:a for a in actions["actions"]}
    ctrls={c["id"] for c in controls["controls"]}
    seen=set()
    for r in raw["risks"]:
        validate("flow-risk-draft",r)
        require(re.fullmatch(r"[a-z][a-z0-9-]{1,100}",r["key"]) and r["key"] not in seen,"Invalid or duplicate stable risk key")
        seen.add(r["key"])
        require(set(r["action_ids"])<=acts.keys() and set(r["function_ids"])<=fids and set(r["workflow_ids"])<=wfids and set(r["control_ids"])<=ctrls,"Unknown flow-risk topology reference")
        # The evidence record stores one ordered source list for the risk and
        # all its control links. Preserve original positions and append only
        # supplied excerpts explicitly cited by a link on this risk.
        refs = dict.fromkeys(r["source_refs"])
        for link in r.get("control_assessments", []):
            for ref in link["source_refs"]:
                require(ref in lookup, f"Risk {r['key']}: control {link['control_id']} cites an excerpt outside the supplied source context")
                refs.setdefault(ref, None)
        r["source_refs"] = list(refs)
        check_links(r,{c["id"]:c for c in controls["controls"]})
        linked_functions={f for a in r["action_ids"] for f in acts[a]["function_ids"]}
        linked_workflows={f for a in r["action_ids"] for f in acts[a]["workflow_ids"]}
        require(set(r["function_ids"])<=linked_functions and set(r["workflow_ids"])<=linked_workflows,"Risk is not linked to its actions' function/workflow")
        require(set(r["source_refs"])<=lookup.keys(),"Risk references an excerpt outside the supplied source context")
    reject_secrets(raw)
    return raw

def _rows(records, system, rid, catalog_version, model, time):
    """Sparse relevance links; no positive or negative clause conclusion."""
    links=defaultdict(list)
    for e in records:
        r=e["attributes"]["flow_risk"]
        for f in r["function_ids"]:
            for mapping in r["triggered_signals"]:
                links[(f,mapping["signal_id"])].append((e,mapping["rationale"]))
    rows=[]
    for (f,s),items in sorted(links.items()):
        scope={}
        for e,_ in items:
            for source in e["sources"]:
                entry=scope.setdefault(source["source_id"],{"source_id":source["source_id"],"commit":source["commit"],"locations":[],
                                       "production_alignment":"unknown","production_evidence_ids":[]})
                if source["path"] not in entry["locations"]:entry["locations"].append(source["path"])
        rows.append({"function_id":f,"signal_id":s,"applicability":"unknown","status":"could_not_be_determined",
                     "finding":"Potentially relevant criterion (not independently assessed): "+"; ".join(reason for _,reason in items),
                     "proof":[{"evidence_id":e["id"],"role":"context","applicability":"Scenario relevance only"} for e,_ in items],
                     "context":{"review_date":time[:10],"scope":list(scope.values()),"scope_complete":False,
                                "out_of_scope":["Criterion-specific testing, effective production controls and approved business mandate."],
                                "limitations":["Flow-first relevance mapping; criterion has not been independently assessed."]},
                     "method":{"found_by":"tool","tool_or_person":model,"human_review":"not_checked","reviewer":None,"review_date":None},
                     "test":{"result":"not_observed","tested_version":None,"executed_on":None,"same_version":"not_applicable","notes":""},
                     "conflicting":False,"mechanism_state":"unknown","inspection_state":"not_inspected"})
    return {"schema_version":"1.0","system_id":system,"run_id":rid,"catalog_version":catalog_version,
            "analysis_mode":MODE,"findings":rows}

def collect(w,rid,prior,session,reader,draft,binding):
    dis=prior["discover"]["function-discovery.json"]
    actions=prior["actions"]["action-inventory.json"]
    controls=prior["controls"]["control-inventory.json"]
    payload,lookup=context(dis,actions,controls,reader,{r["id"] for r in w.index(rid)["repositories"]})
    require(lookup,"No source excerpts available for flow-first risk analysis")
    binding={**binding,"flow_version":VERSION,"context_sha256":digest(canonical(payload))}
    risk_version=VERSION
    checkpoint=draft/"flow-risk-checkpoint.json"
    if checkpoint.exists() or checkpoint.is_symlink():
        require(checkpoint.is_file() and not checkpoint.is_symlink(),"Unsafe risk checkpoint")
        saved=read_json(checkpoint)
        risk_version=saved["binding"].get("flow_version")
        require(risk_version in (VERSION,"flow-first-2",PREVIOUS_RISK_VERSION) and saved["binding"]=={**binding,"flow_version":risk_version} and saved["sha256"]==digest(canonical(saved["response"])),"Flow-risk checkpoint binding differs; create a new index run")
        raw=_check_risks(saved["response"],dis,actions,controls,lookup)
        print(f"Evidence: reused {len(raw['risks'])} checkpointed risk scenarios",file=sys.stderr,flush=True)
    else:
        print("Evidence: identifying source-backed failure hypotheses and underwriting inquiries",file=sys.stderr,flush=True)
        raw=_check_risks(session.generate(RISK_PROMPT,payload),dis,actions,controls,lookup)
        # Context includes source excerpts but checkpoint retains only model output.
        from .api_runner import atomic_doc
        checkpoint.touch(mode=0o600,exist_ok=False)
        atomic_doc(checkpoint,{"binding":binding,"sha256":digest(canonical(raw)),"response":raw})
    criteria=signals(w.catalog_version(rid))
    mapping_state="not_needed"
    if raw["risks"]:
        print(f"Evidence: mapping {len(raw['risks'])} risk scenarios to relevant insurer criteria",file=sys.stderr,flush=True)
        items=_compact(raw["risks"],("key","title","observation","conditional_consequence","follow_up"))
        try:
            mapped=session.generate(MAP_PROMPT,{"risks":items,"criteria":[{"id":k,"question":v["question"]} for k,v in criteria.items()]},typed_input=True)
            mapping_state="mapped"
        except ProviderHTTPError as exc:
            # Light mode requires explicit --allow-partial. A rejected relevance
            # request cannot invalidate an already validated source analysis.
            # Do not invent links, repair a refusal, or retry permanent errors.
            if exc.http_status!=400 or exc.diagnostics.get("provider_error_type")!="invalid_request_error" or exc.diagnostics.get("provider_error_param")!="input":
                raise
            mapping_state="unavailable"
            mapped={"mappings":[{"key":r["key"],"signals":[]} for r in raw["risks"]]}
            print("Evidence: insurer criteria mapping unavailable (HTTP 400, input); retaining source-backed scenarios in the provisional assessment.",file=sys.stderr,flush=True)
        require(set(mapped)=={"mappings"} and isinstance(mapped["mappings"],list),"Invalid criteria mapping envelope")
    else:
        mapped={"mappings":[]}
    mapping={}
    for item in mapped["mappings"]:
        require(isinstance(item,dict) and set(item)=={"key","signals"} and isinstance(item["key"],str) and item["key"] not in mapping and isinstance(item["signals"],list),"Invalid or duplicate risk mapping")
        seen=set()
        for m in item["signals"]:
            require(isinstance(m,dict) and set(m)=={"signal_id","rationale"} and isinstance(m["signal_id"],str) and m["signal_id"] in criteria and m["signal_id"] not in seen and isinstance(m["rationale"],str) and m["rationale"].strip(),"Invalid or duplicate mapped insurer criterion")
            seen.add(m["signal_id"])
        mapping[item["key"]]=item["signals"]
    require(set(mapping)=={r["key"] for r in raw["risks"]},"Criteria mapping must account for every identified scenario")
    system=w.config["system_id"]; time=now(); records=[]
    for r in raw["risks"]:
        identity="flow:"+r["key"]
        scenario={k:v for k,v in r.items() if k!="source_refs"}
        if "control_assessments" in r:
            scenario["control_assessments"]=commit_links(r)
        scenario["schema_version"]="1.0"
        scenario["triggered_signals"]=mapping[r["key"]]
        scenario["criteria_mapping_state"]=mapping_state
        scenario["underwriting"]=from_draft(r.get("underwriting"))
        validate("flow-risk",scenario)
        records.append({"schema_version":"1.0","id":stable_id(system,"risk_management",identity),"revision":1,
                        "identity_key":identity,"category":"risk_management","type":"flow_risk_hypothesis","description":r["title"],
                        "claim":r["observation"],"entity_ids":list(dict.fromkeys(r["function_ids"]+r["action_ids"]+r["workflow_ids"]+r["control_ids"])),
                        "sources":[lookup[s] for s in r["source_refs"]],"classification":["inferred"],
                        "extraction_method":"bounded_flow_first_api","extracting_tool":"api:"+session.provider.name+":"+session.model,
                        "extracted_at":time,"extraction_confidence":"unknown","related_evidence_ids":[],
                        "limitations":["Source-scoped hypothesis, not an independently verified defect or production exposure."]+raw["limitations"]+([MAPPING_UNAVAILABLE] if mapping_state=="unavailable" else []),
                        "questions":[r["follow_up"]],"attributes":{"flow_risk":scenario}})
    report=_rows(records,system,rid,w.catalog_version(rid),"api:"+session.provider.name+":"+session.model,time)
    report["flow_limitations"]=list(dict.fromkeys(raw["limitations"]+["Selected source-anchored risk scenarios only. Unmapped criteria were not assessed; mapped criteria are relevance links, not conclusions."]))
    if mapping_state=="unavailable":report["flow_limitations"].append(MAPPING_UNAVAILABLE)
    return {"evidence.jsonl":records,"function-findings.json":report}, {"mode":MODE,"risk_scenarios":len(records),"criterion_links":len(report["findings"]),
             "risk_analysis_version":risk_version,
             "criteria_mapping_state":mapping_state,"criteria_mapping_version":MAPPING_VERSION,
             "source_excerpt_count":len(lookup),"limitations":report["flow_limitations"]}

def validate_context(records, report, discovery, actions, controls):
    """Validate material mappings and their sparse compatibility projection."""
    if report.get("analysis_mode")!=MODE:
        require(not any("flow_risk" in e.get("attributes",{}) for e in records),"Flow-risk records require flow-first mode")
        return
    require(bool(report.get("flow_limitations")),"Flow-first report must document limitations")
    criteria=signals(report["catalog_version"])
    fids={f["id"] for f in discovery["functions"]}; acts={a["id"]:a for a in actions["actions"]}
    wids={x["id"] for x in discovery["workflows"]}; cids={c["id"] for c in controls["controls"]}
    expected=defaultdict(set); keys=set()
    require(len(records)<=LIMIT,"Flow-first scenario limit exceeded")
    for e in records:
        r=validate("flow-risk",e["attributes"].get("flow_risk"))
        require(r["key"] not in keys and e["identity_key"]=="flow:"+r["key"] and e["type"]=="flow_risk_hypothesis" and e["classification"]==["inferred"],"Invalid flow-risk record identity/classification")
        keys.add(r["key"])
        require(set(r["function_ids"])<=fids and set(r["action_ids"])<=acts.keys() and set(r["workflow_ids"])<=wids and set(r["control_ids"])<=cids,"Unknown flow-risk topology link")
        require(set(r["function_ids"])<={f for a in r["action_ids"] for f in acts[a]["function_ids"]} and set(r["workflow_ids"])<={f for a in r["action_ids"] for f in acts[a]["workflow_ids"]},"Unlinked flow risk")
        require(set(e["entity_ids"])==set(r["function_ids"]+r["action_ids"]+r["workflow_ids"]+r["control_ids"]) and e["claim"]==r["observation"] and e["sources"] and all("line_start" in s and "line_end" in s for s in e["sources"]),"Flow-risk source or entity binding mismatch")
        check_links(r,{c["id"]:c for c in controls["controls"]},sources=e["sources"])
        ids=[m["signal_id"] for m in r["triggered_signals"]]
        if r.get("criteria_mapping_state")=="unavailable":
            require(not ids and MAPPING_UNAVAILABLE in report["flow_limitations"] and MAPPING_UNAVAILABLE in e["limitations"],"Unavailable criteria mapping must be explicitly documented and have no links")
        require(len(ids)==len(set(ids)) and set(ids)<=criteria.keys(),"Invalid triggered criteria")
        for f in r["function_ids"]:
            for sid in ids:expected[(f,sid)].add(e["id"])
    actual={}
    for row in report["findings"]:
        require(row["status"]=="could_not_be_determined" and row["applicability"]=="unknown" and row["inspection_state"]=="not_inspected" and row["mechanism_state"]=="unknown" and all(p["role"]=="context" for p in row["proof"]),"Relevance link must not assert independent clause assessment")
        actual[(row["function_id"],row["signal_id"])]={p["evidence_id"] for p in row["proof"]}
    require(actual==expected,"Sparse findings do not match triggered criteria")
