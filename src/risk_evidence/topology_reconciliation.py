"""Reconcile reserved topology nominations without discarding distinct agents."""
from .contracts import EvidenceError
from .topology import require

COLLECTION_FOR_TYPE={"ai_function":"functions","business_function":"functions","agent":"agents","application":"agents","workflow":"workflows"}
RESERVED=set(COLLECTION_FOR_TYPE)|{"capability","control"}
REVIEW_PROMPT="""Review these generic topology nominations against the already discovered business functions, agents/applications and workflows. A nomination may be an alias for an existing dedicated node, or a genuinely distinct node. Do not assume that similar names or overlapping responsibilities prove identity. Read indexed source if needed. Return JSON {"resolutions":[{"entity_id": exact nomination ID,"disposition":"alias" or "unresolved","target_id": exact existing dedicated node ID or null,"rationale": explanation,"sources":[exact indexed source references supporting the identity]}]}. An agent nomination may refer to the same graph represented as an application; if so, explain that classification overlap with source proof. If genuinely distinct or uncertain, return unresolved and explain what additional node/links need review. Do not invent source references or silently remove a nomination."""


def compatible(nomination,target,collection,strict_kind=True):
    if strict_kind and collection=="agents" and target.get("kind")!=nomination["type"]:return False
    repos=nomination.get("repository_ids")
    if repos is not None:
        target_repos=target.get("repository_ids",list({s["source_id"] for s in target.get("sources",[])}))
        if set(repos)!=set(target_repos):return False
    return True


def _review(nomination,disposition,rationale,target=None,sources=None):
    return {"nomination":nomination,"disposition":disposition,"target_id":target,"rationale":rationale,"sources":sources or []}


def reconcile_topology(doc,semantic_doc,session,reader):
    """Keep original nominations in a review ledger, never as generic nodes."""
    nominations=[e for e in doc.get("entities",[]) if e["type"] in RESERVED]
    if not nominations:return {"nominations":0,"aliases":0,"deferred":0,"unresolved":0}
    doc["entities"]=[e for e in doc["entities"] if e["type"] not in RESERVED]
    review=[];pending=[]
    for n in nominations:
        if n["type"] in ("capability","control"):
            review.append(_review(n,"deferred","Retained as a nomination for the dedicated capability/control discovery stage; implementation is unverified."));continue
        collection=COLLECTION_FOR_TYPE[n["type"]]
        matches=[node for node in doc[collection] if compatible(n,node,collection) and (node["id"]==n["id"] or node["name"].strip().casefold()==n["name"].strip().casefold())]
        if len(matches)==1:
            target=matches[0]
            review.append(_review(n,"alias","Unique compatible dedicated node with matching ID or name and repository scope; retained the original nomination as an alias, not independent proof.",target["id"],target["sources"]))
        else:pending.append(n)
    error=None
    if pending:
        proposals={}
        try:
            result=session.generate(REVIEW_PROMPT,{"nominations":pending,"functions":doc["functions"],"agents":doc["agents"],"workflows":doc["workflows"],"semantic_notes":semantic_doc["files"],"source_catalog":reader.catalog},reader)
            rows=result.get("resolutions",[])
            if isinstance(rows,list):
                for row in rows:
                    if isinstance(row,dict) and isinstance(row.get("entity_id"),str):
                        key=row["entity_id"];proposals[key]=row if key not in proposals else None
        except EvidenceError as exc:error=str(exc)
        for n in pending:
            row=proposals.get(n["id"])
            collection=COLLECTION_FOR_TYPE[n["type"]]
            target=next((x for x in doc[collection] if isinstance(row,dict) and x["id"]==row.get("target_id") and compatible(n,x,collection,strict_kind=False)),None)
            rationale=row.get("rationale") if isinstance(row,dict) else None
            raw_refs=row.get("sources") if isinstance(row,dict) else None
            refs=[reader.dependency(r) for r in raw_refs] if isinstance(raw_refs,list) else []
            if (target and row.get("disposition")=="alias" and isinstance(rationale,str) and rationale.strip() and refs and all(r is not None for r in refs)):
                review.append(_review(n,"alias",rationale,target["id"],refs))
            else:
                review.append(_review(n,"unresolved",rationale if isinstance(rationale,str) and rationale.strip() else "No supported alias was established; assess whether this nomination is a distinct topology node."))
    # If the model used an alias in a structured topology reference, resolve it
    # only within the matching kind; validators still check graph relationships.
    aliases={key:{} for key in ("functions","agents","workflows")}
    for row in review:
        if row["disposition"]=="alias":aliases[COLLECTION_FOR_TYPE[row["nomination"]["type"]]][row["nomination"]["id"]]=row["target_id"]
    for collection in ("agents","workflows","candidates"):
        for node in doc.get(collection,[]):
            for field,kind in (("function_ids","functions"),("agent_ids","agents")):
                if isinstance(node.get(field),list):node[field]=list(dict.fromkeys(aliases[kind].get(v,v) for v in node[field]))
    doc["topology_review"]=review
    unresolved=sum(r["disposition"]=="unresolved" for r in review)
    if unresolved:doc["limitations"].append(f"{unresolved} reserved topology nomination(s) could not be reconciled to dedicated nodes; review before a complete commit.")
    return {"nominations":len(nominations),"aliases":sum(r["disposition"]=="alias" for r in review),"deferred":sum(r["disposition"]=="deferred" for r in review),"unresolved":unresolved,"follow_up_error":bool(error)}
