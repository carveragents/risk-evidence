"""Historical comparison differentiates source and extraction changes."""
from .workflow import semantic_hash,provenance_hash
from .contracts import EvidenceError

def compare(workflow,a,b):
    if workflow.protocol(a)!=workflow.protocol(b):
        raise EvidenceError("Cannot compare different analysis protocols: business-function identities differ. Retain both runs and establish a new baseline.")
    ma,ia,ea,fa=workflow.snapshot(a)
    mb,ib,eb,fb=workflow.snapshot(b)
    mode_a=fa.get("analysis_mode","exhaustive"); mode_b=fb.get("analysis_mode","exhaustive")
    if mode_a!=mode_b:
        raise EvidenceError("Cannot compare flow-first risk scenarios to exhaustive clause findings; establish a new baseline with the same profile.")
    old={(r["source_id"],r["path"]):r["content_hash"] for r in workflow.index(a)["files"]}
    new={(r["source_id"],r["path"]):r["content_hash"] for r in workflow.index(b)["files"]}
    changed={k for k in old.keys()&new.keys() if old[k]!=new[k]}
    source={"new":[list(k) for k in sorted(new.keys()-old.keys())],"modified":[list(k) for k in sorted(changed)],
            "not_indexed_now":[list(k) for k in sorted(old.keys()-new.keys())],"unchanged":sum(old[k]==new[k] for k in old.keys()&new.keys())}
    older={r["id"]:r for r in ea}; newer={r["id"]:r for r in eb}
    evidence=[]
    for eid in sorted(older.keys()|newer.keys()):
        x,y=older.get(eid),newer.get(eid)
        if x is None: status="new"
        elif y is None: status="not_rediscovered"
        else:
            sem,prov=semantic_hash(x)!=semantic_hash(y),provenance_hash(x)!=provenance_hash(y)
            status="claim_and_provenance_changed" if sem and prov else "claim_changed" if sem else "provenance_changed" if prov else "unchanged"
        anchors={(s["source_id"],s["path"]) for r in (x,y) if r for s in r["sources"]}
        evidence.append({"id":eid,"status":status,"revision_before":x["revision"] if x else None,
                         "revision_after":y["revision"] if y else None,"cited_source_bytes_changed":bool(anchors & (changed | (old.keys()-new.keys()) | (new.keys()-old.keys()))),
                         "note":"Failure to rediscover is not proof of removal." if y is None else ""})
    old_functions={e["id"]:e for e in ia["entities"] if e["type"]=="ai_function"} or {e["id"]:e for e in ia["entities"] if e["type"]=="business_function"}
    new_functions={e["id"]:e for e in ib["entities"] if e["type"]=="ai_function"} or {e["id"]:e for e in ib["entities"] if e["type"]=="business_function"}
    functions=[{"id":k,"status":"new" if k not in old_functions else "not_rediscovered" if k not in new_functions else "changed" if old_functions[k]!=new_functions[k] else "unchanged"} for k in sorted(old_functions.keys()|new_functions.keys())]
    return {"from":a,"to":b,"source":source,"evidence":evidence,"functions":functions,
            "scope_changed":ma["config_hash"]!=mb["config_hash"],
            "catalog_before":fa["catalog_version"],"catalog_after":fb["catalog_version"],"catalog_changed":fa["catalog_version"]!=fb["catalog_version"],
            "limitations":["Source difference is not necessarily a semantic change; changed claims with unchanged cited bytes may reflect extraction or uncited dependencies."]}
