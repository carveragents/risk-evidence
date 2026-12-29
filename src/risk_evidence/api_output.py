"""Normalize unambiguous model JSON envelopes, never invent analysis content."""
from .contracts import EvidenceError, validate
import re

ALIASES={
    "function-discovery.json":("function_discovery","business_discovery","business-discovery","business-discovery.json","discovery"),
    "action-inventory.json":("action_inventory","capability_inventory","capability-inventory","capability-inventory.json","capabilities"),
    "control-inventory.json":("control_inventory","controls"),
    "function-findings.json":("function_findings","findings"),
    "evidence.jsonl":("evidence","records","evidence_records"),
}
SIGNATURES={"function-discovery.json":("functions","business_functions","agents","workflows","candidates","structural_candidates"),"action-inventory.json":("actions","sinks","function_coverage","workflow_coverage"),"control-inventory.json":("controls","function_coverage"),"function-findings.json":("findings",)}
WRAPPERS={"documents","artifacts","result","output"}
IDENTITY_FIELDS=("schema_version","system_id","run_id","catalog_version")


def normalize_stage_output(raw,templates,schemas=None,reader=None):
    """Accept direct documents, exact filename maps and unambiguous aliases.

    Do not discard unknown fields, merge conflicting documents, or guess
    substantive analysis. The existing validators still check contracts.
    """
    if not isinstance(raw,dict):raise EvidenceError("API output must be a JSON object")
    obj=raw
    for _ in range(3):
        if len(obj)==1 and next(iter(obj)) in WRAPPERS and isinstance(next(iter(obj.values())),dict):obj=next(iter(obj.values()))
        else:break
    if len(templates)==1:
        filename=next(iter(templates))
        # A domain document itself is easier for the model to produce than a
        # wrapper whose key is an arbitrary filesystem filename.
        if set(SIGNATURES.get(filename,())) & set(obj) and not (set(obj)&set(templates)):
            if not (len(obj)==1 and next(iter(obj)) in ALIASES.get(filename,()) and isinstance(next(iter(obj.values())),dict)):
                obj={filename:obj}
    normalized={}
    for key,value in obj.items():
        matches=[filename for filename in templates if key==filename or key==filename.rsplit(".",1)[0] or key in ALIASES.get(filename,())]
        if len(matches)!=1 or matches[0] in normalized:
            safe_keys=[k if isinstance(k,str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,80}",k) else "[unrecognized key]" for k in list(obj)[:12]]
            raise EvidenceError("API output has unexpected or duplicate artifact key(s); expected "+", ".join(templates)+"; received keys: "+", ".join(safe_keys))
        normalized[matches[0]]=value
    if set(normalized)!=set(templates):raise EvidenceError("API output is missing required artifacts: "+", ".join(sorted(set(templates)-set(normalized))))
    for filename,value in normalized.items():
        template=templates[filename]
        if filename.endswith(".jsonl"):
            if isinstance(value,dict) and set(value)=={"records"}:value=value["records"]
            if not isinstance(value,list):raise EvidenceError(f"API output for {filename} must be an array of records")
        else:
            if filename=="function-findings.json" and isinstance(value,list):value={"findings":value}
            if not isinstance(value,dict):raise EvidenceError(f"API output for {filename} must be an object")
            value=dict(value)
            if filename=="function-discovery.json":
                for alias,key in (("business_functions","functions"),("structural_candidates","candidates"),("candidate_dispositions","candidates"),("discovery_perspectives","perspectives")):
                    if alias in value:
                        if key in value:raise EvidenceError(f"Conflicting discovery collections: {alias} and {key}")
                        value[key]=value.pop(alias)
                # The deterministic structural ledger will reconcile omitted rows.
                value.setdefault("candidates",[])
            # Identity fields are deterministic run metadata; insert only when
            # omitted. An explicit conflicting identity is left for validation.
            for key in IDENTITY_FIELDS:
                if key in template:value.setdefault(key,template[key])
        if schemas and not filename.endswith(".jsonl"):
            contract=schemas[filename]
            missing=set(contract.get("required",[]))-set(value)
            if missing:raise EvidenceError(f"API output for {filename} is missing required fields: "+", ".join(sorted(missing)))
            if contract.get("additionalProperties") is False:
                unknown=set(value)-set(contract.get("properties",{}))
                if unknown:raise EvidenceError(f"API output for {filename} contains unrecognized top-level fields")
            for key,rule in contract.get("properties",{}).items():
                if key in value and rule.get("type")=="array" and not isinstance(value[key],list):
                    raise EvidenceError(f"API output for {filename} has non-array field {key}")
        if filename=="function-discovery.json" and reader is not None:
            # Model-generated string anchors and catalog objects are converted
            # against the same index as semantic dependencies. Candidate anchors
            # are handled by the separate deterministic reconciliation pass.
            for collection in ("functions","agents","workflows","perspectives","entities"):
                converted=[]
                for row in value.get(collection,[]):
                    if isinstance(row,dict) and isinstance(row.get("sources"),list):
                        refs=[reader.dependency(ref) for ref in row["sources"]]
                        if any(ref is None for ref in refs):raise EvidenceError(f"Discovery {collection} contains an unresolvable indexed source reference")
                        row={**row,"sources":refs}
                    converted.append(row)
                if collection in value:value[collection]=converted
            validate("business-discovery",{**value,"candidates":[]})
        normalized[filename]=value
    return normalized


def restore_control_hashes(document, reader):
    """Restore short copy omissions only in API citations, never accepted artifacts."""
    repairs = []
    for group in ("controls", "function_coverage"):
        if group not in document:
            continue
        document[group] = list(document[group])
        for i, row in enumerate(document[group]):
            if not isinstance(row, dict) or not isinstance(row.get("sources"), list):
                continue
            refs = list(row["sources"])
            for j, ref in enumerate(refs):
                if not isinstance(ref, dict):
                    continue
                supplied = ref.get("content_hash")
                if not isinstance(supplied, str) or not re.fullmatch("[0-9a-f]{60,63}", supplied):
                    continue
                identity = (ref.get("source_id"), ref.get("path"))
                if not all(isinstance(k, str) for k in identity):
                    continue
                indexed = reader.refs.get(identity)
                if not indexed:
                    continue
                expected = indexed["content_hash"]
                omitted = len(expected) - len(supplied)
                if not any(expected[:k] + expected[k+omitted:] == supplied for k in range(len(supplied)+1)):
                    continue
                restored = {**ref, "content_hash": expected}
                reader.verifier.check(restored)
                refs[j] = restored
                repairs.append({"location": f"{group}[{i}].sources[{j}]", "omitted_chars": omitted})
            document[group][i] = {**row, "sources": refs}
    return repairs
