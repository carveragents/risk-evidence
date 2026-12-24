"""Reconcile discovery against a deterministic structural ledger.

The model supplies dispositions, never the authoritative candidate identity or
original source anchor. Missing or unverified decisions remain unresolved.
"""
from collections import Counter
from .contracts import EvidenceError, schema
from .discovery import require
from .security import contains_secret

RECONCILE_PROMPT = """Review only the listed structural candidates against the discovered business functions, agents and workflows. Each candidate is a heuristic lead, not necessarily an AI function. Use its actual source excerpt and read_source if necessary; be explicit about uncertainty. Return JSON {"dispositions": [{"id": exact candidate ID, "disposition": one allowed value, "function_ids": [existing business function IDs], "rationale": nonempty string, "sources": [optional additional exact indexed source references]}]}. Return a decision for EVERY listed ID. Do not invent function IDs. Map a candidate only when evidence connects it to a business function. For irrelevant deterministic plumbing, test-only and shared infrastructure, describe why. If the source or relationship cannot be established, use unresolved rather than guessing."""
BATCH_SIZE = 18


def _unresolved(original, reason):
    return {**original,"disposition":"unresolved","function_ids":[],"rationale":reason}


def _decision(original,row,function_ids,reader,allowed):
    """Reconstruct original immutable fields, and verify only model-supplied decisions."""
    if not isinstance(row,dict):return _unresolved(original,"API omitted this structural candidate; review required.")
    disposition=row.get("disposition");ids=row.get("function_ids");rationale=row.get("rationale")
    if (not isinstance(disposition,str) or disposition not in allowed or not isinstance(ids,list)
        or not all(isinstance(i,str) and i in function_ids for i in ids) or (disposition=="mapped" and not ids)
        or not isinstance(rationale,str) or not rationale.strip()):
        return _unresolved(original,"API returned an invalid disposition or business-function reference; review required.")
    sources=list(original["sources"])
    additional=row.get("sources",[])
    if not isinstance(additional,list):return _unresolved(original,"API returned invalid extra source references; review required.")
    for reference in additional:
        resolved=reader.dependency(reference)
        if resolved is None:return _unresolved(original,"API supplied a source reference that could not be matched to the index; review required.")
        if resolved not in sources:sources.append(resolved)
    return {**original,"disposition":disposition,"function_ids":list(dict.fromkeys(ids)),"rationale":rationale,"sources":sources}


def _source_excerpt(row,reader):
    ref=row["sources"][0]
    value,reason=reader.text({k:ref[k] for k in ("source_id","path","content_hash")})
    if reason:return {"source_unavailable":reason}
    lines=value.splitlines();start=max(1,ref.get("line_start",1)-5);end=min(len(lines),ref.get("line_end",start)+5,start+24)
    excerpt="\n".join(f"{i}: {lines[i-1]}" for i in range(start,end+1))
    return {"source_excerpt":excerpt[:6000],"excerpt_truncated":len(excerpt)>6000}


def reconcile_discovery(doc,template,semantic_doc,session,reader,*,follow_up=True):
    """Return a full structural ledger plus the independently nominated candidates."""
    require(isinstance(doc.get("limitations"),list),"Discovery output requires a limitations list")
    expected={row["id"]:row for row in template["candidates"]}
    proposed=doc.get("candidates",[])
    require(isinstance(proposed,list) and all(isinstance(row,dict) and isinstance(row.get("id"),str) for row in proposed),"Invalid discovery candidate list")
    counts=Counter(row["id"] for row in proposed)
    by_id={row["id"]:row for row in proposed if counts[row["id"]]==1}
    allowed=set(schema("business-discovery")["properties"]["candidates"]["items"]["properties"]["disposition"]["enum"])
    functions=doc["functions"];function_ids={f["id"] for f in functions}
    decisions={cid:_decision(original,by_id.get(cid),function_ids,reader,allowed) for cid,original in expected.items()}
    # A model can nominate new evidence from intent/forward/backward reading,
    # but cannot mint extra structural IDs that did not come from the index.
    extras=[row for row in proposed if row["id"] not in expected and row.get("perspective")!="structural"]
    ignored=sum(row["id"] not in expected and row.get("perspective")=="structural" for row in proposed)
    if ignored:doc["limitations"].append(f"Ignored {ignored} model-nominated structural ID(s) absent from the index. Independently discovered non-structural candidates remain separate.")
    pending=[cid for cid,row in decisions.items() if row["disposition"]=="unresolved"]
    notes={(r["source"]["source_id"],r["source"]["path"]):r["summary"] for r in semantic_doc["files"]}
    calls=0; follow_up_error=None
    for offset in range(0,len(pending) if follow_up else 0,BATCH_SIZE):
        batch=pending[offset:offset+BATCH_SIZE]
        items=[]
        for cid in batch:
            row=expected[cid];ref=row["sources"][0]
            items.append({**row,"semantic_summary":notes.get((ref["source_id"],ref["path"]),"")[:3500],**_source_excerpt(row,reader)})
        try:
            result=session.generate(RECONCILE_PROMPT,{"candidates":items,"allowed_dispositions":sorted(allowed),"functions":functions,"agents":doc.get("agents",[]),"workflows":doc.get("workflows",[]),"source_catalog":reader.catalog},reader)
            calls+=1
        except EvidenceError as exc:
            # Keep previously valid decisions and make an incomplete draft
            # inspectable; no invalid or incomplete result is committed silently.
            follow_up_error=str(exc) if not contains_secret(str(exc)) else "Follow-up failed; sensitive diagnostic withheld"
            doc["limitations"].append("The bounded follow-up candidate reconciliation did not complete; unresolved candidates remain available for review. "+follow_up_error)
            break
        rows=result.get("dispositions",[])
        if not isinstance(rows,list):continue
        rows=[r for r in rows if isinstance(r,dict) and isinstance(r.get("id"),str) and r["id"] in batch]
        counts=Counter(r["id"] for r in rows)
        for row in rows:
            cid=row["id"]
            if counts[cid]==1:decisions[cid]=_decision(expected[cid],row,function_ids,reader,allowed)
    doc["candidates"]=list(decisions.values())+extras
    unresolved=[cid for cid,row in decisions.items() if row["disposition"]=="unresolved"]
    if unresolved:doc["limitations"].append(f"{len(unresolved)} of {len(expected)} structural candidates remain unresolved after API reconciliation; review required before a complete commit.")
    if not follow_up:doc["limitations"].append("Light profile: omitted candidate follow-up conversations; unresolved leads remain in the ledger.")
    mapped={fid for row in doc["candidates"] if row.get("disposition")=="mapped" for fid in row.get("function_ids",[])}
    if function_ids-mapped:doc["limitations"].append("Business functions without a mapped candidate remain incomplete: "+", ".join(sorted(function_ids-mapped)))
    return {"indexed_candidates":len(expected),"initial_missing":len(set(expected)-set(by_id)),"follow_up_candidates":len(pending),"follow_up_batches_completed":calls,"unresolved_after_reconciliation":len(unresolved),"follow_up_error":follow_up_error}
