"""Collect the insurer matrix in bounded, independently checked batches."""
from copy import deepcopy
from collections import defaultdict
from .contracts import ApiBudgetExceeded, EvidenceError, canonical, digest, read_json, stable_id
from .security import reject_secrets
from .discovery import require
from .provenance import SourceVerifier

BATCH_SIZE = 10
BATCH_VERSION = "evidence-batches-1"
BATCH_PROMPT = """Assess ONLY the supplied function/signal rows. Return exactly the two required artifacts, evidence.jsonl (array) and function-findings.json (object containing findings). Use actual source with read_source when needed. Include every requested row, even if uncertain. Every proof source must be represented in context.scope with exact repository ID, commit and inspected paths. Not found requires adequate inspected scope and scope_complete=true; otherwise use could_not_be_determined. Without observed test execution proof use result=not_observed, tested_version=null, executed_on=null, same_version=not_applicable. Do not invent production alignment or claim a test was run. Include mechanism_state and inspection_state. Use distinct stable identity_key values for different claims. Do not repeat unrelated evidence or findings."""


def finding_key(row):
    return row["function_id"], row["signal_id"]


def restore_context(finding, evidence):
    """Derive only mechanical context fields; do not infer scope completeness."""
    context = finding["context"]
    scope = {s["source_id"]: s for s in context["scope"]}
    added = 0
    for ref in finding["proof"]:
        record = evidence.get(ref["evidence_id"])
        if not record:
            continue  # validator rejects unknown proof
        for source in record["sources"]:
            sid = source["source_id"]
            if sid not in scope:
                row = {"source_id": sid, "commit": source["commit"], "locations": [source["path"]],
                       "production_alignment": "unknown", "production_evidence_ids": []}
                context["scope"].append(row)
                scope[sid] = row
                added += 1
            elif source["path"] not in scope[sid]["locations"]:
                scope[sid]["locations"].append(source["path"])
    test = finding["test"]
    if (not any(ref["role"] == "test_execution" for ref in finding["proof"])
            and test["result"] == "not_observed" and test["tested_version"] is None
            and test["executed_on"] is None and test["same_version"] == "unknown"):
        test["same_version"] = "not_applicable"
    if (finding["status"] == "not_found" and
            (not context["scope_complete"] or not context["scope"])):
        finding.update(status="could_not_be_determined", mechanism_state="unknown",
                       inspection_state="inconclusive")
        context["limitations"].append("Insufficient recorded inspection scope to establish absence.")
        finding["finding"] = "Could not establish absence: inspected scope was insufficient. " + finding["finding"]
    return added


def prepare_documents(docs, system_id, harness, model, timestamp):
    """Map model record aliases to stable local IDs, only in ID fields."""
    docs = deepcopy(docs)
    records = docs["evidence.jsonl"]
    aliases = {}
    for e in records:
        old = e["id"]
        require(old not in aliases, "Duplicate model evidence ID")
        aliases[old] = stable_id(system_id, e["category"], e["identity_key"])
        e.update(id=aliases[old], extraction_method="static_api_analysis",
                 extracting_tool=harness+":"+model, extracted_at=timestamp, revision=1)
    for e in records:
        if "related_evidence_ids" in e:
            e["related_evidence_ids"] = [aliases.get(i, i) for i in e["related_evidence_ids"]]
    for f in docs["function-findings.json"]["findings"]:
        for ref in f["proof"]:
            ref["evidence_id"] = aliases.get(ref["evidence_id"], ref["evidence_id"])
        for scope in f["context"]["scope"]:
            scope["production_evidence_ids"] = [aliases.get(i, i) for i in scope["production_evidence_ids"]]
        f["method"] = {"found_by":"tool","tool_or_person":harness+":"+model,
                       "human_review":"not_checked","reviewer":None,"review_date":None}
    return docs


def collect_evidence(w, rid, index, original, seed, context, schemas, session, reader,
                     binding, draft, record, harness, model, normalize, atomic_doc, now, reuse=True):
    """Reuse accepted rows from a legacy response; request missing rows in batches.

    Each batch is checkpointed before interpretation. A malformed or unsupported
    row stays unresolved. Every accepted row is checked by the normal validators.
    The final merged artifact still goes through full matrix validation.
    """
    template = w.finding_template(rid, record["started"][:10])
    rows = {finding_key(f): deepcopy(f) for f in template["findings"]}
    for f in rows.values():
        f["method"]["tool_or_person"] = harness+":"+model
    accepted = {}
    complete_keys = set()
    errors = defaultdict(int)
    stats = {"seed_rows":0,"batch_requests":0,"reused_batches":0,"scope_entries_restored":0,"reused_batch_usage":{}}
    verifier = SourceVerifier(index, w.config)

    def merge(raw_docs, targets):
        prepared = prepare_documents(raw_docs, index["system_id"], harness, model, now())
        evidence = {}
        collisions = set()
        for e in prepared["evidence.jsonl"]:
            eid = e["id"]
            if eid in evidence:
                collisions.add(eid)
            evidence[eid] = e
        seen = set()
        for f in prepared["function-findings.json"]["findings"]:
            key = finding_key(f)
            if key in seen or key not in targets:
                errors["duplicate_or_unrequested_finding"] += 1
                continue
            seen.add(key)
            try:
                stats["scope_entries_restored"] += restore_context(f, evidence)
                ids = {r["evidence_id"] for r in f["proof"]}
                require(not ids & collisions, "Duplicate stable evidence identity")
                linked = []
                for eid in sorted(ids):
                    require(eid in evidence, "Missing batch evidence record")
                    e = evidence[eid]
                    if eid in accepted:
                        # Do not silently merge different claims under one identity.
                        compare = lambda x: {k:v for k,v in x.items() if k != "extracted_at"}
                        require(compare(accepted[eid]) == compare(e), "Conflicting stable evidence identity")
                        e = accepted[eid]
                    linked.append(e)
                single = {**template,"findings":[f]}
                reject_secrets(single)
                reject_secrets(linked)
                valid = w.validate_evidence(rid, linked, single, verifier, require_complete=False)
                rows[key] = f
                accepted.update({e["id"]:e for e in linked})
                if valid:
                    complete_keys.add(key)
            except (EvidenceError, KeyError, TypeError, ValueError) as exc:
                # Raw response remains in checkpoint; do not accept invalid claims.
                errors[type(exc).__name__] += 1
        return len(seen)

    if seed is not None:
        stats["seed_rows"] = merge(seed, set(rows))

    path = draft/"api-evidence-batches.json"
    require(not path.is_symlink() and (not path.exists() or path.is_file()), "Unsafe evidence batch checkpoint")
    batch_binding = {**binding,"batch_version":BATCH_VERSION}
    saved = {"binding":batch_binding,"batches":{}}
    if reuse and path.exists():
        prior = read_json(path); reject_secrets(prior)
        if prior.get("binding") == batch_binding:
            saved = prior
    by_function = defaultdict(list)
    for key in rows:
        if key not in complete_keys:
            by_function[key[0]].append(key)
    for keys in by_function.values():
        for start in range(0,len(keys),BATCH_SIZE):
            wanted = keys[start:start+BATCH_SIZE]
            key = digest(canonical(wanted))
            subtemplate = {**template,"findings":[rows[k] for k in wanted]}
            batch_templates = {"evidence.jsonl":[],"function-findings.json":subtemplate}
            # Use the accepted prerequisites and source catalog, not the full
            # 184-row draft or unrelated model outputs.
            batch_context = {**context,"draft_templates":batch_templates,
                             "requested_findings":[list(k) for k in wanted]}
            if "prerequisite_documents" in context:
                prior=deepcopy(context["prerequisite_documents"])
                prior.get("discover",{}).get("function-discovery.json",{}).pop("candidates",None)
                prior.get("discover",{}).get("function-discovery.json",{}).pop("topology_review",None)
                prior.get("actions",{}).get("action-inventory.json",{}).pop("sinks",None)
                batch_context["prerequisite_documents"]=prior
            if "insurer_catalog" in context:
                wanted_signals={sid for _,sid in wanted}
                full=context["insurer_catalog"]
                batch_context["insurer_catalog"]={**full,"groups":[
                    {**g,"signals":[signal for signal in g["signals"] if signal["id"] in wanted_signals]}
                    for g in full["groups"] if any(signal["id"] in wanted_signals for signal in g["signals"])]}
            checkpoint = saved["batches"].get(key)
            if checkpoint:
                raw = checkpoint["response"]
                require(digest(canonical(raw)) == checkpoint["sha256"], "Evidence batch checkpoint integrity mismatch")
                session.actual_models.update(checkpoint.get("actual_models",[]))
                session.actual_providers.update(checkpoint.get("actual_upstream_providers",[]))
                stats["reused_batches"] += 1
                for k,v in checkpoint.get("usage",{}).items():
                    stats["reused_batch_usage"][k]=stats["reused_batch_usage"].get(k,0)+v
            else:
                before=dict(getattr(session,"usage",{}))
                try:
                    raw = session.generate(BATCH_PROMPT,batch_context,reader)
                except ApiBudgetExceeded as exc:
                    raise ApiBudgetExceeded(
                        f"{exc}. {len(saved['batches'])} evidence batch(es) checkpointed in {path}. "
                        "Retry stage run evidence with the same system, run, provider and model; "
                        "saved batches will be reused. Invocation limits reset on retry. "
                        "For cumulative limits you can also adjust --max-input-chars or --max-requests.") from exc
                stats["batch_requests"] += 1
                saved["batches"][key] = {"response":raw,"sha256":digest(canonical(raw)),
                    "actual_models":sorted(session.actual_models),"actual_upstream_providers":sorted(session.actual_providers),
                    "usage":{k:v-before.get(k,0) for k,v in getattr(session,"usage",{}).items()}}
                reject_secrets(saved)
                require(w.registry.stage(rid,"evidence")==record and w.stage_documents(rid,"evidence",record)==original,
                        "Evidence draft changed during API collection")
                if not path.exists():path.touch(mode=0o600,exist_ok=False)
                atomic_doc(path,saved)
            try:
                docs = normalize(raw,batch_templates,schemas,reader)
                merge(docs,set(wanted))
            except (EvidenceError, KeyError, TypeError, ValueError):
                errors["invalid_batch"] += 1
    # Keep only records actually referenced by final findings (including valid
    # unresolved findings); no orphaned or superseded evidence is published.
    referenced = {ref["evidence_id"] for f in rows.values() for ref in f["proof"]}
    stats.update(expected_findings=len(rows),complete_findings=len(complete_keys),
                 unresolved_findings=len(rows)-len(complete_keys),rejected=dict(errors))
    return {"evidence.jsonl":[e for eid,e in accepted.items() if eid in referenced],
            "function-findings.json":{**template,"findings":list(rows.values())}}, stats
