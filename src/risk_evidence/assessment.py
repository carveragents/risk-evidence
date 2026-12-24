"""Portable, immutable three-scope assessments over validated scanner snapshots.

The scanner remains a source-evidence collector. Context intake never executes
target code, contacts a deployment, or upgrades an assertion to verified proof.
"""
from datetime import datetime, timezone
from pathlib import Path
import os
import re
import shutil
import tempfile
import json
from uuid import uuid4

from . import __version__
from .contracts import (EvidenceError, canonical, digest, dump, jsonl, read_json,
                        schema, stable_id, validate, artifact_versions, versioned_artifact)
from .dispositions import projection
from .assessment_scope import (VERSION, SCOPES, _origin_scope, _finding_scope, _questions,
                               _scope_summary, _capability_scenarios, _question_state)
from .assessment_execution import _events, _execution
from .function_findings import catalog
from .security import reject_secrets
from .workflow import require

SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]*$")
SCHEMA_NAMES = ("assessment", "assessment-manifest", "assessment-intake", "assessment-execution", "assessment-execution-event",
                "business-discovery", "capability-inventory", "control-inventory", "relationships", "system-inventory", "function-findings", "evidence")


def now():
    return datetime.now(timezone.utc).isoformat()


def _id(value):
    require(isinstance(value, str) and SAFE_ID.fullmatch(value) and value not in (".", ".."), "Invalid assessment identifier")
    return value


def _baseline(w, rid):
    m, inventory, records, findings = w.snapshot(rid)
    idx = w.index(rid)
    system = m["system_id"]
    repo_ids = {r["id"] for r in m["repositories"]}
    evidence = [{"id": e["id"], "scope": _origin_scope(e, repo_ids), "record": e} for e in records]
    scopes = {e["id"]: e["scope"] for e in evidence}
    rows = []
    for f in findings["findings"]:
        scope = _finding_scope(f,scopes,repo_ids)
        rows.append({"id": stable_id(system, "finding", f["function_id"]+":"+findings["catalog_version"]+":"+f["signal_id"]),
                     "scope": scope, "finding": f, "projection": projection(f)})
    sources = []
    for source in idx["repositories"] + idx["additional_evidence"]:
        sid = source["id"]
        sources.append({"id": sid, "kind": "repository" if sid in repo_ids else "unclassified_supplement",
                        "commit": source.get("commit"), "branch": source.get("branch"), "url": source.get("url"),
                        "census": source.get("census",{}), "working_tree":source.get("working_tree"),
                        "files": [{"path": v["path"], "content_hash": v["content_hash"], "bytes":v["bytes"],"text":v["text"]} for v in idx["files"] if v["source_id"] == sid],
                        "complete": source.get("complete", False)})
    refs = m["scope"]["snapshot_artifacts"]
    def artifact(name, fallback):
        return read_json(w.artifact(refs[name])) if name in refs else fallback
    # Keep proof-backed source observations, not speculative claims of loss.
    exposures = []
    for row in rows:
        if row["scope"] == "codebase" and row["projection"]["source_observation"] and row["projection"]["control_state"] in (
                "partial", "adverse_behavior", "absent_on_inspected_path"):
            exposures.append({"id": stable_id(system, "exposure", row["id"]), "finding_id": row["id"],
                              "function_id": row["finding"]["function_id"], "scope": "codebase",
                              "observation": row["projection"]["source_observation"], "status": "source_observation",
                              "evidence_ids": [p["evidence_id"] for p in row["finding"]["proof"]],
                              "limitation": "Potential exposure only; no established production incident or quantified loss."})
    version = artifact_versions(versioned_artifact({"schema_version": VERSION}))
    doc = {"schema_version": VERSION, "tool_version": __version__, "producer": version,
           "system_id": system, "run_id": rid, "assessment_id": "baseline", "parent": None,
           "created_at": m["completed_at"], "baseline_snapshot_status": w.registry.run(rid)["status"],
           "baseline_snapshot_sha256": json.loads(w.registry.run(rid)["manifest"])["sha256"],
           "source_fingerprint": m["scope"]["source_fingerprint"],
           "codebase_coverage": "assessed_within_declared_scope" if w.registry.run(rid)["status"]=="sealed" and
               all(f["scope"]=="codebase" for f in rows) else "partially_assessed",
           "sources": sources, "source_gaps":idx["gaps"], "source_limitations":idx["limitations"],
           "stage_coverage":[{"stage":s["name"],"status":s["status"]} for s in w.registry.stages(rid)],
           "ontology": {"entities": inventory["entities"],
           "discovery": artifact("business-discovery.json", {}), "capabilities": artifact("capability-inventory.json", {}),
           "relationships": artifact("relationships.json", {})},
           "controls": artifact("control-inventory.json", {}), "exposures": exposures, "evidence": evidence,
           "criteria": catalog(findings["catalog_version"]), "findings": rows,
           "open_questions": _questions(system, rows, flow_first=findings.get("analysis_mode")=="flow_first"), "context_claims": [], "scope_summary": [],
           "changes": {"added_claim_ids": [], "affected_finding_ids": []},
           "human_review": "not_checked", "disclosure_approved": False}
    if "evidence-quality.json" in refs:doc["evidence_quality"]=artifact("evidence-quality.json", {})
    if findings.get("analysis_mode")=="flow_first":
        doc["analysis_mode"]="flow_first"
        doc["flow_limitations"]=findings["flow_limitations"]
    doc["capability_scenarios"] = _capability_scenarios(doc)
    doc["scope_summary"] = _scope_summary(doc)
    return doc


def _validate_doc(doc):
    validate("assessment", doc)
    reject_secrets(doc)
    for schema_name, payload in (("business-discovery",doc["ontology"]["discovery"]),
                                  ("capability-inventory",doc["ontology"]["capabilities"]),
                                  ("relationships",doc["ontology"]["relationships"]),
                                  ("control-inventory",doc["controls"])):
        if payload:
            validate(schema_name,payload)
    rows = {r["id"]: r for r in doc["findings"]}
    questions = {q["id"]: q for q in doc["open_questions"]}
    claims = {c["id"]: c for c in doc["context_claims"]}
    evidence = {e["id"]: e for e in doc["evidence"]}
    scopes = {eid:e["scope"] for eid,e in evidence.items()}
    for name, index in (("findings", rows), ("open_questions", questions), ("context_claims", claims), ("evidence", evidence)):
        require(len(index)==len(doc[name]), "Duplicate "+name+" ID")
    entities = {e["id"] for e in doc["ontology"]["entities"]}
    require(len(entities)==len(doc["ontology"]["entities"]), "Duplicate ontology entity")
    sources = {s["id"]: s for s in doc["sources"]}
    require(len(sources)==len(doc["sources"]), "Duplicate source ID")
    repo_ids = {s["id"] for s in sources.values() if s["kind"]=="repository"}
    locations = {(s["id"], f["path"], f["content_hash"]) for s in sources.values() for f in s["files"]}
    if "evidence_quality" in doc:
        quality=validate("evidence-quality",doc["evidence_quality"])
        require(quality["system_id"]==doc["system_id"] and quality["run_id"]==doc["run_id"],"Evidence-quality run/system mismatch")
        require(len({r["id"] for r in quality["observations"]})==len(quality["observations"]),"Duplicate evidence-quality observation")
        for r in quality["observations"]:
            for ref in r["sources"]:
                require((ref["source_id"],ref["path"],ref["content_hash"]) in locations and
                        ref["commit"]==sources[ref["source_id"]]["commit"] and ref["line_start"]<=ref["line_end"],
                        "Evidence-quality source reference mismatch")
    criteria = {s["id"] for g in doc["criteria"]["groups"] for s in g["signals"]}
    for e in evidence.values():
        require(e["id"]==e["record"]["id"], "Evidence ID mismatch")
        require(e["scope"]==_origin_scope(e["record"], repo_ids), "Evidence scope mismatch")
        require(all((s["source_id"],s["path"],s["content_hash"]) in locations for s in e["record"]["sources"]), "Proof source missing from source census")
    for r in rows.values():
        f = r["finding"]
        require(f["function_id"] in entities and f["signal_id"] in criteria, "Unknown finding entity or signal")
        require(all(p["evidence_id"] in evidence for p in f["proof"]), "Unknown proof reference")
        require(all(f["function_id"] in evidence[p["evidence_id"]]["record"]["entity_ids"] for p in f["proof"]), "Proof is not linked to finding function")
        expected_scope = _finding_scope(f,scopes,repo_ids)
        require(r["scope"]==expected_scope, "Finding scope mismatch")
        require(r["projection"]==projection(f), "Finding projection mismatch")
    for q in questions.values():
        require(set(q["finding_ids"]) <= rows.keys(), "Unknown question finding")
        require(set(q["claim_ids"]) <= claims.keys(), "Unknown question claim")
        require(len(q["claim_ids"])==len(set(q["claim_ids"])) and all(claims[c]["question_id"]==q["id"] for c in q["claim_ids"]), "Question claim linkage mismatch")
        require(q["state"]==_question_state(q, claims), "Question resolution state mismatch")
    for c in claims.values():
        q = questions.get(c["question_id"])
        require(q and c["scope"] == q["scope"] and set(c["finding_ids"]) <= set(q["finding_ids"]) and
                c["id"] in q["claim_ids"], "Context claim scope or target mismatch")
        require(c["verification"]=="attributed_unverified", "Context input cannot confer independent verification")
        require(c["scope"]!="deployment" or (c.get("profile") and c.get("environment")), "Deployment input needs explicit environment and profile (unknown is permitted)")
    for exposure in doc["exposures"]:
        require(exposure["finding_id"] in rows and set(exposure["evidence_ids"]) <= evidence.keys(), "Invalid exposure links")
        r = rows[exposure["finding_id"]]
        require(r["scope"]=="codebase" and r["finding"]["function_id"]==exposure["function_id"] and
                r["projection"]["source_observation"]==exposure["observation"] and
                set(exposure["evidence_ids"])=={p["evidence_id"] for p in r["finding"]["proof"]}, "Exposure does not match accepted source observation")
    require(doc["capability_scenarios"]==_capability_scenarios(doc), "Capability scenario projection mismatch")
    if doc.get("analysis_mode")=="flow_first":
        from .flow_risk import validate_context
        validate_context([e["record"] for e in doc["evidence"]],{"analysis_mode":"flow_first","catalog_version":doc["criteria"]["version"],"flow_limitations":doc["flow_limitations"],"findings":[r["finding"] for r in doc["findings"]]},doc["ontology"]["discovery"],doc["ontology"]["capabilities"],doc["controls"])
        require(doc["codebase_coverage"]=="partially_assessed","Flow-first assessment must remain explicitly partial")
    require(doc["scope_summary"] == _scope_summary(doc), "Scope summary mismatch")
    require(not doc["disclosure_approved"] and doc["human_review"] == "not_checked", "Assessment does not authorize disclosure or blanket review")
    return doc


def _safe_folder(path, root):
    require(path.resolve().is_relative_to(root.resolve()) and not path.is_symlink(), "Unsafe assessment path")
    require(not any(p.is_symlink() for p in path.parents if p.is_relative_to(root)), "Unsafe assessment parent path")
    return path


def _target(w, rid, aid):
    base = w.root/"runs"/_id(rid)
    return _safe_folder(base/"assessment" if aid=="baseline" else base/"refinements"/_id(aid), w.root)


def _write(w, doc, events):
    from .assessment_report import detailed, brief, execution_report
    _validate_doc(doc)
    target = _target(w, doc["run_id"], doc["assessment_id"])
    require(not target.exists(), "Assessment already exists")
    _safe_folder(target.parent, w.root).mkdir(mode=0o700, parents=True, exist_ok=True)
    temp = Path(tempfile.mkdtemp(prefix=".assessment-", dir=target.parent))
    try:
        dump(temp/"assessment.json", doc)
        execution = {"schema_version": VERSION, "system_id": doc["system_id"], "run_id": doc["run_id"],
                     "assessment_id": doc["assessment_id"], **_execution(events)}
        dump(temp/"execution.json", validate("assessment-execution", execution))
        with (temp/"execution-events.jsonl").open("wb") as fp:
            for event in events:
                validate("assessment-execution-event", event)
                fp.write(canonical(event)+b"\n")
        (temp/"reports").mkdir()
        for name, body in (("report.md", detailed(doc)), ("brief.md", brief(doc)), ("execution.md", execution_report(execution))):
            (temp/"reports"/name).write_text(body, encoding="utf-8")
        (temp/"schemas").mkdir()
        for name in SCHEMA_NAMES + (("flow-risk",) if doc.get("analysis_mode")=="flow_first" else ()):
            dump(temp/"schemas"/(name+".schema.json"), schema(name))
        artifacts = {str(p.relative_to(temp)): digest(p.read_bytes()) for p in sorted(temp.rglob("*")) if p.is_file()}
        manifest = {"schema_version": VERSION, "tool_version": __version__, "system_id": doc["system_id"],
                    "run_id": doc["run_id"], "assessment_id": doc["assessment_id"], "parent": doc["parent"],
                    "created_at": doc["created_at"], "scope_summary": doc["scope_summary"],
                    "artifacts": artifacts, "disclosure_approved": False}
        validate("assessment-manifest", manifest)
        dump(temp/"manifest.json", manifest)
        # Atomic same-filesystem publish; no replacement of a nonempty prior assessment.
        os.rename(temp, target)
    finally:
        if temp.exists():
            shutil.rmtree(temp)
    return target


def load_bundle(path):
    path = Path(path)
    require(path.is_dir() and not path.is_symlink(), "Assessment bundle directory required")
    mp = path/"manifest.json"
    require(mp.is_file() and not mp.is_symlink(), "Missing or unsafe assessment manifest")
    manifest = validate("assessment-manifest", read_json(mp))
    required = {"assessment.json", "execution.json", "execution-events.jsonl", "reports/report.md",
                "reports/brief.md", "reports/execution.md"} | {"schemas/"+n+".schema.json" for n in SCHEMA_NAMES}
    require(set(manifest["artifacts"]) in (required, required|{"schemas/flow-risk.schema.json"}), "Unexpected or missing assessment artifacts")
    for name, sha in manifest["artifacts"].items():
        file = path/name
        require(file.is_file() and not file.is_symlink() and file.resolve().is_relative_to(path.resolve())
                and digest(file.read_bytes()) == sha, "Assessment artifact hash mismatch: "+name)
    doc = _validate_doc(read_json(path/"assessment.json"))
    require(("schemas/flow-risk.schema.json" in manifest["artifacts"])==(doc.get("analysis_mode")=="flow_first"),"Flow-risk schema missing or unexpected")
    for key in ("system_id","run_id","assessment_id","parent","scope_summary","created_at"):
        require(doc[key] == manifest[key], "Assessment manifest binding mismatch: "+key)
    events = list(jsonl(path/"execution-events.jsonl"))
    for i,event in enumerate(events,1):
        validate("assessment-execution-event", event)
        require(event["sequence"]==i and event["system_id"]==doc["system_id"] and event["run_id"]==doc["run_id"], "Execution event binding mismatch")
    execution = validate("assessment-execution", read_json(path/"execution.json"))
    require(execution == {"schema_version": VERSION,"system_id":doc["system_id"],"run_id": doc["run_id"],
                         "assessment_id":doc["assessment_id"], **_execution(events)}, "Execution summary mismatch")
    return doc, events, manifest


def baseline(w, rid):
    with w.registry.transaction():
        target = _target(w, rid, "baseline")
        if target.exists():
            doc, _, _ = load_bundle(target)
            require(doc["system_id"]==w.config["system_id"] and doc["run_id"]==rid, "Assessment belongs to another system or run")
            require(doc["baseline_snapshot_sha256"]==json.loads(w.registry.run(rid)["manifest"])["sha256"], "Baseline snapshot binding mismatch")
            return target
        return _write(w, _baseline(w, rid), _events(w, rid))


def revision_paths(w, rid):
    base = _target(w, rid, "baseline")
    parent = _safe_folder(w.root/"runs"/_id(rid)/"refinements", w.root)
    others = sorted((p for p in parent.iterdir() if p.is_dir() and not p.is_symlink() and not p.name.startswith(".")), reverse=True) if parent.is_dir() else []
    return others + ([base] if base.is_dir() else [])


def select(w, rid, assessment_id=None):
    if assessment_id:
        path = _target(w, rid, assessment_id)
    else:
        paths = revision_paths(w,rid)
        require(paths, "No assessment bundle; run assessment build first")
        path = paths[0]
    doc, events, manifest = load_bundle(path)
    require(doc["system_id"]==w.config["system_id"] and doc["run_id"]==rid and
            doc["assessment_id"]==("baseline" if path.name=="assessment" else path.name), "Assessment path binding mismatch")
    require(doc["baseline_snapshot_sha256"]==json.loads(w.registry.run(rid)["manifest"])["sha256"], "Assessment snapshot binding mismatch")
    if doc["parent"]:
        parent = _target(w,rid,doc["parent"]["assessment_id"])/"manifest.json"
        require(parent.is_file() and not parent.is_symlink() and digest(parent.read_bytes())==doc["parent"]["manifest_sha256"], "Parent assessment manifest mismatch")
    return path, doc, events, manifest


def refine(w, rid, intake_path, assessment_id=None):
    """Accept explicitly scoped attributed contextual observations, not arbitrary proof claims."""
    with w.registry.transaction():
        return _refine(w,rid,intake_path,assessment_id)


def _refine(w, rid, intake_path, assessment_id):
    source_path = Path(intake_path).expanduser()
    intake = validate("assessment-intake", read_json(source_path))
    reject_secrets(intake)
    path, doc, events, _ = select(w,rid,assessment_id)
    # Context revisions are linear by default; stale inputs must be rebased
    # by the person who supplied them, never silently dropped or merged.
    require(path==revision_paths(w,rid)[0], "Selected parent is not the latest assessment; rebase the intake")
    require(intake["system_id"]==doc["system_id"] and intake["run_id"]==rid and
            intake["assessment_id"]==doc["assessment_id"], "Intake must bind to the selected assessment")
    questions = {q["id"]: q for q in doc["open_questions"]}
    existing = {c["id"] for c in doc["context_claims"]}
    added, affected = [], set()
    for entry in intake["entries"]:
        q = questions.get(entry["question_id"])
        require(q and q["scope"]==entry["scope"] and entry["scope"] in SCOPES[1:], "Unknown question or context scope mismatch")
        require(set(entry["finding_ids"]) <= set(q["finding_ids"]), "Intake targets findings outside this question")
        require(entry["scope"]!="deployment" or (entry.get("profile") and entry.get("environment")), "Deployment input needs explicit environment and profile (unknown is permitted)")
        try: datetime.strptime(entry["as_of"], "%Y-%m-%d")
        except ValueError as exc: raise EvidenceError("Invalid context date") from exc
        claim = {k:v for k,v in entry.items() if k!="attachment"}
        if entry["kind"]=="document":
            require("attachment" in entry and entry.get("anchor"), "Document intake requires local attachment and exact anchor")
        if entry.get("attachment"):
            supplied = Path(entry["attachment"]).expanduser()
            if not supplied.is_absolute(): supplied = source_path.parent/supplied
            require(supplied.is_file() and not supplied.is_symlink(), "Evidence attachment must be a local regular file")
            import hashlib
            h=hashlib.sha256()
            with supplied.open("rb") as f:
                for chunk in iter(lambda:f.read(1024*1024), b""): h.update(chunk)
            claim["attachment_ref"]={"name":supplied.name,"sha256":h.hexdigest(),"anchor":entry.get("anchor")}
        claim["verification"]="attributed_unverified"
        eid=stable_id(doc["system_id"],"context-claim",digest(canonical(claim)))
        if eid in existing: continue
        claim["id"]=eid
        existing.add(eid); added.append(eid); affected.update(claim["finding_ids"])
        doc["context_claims"].append(claim)
        q["claim_ids"].append(eid)
    require(added, "No new contextual assertions in intake")
    claims = {c["id"]:c for c in doc["context_claims"]}
    for q in questions.values():
        q["state"] = _question_state(q, claims)
    doc["parent"]={"assessment_id":doc["assessment_id"],"manifest_sha256":digest((path/"manifest.json").read_bytes())}
    doc["assessment_id"]=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+"-"+uuid4().hex[:8]
    doc["created_at"]=now()
    doc["changes"]={"added_claim_ids":added,"affected_finding_ids":sorted(affected)}
    doc["scope_summary"]=_scope_summary(doc)
    events.append({"schema_version":VERSION,"system_id":doc["system_id"],"run_id":rid,"sequence":len(events)+1,
                   "timestamp":now(),"stage":"refinement","event":"context_intake","metadata":{"claims_added":len(added)}})
    return _write(w,doc,events)


def result_paths(target):
    return {"assessment":str(target), "assessment_manifest":str(target/"manifest.json"),
            "assessment_json":str(target/"assessment.json"),"assessment_report":str(target/"reports/report.md"),
            "assessment_brief":str(target/"reports/brief.md"),"execution_log":str(target/"execution-events.jsonl"),
            "execution_summary":str(target/"execution.json")}
