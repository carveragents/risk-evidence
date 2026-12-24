"""Collect the insurer matrix in bounded, independently checked batches."""
from copy import deepcopy
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
import sys
from .contracts import ApiBudgetExceeded, EvidenceError, canonical, digest, read_json, stable_id
from .security import reject_secrets
from .discovery import require
from .provenance import SourceVerifier
from .function_findings import DIRECT
from .evidence_context import compact_context, CONTEXT_VERSION, CONTEXT_INSTRUCTIONS

BATCH_SIZE = 10
BATCH_VERSION = "evidence-batches-3"
BATCH_PROMPT = """Assess ONLY the supplied function/signal rows. Return exactly the two required artifacts, evidence.jsonl (array) and function-findings.json (object containing findings). Use actual source with read_source when needed. Include every requested row, even if uncertain. Every proof source must be represented in context.scope with exact repository ID, commit and inspected paths. Not found requires adequate inspected scope and scope_complete=true; otherwise use could_not_be_determined. Without observed test execution proof use result=not_observed, tested_version=null, executed_on=null, same_version=not_applicable. Do not invent production alignment or claim a test was run. Include mechanism_state and inspection_state independently of evidence status. Use not_inspected only when no targeted inspection was performed; inconclusive for inspected but ambiguous evidence; external_only for evidence requiring deployed configuration, GitHub branch protection/PR approvals, CI run results, runtime logs, or another external system; inaccessible for a specific blocked source. Never label a signal not_found merely because it is external or not inspected. Cite local CI/workflow and test definitions independently of evidence of actual execution. For every unresolved row, explain the concrete reason in context.limitations or context.out_of_scope, the missing evidence and where to obtain it. Do not leave generic awaiting-investigation placeholders when inspection was performed. Use distinct stable identity_key values for different claims. Do not repeat unrelated evidence or findings. For the requested signals, look for source-backed independent outcome confirmation, false-success pathways, alternate control routes, environmental assumptions, mutable prompts, and containment of external effects. Distinguish source implementation from production deployment and approved business mandates. Record only relevant observations; missing context is not proof of a failure."""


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
                     binding, draft, record, harness, model, normalize, atomic_doc, now, reuse=True,
                     workers=1, reader_factory=None):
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
    rejected_rows = {}
    stats = {"proof_roles_repaired":0,"seed_rows":0,"batch_requests":0,"reused_batches":0,"scope_entries_restored":0,"reused_batch_usage":{},"workers":workers}
    # The batch binding pins source, run, model, inputs and requested row
    # identities. A context optimization can coexist with validated older
    # responses; retain the individual context provenance instead of throwing
    # away paid work or relabeling old checkpoints as newly generated.
    context_versions = defaultdict(int)
    legacy_context = "legacy-context-2" if template["catalog_version"]=="insurer-v1.0" else "legacy-context-3"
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
                # Documentary supporting material is not direct proof of an
                # implemented control. Preserve it as context when direct
                # proof independently exists, or the answer is already uncertain.
                def direct_ok(ref):
                    cls=set(evidence.get(ref["evidence_id"],{}).get("classification",[]))
                    return bool(cls & DIRECT) or (f["signal_id"].startswith("Q10.") and bool(cls & {"test_defined","test_observed"}))
                has_direct=any(ref["role"]=="direct" and direct_ok(ref) for ref in f["proof"])
                for ref in f["proof"]:
                    if ref["role"]=="direct" and not direct_ok(ref) and (has_direct or f["status"]=="could_not_be_determined") and f["applicability"]!="not_applicable" and f["status"]!="not_found":
                        ref["role"]="context";stats["proof_roles_repaired"]+=1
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
                rejected_rows.pop(key,None)
                accepted.update({e["id"]:e for e in linked})
                if valid:
                    complete_keys.add(key)
            except (EvidenceError, KeyError, TypeError, ValueError) as exc:
                # Raw response remains in checkpoint; do not accept invalid claims.
                errors[type(exc).__name__] += 1
                msg=str(exc)
                issue=("proof_scope_mismatch" if "proof is not explicitly linked" in msg else
                       "invalid_proof_role" if "direct proof requires" in msg else
                       "conflicting_evidence_identity" if "stable evidence identity" in msg else "invalid_finding")
                rejected_rows[key]=issue
        return len(seen)

    if seed is not None:
        stats["seed_rows"] = merge(seed, set(rows))

    path = draft/"api-evidence-batches.json"
    require(not path.is_symlink() and (not path.exists() or path.is_file()), "Unsafe evidence batch checkpoint")
    batch_binding = {**binding,"batch_version":BATCH_VERSION if template["catalog_version"]=="insurer-v1.0" else "evidence-batches-3"}
    saved = {"binding":batch_binding,"batches":{}}
    if reuse and path.exists():
        prior = read_json(path); reject_secrets(prior)
        if prior.get("binding") == batch_binding:
            saved = prior
    by_function = defaultdict(list)
    for key in rows:
        if key not in complete_keys:
            by_function[key[0]].append(key)
    jobs = []
    pending = []
    for keys in by_function.values():
        for start in range(0,len(keys),BATCH_SIZE):
            wanted = keys[start:start+BATCH_SIZE]
            key = digest(canonical(wanted))
            jobs.append((key,wanted))
            pending.append((key,wanted))

    def missing_jobs(candidates):
        missing=[]
        for key,wanted in candidates:
            entry=saved["batches"].get(key)
            if entry:
                require(digest(canonical(entry["response"]))==entry["sha256"],"Evidence batch checkpoint integrity mismatch")
                session.actual_models.update(entry.get("actual_models",[]));session.actual_providers.update(entry.get("actual_upstream_providers",[]))
                stats["reused_batches"]+=1
                context_versions[entry.get("context_version",legacy_context)]+=1
                for k,v in entry.get("usage",{}).items():stats["reused_batch_usage"][k]=stats["reused_batch_usage"].get(k,0)+v
            else:missing.append((key,wanted))
        return missing

    pending=missing_jobs(pending)
    repair_context={}

    # All conversations use the same immutable prerequisite view. The worker
    # never accesses the registry, draft, checkpoint or shared merge state.
    prior=deepcopy(context.get("prerequisite_documents",{}))
    prior.get("discover",{}).get("function-discovery.json",{}).pop("candidates",None)
    prior.get("discover",{}).get("function-discovery.json",{}).pop("topology_review",None)
    prior.get("actions",{}).get("action-inventory.json",{}).pop("sinks",None)

    def templates(wanted):
        return {"evidence.jsonl":[],"function-findings.json":{**template,"findings":[rows[k] for k in wanted]}}

    def generate(job):
        job_id,wanted=job
        batch_context={**context,"draft_templates":templates(wanted),"requested_findings":[list(k) for k in wanted]}
        if "prerequisite_documents" in context:batch_context["prerequisite_documents"]=prior
        if "insurer_catalog" in context:
            wanted_signals={sid for _,sid in wanted}
            full=context["insurer_catalog"]
            batch_context["insurer_catalog"]={**full,"groups":[
                {**g,"signals":[signal for signal in g["signals"] if signal["id"] in wanted_signals]}
                for g in full["groups"] if any(signal["id"] in wanted_signals for signal in g["signals"])]}
        prompt=BATCH_PROMPT
        version=legacy_context
        if template["catalog_version"]!="insurer-v1.0":
            prompt += " Assess the inspected source path separately from production uncertainty. Report partial or absent controls on a specific path even if other routes are unknown. Set scope_complete when the specific question was adequately searched within recorded scope, not when every production system was observed. Use external_only when information must come from outside the supplied inputs; specify exact artifacts and missing facts. A policy can corroborate intent but not execution. Use context for documentary proof that does not establish direct implementation."
            batch_context=compact_context({**context,"prerequisite_documents":prior},wanted,templates(wanted))
            prompt += CONTEXT_INSTRUCTIONS
            version=CONTEXT_VERSION
        if job_id in repair_context:
            batch_context["collection_validation_issues"]=repair_context[job_id]
            prompt += " Targeted repair after rejected analysis. Re-inspect these specific rows; use exact function IDs in evidence entity_ids, classify direct and contextual proof correctly, and use distinct identity keys for distinct claims. Do not make claims merely to pass validation."
        local=session.fork() if workers>1 else session
        local_reader=reader_factory() if workers>1 else reader
        before=dict(getattr(local,"usage",{}))
        raw=local.generate(prompt,batch_context,local_reader)
        return {"response":raw,"sha256":digest(canonical(raw)),
                "context_version":version,"context_sha256":digest(canonical(batch_context)),
                "instructions_sha256":digest(prompt.encode("utf-8")),"context_bytes":len(canonical(batch_context)),
                "actual_models":sorted(local.actual_models),"actual_upstream_providers":sorted(local.actual_providers),
                "usage":{k:v-before.get(k,0) for k,v in getattr(local,"usage",{}).items()}}, getattr(local_reader,"reads",0)

    def checkpoint(job,result):
        entry,reads=result
        key,_=job
        reject_secrets(entry)
        require(w.registry.stage(rid,"evidence")==record and w.stage_documents(rid,"evidence",record)==original,
                "Evidence draft changed during API collection")
        saved["batches"][key]=entry
        if not path.exists():path.touch(mode=0o600,exist_ok=False)
        atomic_doc(path,saved)
        stats["batch_requests"]+=1
        context_versions[entry["context_version"]]+=1
        if workers>1:
            session.actual_models.update(entry["actual_models"])
            session.actual_providers.update(entry["actual_upstream_providers"])
            for k,v in entry["usage"].items():session.usage[k]+=v
            if reader is not None:reader.reads+=reads
        print(f"Evidence: {stats['reused_batches']+stats['batch_requests']}/{len(jobs)} batches checkpointed",file=sys.stderr,flush=True)

    def run_pending(pending):
        print(f"Evidence: {len(jobs)} batches, {stats['reused_batches']} reused, {len(pending)} remaining; up to {workers} concurrent calls",file=sys.stderr,flush=True)
        failure=None
        try:
            if workers==1:
                for job in pending:checkpoint(job,generate(job))
            elif pending:
                # Only keep a bounded number in flight. On failure, stop admitting
                # new work and drain successful in-flight batches to checkpoints.
                require(reader_factory is not None,"Parallel evidence requires independent source readers")
                with ThreadPoolExecutor(max_workers=workers) as pool:
                    remaining=iter(pending)
                    active={}
                    def submit():
                        job=next(remaining,None)
                        if job is not None:active[pool.submit(generate,job)]=job
                    for _ in range(min(workers,len(pending))):submit()
                    while active:
                        done,_=wait(active,return_when=FIRST_COMPLETED)
                        for future in done:
                            job=active.pop(future)
                            try:result=future.result()
                            except Exception as exc:
                                if failure is None:failure=exc
                            else:checkpoint(job,result)
                        if failure is None:
                            for _ in done:submit()
                if failure is not None:raise failure
        except ApiBudgetExceeded as exc:
            raise ApiBudgetExceeded(
                f"{exc}. {len(saved['batches'])} evidence batch(es) checkpointed in {path}. "
                "Retry with the same system, run, provider and model; saved batches will be reused. "
                "Invocation limits reset on retry. Adjust --max-input-chars or --max-requests if needed.") from exc

    run_pending(pending)

    # Always merge in canonical job order, regardless of completion order.
    # This preserves existing stable-ID collision and validation semantics.
    def merge_jobs(batch_jobs):
        for key,wanted in batch_jobs:
            raw=saved["batches"][key]["response"]
            try:
                docs=normalize(raw,templates(wanted),schemas,reader)
                merge(docs,set(wanted))
            except (EvidenceError, KeyError, TypeError, ValueError):
                errors["invalid_batch"]+=1
                for k in wanted:rejected_rows.setdefault(k,"invalid_batch")
    merge_jobs(jobs)
    # One bounded repair pass for new-catalog rejections; checkpoints are
    # separate from original responses. Valid unknown answers are not retried.
    if template["catalog_version"]!="insurer-v1.0":
        repairs=[]
        for keys in by_function.values():
            unresolved=[k for k in keys if k in rejected_rows and rows[k]["finding"]=="Awaiting investigation"]
            for start in range(0,len(unresolved),BATCH_SIZE):
                wanted=unresolved[start:start+BATCH_SIZE]
                key=digest(canonical(["repair-v1",wanted]))
                repair_context[key]=[{"function_id":k[0],"signal_id":k[1],"issue":rejected_rows[k]} for k in wanted]
                repairs.append((key,wanted))
        if repairs:
            jobs.extend(repairs)
            stats["repair_batches"]=len(repairs)
            run_pending(missing_jobs(repairs));merge_jobs(repairs)
            stats["repair_rows_recovered"]=sum(k not in rejected_rows for _,wanted in repairs for k in wanted)
    # Retain only a safe error code, never unaccepted model claims or arbitrary
    # validator exception strings. The original response stays in the checkpoint.
    for k,f in rows.items():
        if f["finding"]=="Awaiting investigation":
            f["collection_issue"]=rejected_rows.get(k,"omitted_finding")
            f["finding"]="Model output did not pass collection validation; targeted reassessment required."
            f["context"]["limitations"]=["Collection issue: "+f["collection_issue"]+". Review the saved batch response; no unvalidated claim accepted."]
    stats["rejected_rows"]=[{"function_id":k[0],"signal_id":k[1],"issue":v} for k,v in sorted(rejected_rows.items())]
    # Keep only records actually referenced by final findings (including valid
    # unresolved findings); no orphaned or superseded evidence is published.
    referenced = {ref["evidence_id"] for f in rows.values() for ref in f["proof"]}
    stats.update(expected_findings=len(rows),complete_findings=len(complete_keys),
                 unresolved_findings=len(rows)-len(complete_keys),rejected=dict(errors),
                 context_versions=dict(context_versions))
    return {"evidence.jsonl":[e for eid,e in accepted.items() if eid in referenced],
            "function-findings.json":{**template,"findings":list(rows.values())}}, stats
