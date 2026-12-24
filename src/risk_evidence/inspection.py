"""Read-only inspection of a particular run, independent of artifact paths."""
from collections import Counter
from .contracts import canonical, digest, read_json, validate, artifact_versions
from .function_findings import validate_findings
from .provenance import assert_fresh, source_fingerprint
from .workflow import STAGES, require
from .stage_coverage import coverage_gaps


def latest_run(workflow, run_id=None, *, snapshot=False):
    """Select newest run, or newest sealed/provisional snapshot; explicit IDs never fall back."""
    if run_id is not None:
        return workflow.registry.run(run_id)["id"]
    runs = workflow.registry.runs()
    require(runs, "No runs found; run index first")
    if snapshot:
        runs = [run for run in runs if run["status"] in ("sealed", "provisional")]
        require(runs, "No sealed or provisional snapshot found; finish analysis and seal a run")
    return runs[0]["id"]


def check_fresh(workflow, run_id, index):
    require(workflow.config_hash == workflow.registry.run(run_id)["config_hash"],
            "System configuration changed; historical output can be viewed with show, but live validation requires a new index run")
    assert_fresh(index, workflow.config)


def inspect_index(w, rid, *, validating=False, details=False, file=None):
    stage = w.get_stage(rid, "index", True)
    docs = {name: read_json(w.artifact(ref)) for name, ref in stage["artifacts"].items()}
    index = docs["source-index.json"]
    structural = docs["structural-index.json"]
    manifest = docs["index-manifest.json"]
    delta = docs["index-delta.json"]
    key = lambda row: (row["source_id"], row["path"])
    sources = {key(row): row for row in index["files"]}
    structures = {key(row): row for row in structural["files"]}
    if validating:
        require(len(sources) == len(index["files"]) and len(structures) == len(structural["files"]),
                "Duplicate indexed file")
        require(sources.keys() == structures.keys(), "Source and structural index file sets differ")
        require(all(sources[k]["content_hash"] == structures[k]["content_hash"] for k in sources),
                "Source and structural file hashes differ")
        require(structural["source_fingerprint"] == source_fingerprint(index), "Index fingerprint mismatch")
        require(index["run_id"] == manifest["run_id"] == rid and
                index["system_id"] == manifest["system_id"] == w.config["system_id"],
                "Index identity mismatch")
        require(manifest["config_hash"] == w.registry.run(rid)["config_hash"] == digest(canonical(manifest["config"])),
                "Index configuration hash mismatch")
        for field, name in (("artifact", "source-index.json"), ("structural_artifact", "structural-index.json"),
                            ("delta_artifact", "index-delta.json")):
            require(manifest[field]["path"] == name and manifest[field]["sha256"] == stage["artifacts"][name]["sha256"],
                    "Index manifest artifact mismatch")
        stats = structural["stats"]
        require(sum(stats.values()) == len(sources) and
                stats["failed"] == len(structural["errors"]) == sum(x["status"] == "failed" for x in structures.values()) and
                stats["reused"] == sum(bool(x["cache_hit"]) for x in structures.values()),
                "Structural index counts inconsistent")
        complete = not structural["errors"] and all(x["complete"] for x in index["repositories"] + index["additional_evidence"])
        for origin in index["repositories"] + index["additional_evidence"]:
            require(origin["census"]["indexed"] == sum(k[0] == origin["id"] for k in sources),
                    "Repository census count mismatch: " + origin["id"])
        require(manifest["status"] == stage["status"] == ("complete" if complete else "incomplete"),
                "Index status mismatch")
        check_fresh(w, rid, index)
    rows = []
    for row in index["files"]:
        if file is not None and row["path"] != file:
            continue
        s = structures.get(key(row), {})
        rows.append({**row, "method": s.get("method"), "structural_status": s.get("status"),
                     "cache_hit": s.get("cache_hit"), "candidate_counts": dict(Counter(c["kind"] for c in s.get("surfaces", []))),
                     "limitations": s.get("limitations", []),
                     **({"surfaces": s.get("surfaces", [])} if details or file else {})})
    require(file is None or rows, "File not present in index: " + str(file))
    result = {"run_id": rid, "stage": "index", "analysis_protocol": manifest.get("analysis_protocol","1.0"), "status": stage["status"], "artifacts": stage["artifacts"],
              "artifact_versions": {name:artifact_versions(doc) for name,doc in docs.items()},
              "summary": {"indexed_files": len(sources), "gaps": len(index["gaps"]),
                          "structural_stats": structural["stats"],
                          "languages": dict(Counter(x["language"] or "unknown" for x in sources.values())),
                          "methods": dict(Counter(x["method"] for x in structures.values())),
                          "candidate_counts": dict(Counter(c["kind"] for x in structures.values() for c in x["surfaces"])),
                          "structural_statuses": dict(Counter(x["status"] for x in structures.values()))},
              "repositories": index["repositories"], "additional_evidence": index["additional_evidence"],
              "gaps": index["gaps"], "structural_errors": structural["errors"], "delta": delta,
              "limitations": manifest["limitations"]}
    result["coverage_gaps"]=coverage_gaps(w,rid,"index",docs,{},complete=stage["status"]=="complete")
    if validating:
        result["validation"] = {"valid": True, "complete": stage["status"] == "complete",
                                "checks": ["artifact_hashes", "index_identity", "file_coverage", "manifest_linkage",
                                           "structural_counts", "live_source_freshness"],
                                "scope": "Census and structural consistency, not semantic correctness or runtime coverage"}
    else:
        result["files"] = rows
        if details and file is None:
            result["documents"] = docs
    return result


def summarize_document(doc):
    groups = {"records": doc} if isinstance(doc, list) else {k: v for k, v in doc.items() if isinstance(v, list)}
    summary = {}
    for name, rows in groups.items():
        summary[name] = {"count": len(rows)}
        for field in ("status", "disposition", "inspection_state", "mechanism_state", "autonomy", "effect", "enforcement", "implementation_state"):
            counts = Counter(row[field] for row in rows if isinstance(row, dict) and isinstance(row.get(field), str))
            if counts:
                summary[name][field] = dict(counts)
    return summary


def inspect_stage(w, rid, name, *, validating=False):
    stage = w.registry.stage(rid, name)
    require(stage is not None, "Stage not started: " + name)
    docs = w.stage_documents(rid, name, stage)
    result = {"run_id": rid, "stage": name, "status": stage["status"],
              "output_kind": "draft" if stage["status"] == "running" else "committed",
              "harness": stage["harness"], "model": stage["model"],
              "artifacts": stage["artifacts"], "inputs": stage["inputs"],
              "summary": {filename: summarize_document(doc) for filename, doc in docs.items()}}
    result["artifact_versions"]={filename:artifact_versions(doc[0] if isinstance(doc,list) and doc else doc if isinstance(doc,dict) else {}) for filename,doc in docs.items()}
    if stage["status"]=="running":
        version_manifest=w.draft_dir(rid,name)/"draft-manifest.json"
        if version_manifest.is_file() and not version_manifest.is_symlink():
            for filename,version in read_json(version_manifest).get("artifact_versions",{}).items():
                if filename in docs and docs[filename]==[]:result["artifact_versions"][filename]=version
    elif "stage-manifest.json" in stage["artifacts"]:
        version_manifest=w.json_artifact(rid,name,"stage-manifest.json")
        for filename,version in version_manifest.get("artifact_versions",{}).items():
            if filename in docs and docs[filename]==[]:result["artifact_versions"][filename]=version
    if (stage["harness"] or "").startswith("api:"):
        if stage["status"]=="running":
            path=w.draft_dir(rid,name)/"api-run.json"
            if path.is_file() and not path.is_symlink():result["api"]=read_json(path)
            else:
                result["api_status"]="not_accepted"
                result["api_message"]="API generation has not produced an accepted draft. Retry stage run "+("capabilities" if name=="actions" else name)+"."
                if validating:require(False,"API execution metadata is missing; "+result["api_message"])
        elif "api-run.json" in stage["artifacts"]:
            result["api"]=read_json(w.artifact(stage["artifacts"]["api-run.json"]))
    if validating:
        inputs = w.input_refs(rid, name, True)
        require(inputs == stage["inputs"], "Stage input hashes changed")
        index = w.index(rid)
        check_fresh(w, rid, index)
        complete = w.validate_stage_documents(rid, name, docs, index, inputs)
        assert_fresh(index, w.config)
        if stage["status"] != "running":
            require(stage["status"] == ("complete" if complete else "incomplete"), "Stage status mismatch")
        result["validation"] = {"valid": True, "complete": complete,
                                "checks": ["prerequisite_artifact_hashes", "input_linkage", "live_source_freshness",
                                           "commit_validation_rules"],
                                "scope": "Same deterministic validation as commit; not independent verification of AI claims"}
        result["coverage_gaps"]=coverage_gaps(w,rid,name,docs,stage["inputs"],complete=complete)
    else:
        result["documents"] = docs
        if stage["status"] in ("complete","incomplete"):
            result["coverage_gaps"]=coverage_gaps(w,rid,name,docs,stage["inputs"],complete=stage["status"]=="complete")
    return result


def inspect_snapshot(w, rid, *, validating=False, details=False):
    manifest, inventory, records, findings = w.snapshot(rid)
    run = w.registry.run(rid)
    result = {"run_id": rid, "stage": "seal", "status": run["status"],
              "summary": {"entities": len(inventory["entities"]), "evidence": len(records),
                          "findings": len(findings["findings"]),
                          "finding_statuses": dict(Counter(f["status"] for f in findings["findings"]))},
              "manifest": manifest}
    if validating:
        validate("run-manifest", manifest)
        require(manifest["run_id"] == rid and manifest["system_id"] == w.config["system_id"] and
                manifest["config_hash"] == run["config_hash"], "Snapshot identity mismatch")
        for s in w.pipeline_stages(rid):
            stage = w.get_stage(rid, s, True)
            require(stage["inputs"] == w.input_refs(rid, s, True), "Snapshot stage input mismatch: " + s)
        for record in records:
            validate("evidence", record)
        validate_findings(findings, inventory, records, manifest)
        for schema in ("relationships", "coverage"):
            validate(schema, read_json(w.artifact(manifest["scope"]["snapshot_artifacts"][schema + ".json"])))
        require(sorted(records, key=lambda r:r["id"]) == w.registry.observations(rid), "Snapshot observations mismatch")
        result["validation"] = {"valid": True, "complete": run["status"] == "sealed",
                                "checks": ["snapshot_artifact_hashes", "stage_artifact_hashes", "stage_input_linkage",
                                           "schema_and_finding_linkage", "registry_observations"],
                                "scope": "Historical snapshot integrity; current source and runtime behavior not checked"}
    elif details:
        result["documents"] = {name: read_json(w.artifact(ref)) for name, ref in manifest["scope"]["snapshot_artifacts"].items()
                               if not name.endswith(".jsonl")}
        result["documents"]["evidence.jsonl"] = records
    return result
