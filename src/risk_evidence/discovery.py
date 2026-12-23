"""Structured semantic handoffs and discovery coverage validation."""
from .contracts import EvidenceError,validate
from . import topology

CANDIDATE_KINDS={"entrypoint","agent_registration","tool_registration","model_call","action_sink"}

def anchor(file,surface=None):
    ref={k:file[k] for k in ("source_id","path","content_hash")}
    if surface:
        ref.update(line_start=surface["line_start"],line_end=surface["line_end"])
    return ref

def surfaces(structural,kinds=CANDIDATE_KINDS):
    return {s["id"]:(file,s) for file in structural["files"] for s in file["surfaces"] if s["kind"] in kinds}

def base(system_id,run_id):
    return {"schema_version":"1.0","system_id":system_id,"run_id":run_id}

def semantic_template(index):
    return {**base(index["system_id"],index["run_id"]),"files":[
        {"source":anchor(f),"status":"not_inspected","summary":"Awaiting harness review",
         "dependencies":[],"limitations":["Semantic review not performed"]} for f in index["files"]],
        "limitations":[]}

def discovery_template(index,structural,protocol="1.0"):
    doc={**base(index["system_id"],index["run_id"]),"functions":[],
            "candidates":[{"id":sid,"perspective":"structural","kind":s["kind"],
                           "sources":[anchor(f,s)],"disposition":"unresolved","function_ids":[],
                           "rationale":"Awaiting investigation"} for sid,(f,s) in surfaces(structural).items()],
            "perspectives":[{"perspective":name,"status":"not_inspected","rationale":"Awaiting independent discovery pass","sources":[]} for name in ("intent","forward","backward")],
            "entities":[],"limitations":[]}
    if protocol=="2.0":
        doc.update(schema_version="2.0", agents=[], workflows=[])
    return doc

def actions_template(index,structural,discovery):
    doc={**base(index["system_id"],index["run_id"]),"actions":[],
            "sinks":[{"id":sid,"disposition":"unresolved","action_ids":[],
                      "rationale":"Awaiting investigation","sources":[anchor(f,s)]}
                     for sid,(f,s) in surfaces(structural,{"action_sink"}).items()],
            "function_coverage":[{"function_id":f["id"],"status":"unresolved",
                                  "rationale":"Awaiting investigation","sources":f["sources"]}
                                 for f in discovery["functions"]],"limitations":[]}
    if discovery["schema_version"]=="2.0":
        doc["schema_version"]="2.0"
        doc["workflow_coverage"]=[{"workflow_id":w["id"],"status":"unresolved","rationale":"Awaiting capability investigation","sources":w["sources"]} for w in discovery["workflows"]]
    return doc

def require(condition,message):
    if not condition: raise EvidenceError(message)

def identity(document,index):
    require((document["system_id"],document["run_id"])==(index["system_id"],index["run_id"]),"Artifact belongs to a different run/system")

def unique(rows,key):
    ids={r[key]:r for r in rows}
    require(len(ids)==len(rows),"Duplicate "+key)
    return ids

def check_refs(refs,verifier,required=True):
    require(bool(refs) or not required,"Source references required")
    for ref in refs: verifier.check(ref)

def validate_semantic(document,index,verifier):
    validate("semantic-index",document); identity(document,index)
    seen=set(); incomplete=False
    for row in document["files"]:
        ref=row["source"]; key=(ref["source_id"],ref["path"])
        require(key not in seen,"Duplicate semantic file note")
        seen.add(key); verifier.check(ref)
        check_refs(row["dependencies"],verifier,False)
        if row["status"] not in ("interpreted","not_relevant"):
            incomplete=True
            require(bool(row["limitations"]),"Unresolved semantic note needs limitations")
    require(seen==set(verifier.index),"Semantic index must account for every indexed file")
    return not incomplete

def validate_discovery(document,index,structural,verifier,protocol="1.0"):
    validate("business-discovery" if protocol=="2.0" else "function-discovery",document); identity(document,index)
    funcs=unique(document["functions"],"id"); candidates=unique(document["candidates"],"id")
    expected=surfaces(structural)
    missing=sorted(set(expected)-set(candidates))
    require(not missing,f"Missing structural candidate dispositions: {len(missing)} of {len(expected)} (examples: {', '.join(missing[:5])})")
    repo_ids={r["id"] for r in index["repositories"]}
    for f in funcs.values():
        check_refs(f["sources"],verifier)
        require(set(f["repository_ids"])<=repo_ids,"Unknown function repository")
    mapped=set(); incomplete=False
    perspectives=unique(document["perspectives"],"perspective")
    require(set(perspectives)=={"intent","forward","backward"},"All three discovery perspectives must be accounted for")
    for perspective in perspectives.values():
        if perspective["status"]=="complete":
            check_refs(perspective["sources"],verifier)
        else:
            check_refs(perspective["sources"],verifier,False)
            incomplete=True
    for entity in document.get("entities",[]):
        require(entity["type"]!="ai_function" and entity["id"] not in funcs,"Function IDs belong in functions, not supporting entities")
    unique(document.get("entities",[]),"id")
    for cid,c in candidates.items():
        check_refs(c["sources"],verifier)
        require(set(c["function_ids"])<=set(funcs),"Candidate references unknown function")
        if cid in expected:
            f,s=expected[cid]
            require(anchor(f,s) in c["sources"],"Structural candidate must retain original source anchor")
        if c["disposition"]=="mapped":
            require(bool(c["function_ids"]),"Mapped candidate needs function IDs")
            mapped.update(c["function_ids"])
        if c["disposition"]=="unresolved": incomplete=True
    if mapped!=set(funcs):
        require(bool(document["limitations"]),"Unmapped business functions need explicit limitations")
        incomplete=True
    if not funcs:
        require(bool(document["limitations"]),"No discovered functions requires explicit limitations")
        incomplete=True
    if protocol=="2.0":
        incomplete = not topology.validate_topology(document,index,verifier) or incomplete
    return not incomplete

def validate_actions(document,index,structural,discovery,verifier):
    modern=discovery["schema_version"]=="2.0"
    validate("capability-inventory" if modern else "action-inventory",document); identity(document,index)
    acts=unique(document["actions"],"id"); sinks=unique(document["sinks"],"id")
    funcs={f["id"] for f in discovery["functions"]}; coverage=unique(document["function_coverage"],"function_id")
    expected=surfaces(structural,{"action_sink"})
    require(set(expected)<=set(sinks),"Missing action sink dispositions")
    require(set(coverage)==funcs,"Each discovered function needs action coverage")
    if modern:
        occupied={e["id"] for key in ("functions","agents","workflows","entities") for e in discovery.get(key,[])}
        require(not set(acts) & occupied,"Capability identifiers collide with topology")
    for a in acts.values():
        require(set(topology.functions_for(a))<=funcs,"Unknown action function")
        if modern: topology.validate_capability_scope(a,discovery)
        check_refs(a["sources"],verifier)
    incomplete=False
    for sid,s in sinks.items():
        check_refs(s["sources"],verifier)
        require(set(s["action_ids"])<=set(acts),"Unknown action ID")
        if sid in expected:
            f,surface=expected[sid]
            require(anchor(f,surface) in s["sources"],"Action sink must retain original source anchor")
        if s["disposition"]=="mapped": require(bool(s["action_ids"]),"Mapped sink requires actions")
        elif s["disposition"]=="unresolved": incomplete=True
    for fid,c in coverage.items():
        check_refs(c["sources"],verifier)
        present=any(fid in topology.functions_for(a) for a in acts.values())
        if c["status"]=="mapped": require(present,"Function coverage needs an action")
        elif c["status"]=="no_actions": require(not present,"No-actions declaration conflicts with actions")
        else: incomplete=True
    if modern:
        workflows={w["id"] for w in discovery["workflows"]}
        review=unique(document["workflow_coverage"],"workflow_id")
        require(set(review)==workflows,"Each discovered workflow needs capability coverage")
        for wid,c in review.items():
            check_refs(c["sources"],verifier)
            present=any(wid in a["workflow_ids"] for a in acts.values())
            if c["status"]=="mapped": require(present,"Workflow coverage needs a capability")
            elif c["status"]=="no_actions": require(not present,"No-actions declaration conflicts with capabilities")
            else: incomplete=True
    return not incomplete
