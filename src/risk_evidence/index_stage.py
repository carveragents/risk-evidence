"""Stage 1A: deterministic, read-only source census, not semantic discovery."""
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from . import __version__
from .contracts import canonical, digest, dump_artifact as dump
from .inventory import inventory, load_config, validate_system_output
from .registry import Registry
from .structural import build_structural
from .provenance import source_fingerprint


def utc_now():
    return datetime.now(timezone.utc)


def build_index(config_path, full=False):
    """Write a new machine-readable census outside all source checkouts."""
    config = load_config(config_path)
    started = utc_now()
    run_id = started.strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:12]
    output = validate_system_output(config["output"], config["repositories"], config["additional_evidence"])
    # Fail explicitly if the configured directory is not writable; never fall
    # back to an implicit output directory inside the application or source.
    with Registry(output, config["system_id"]):
        pass
    stage_dir = output / "runs" / run_id / "01-index"
    stage_dir.mkdir(parents=True, mode=0o700, exist_ok=False)
    manifest_path = stage_dir / "index-manifest.json"
    from .function_findings import catalog
    manifest = {
        "schema_version": "1.0",
        "stage": "file_census",
        "stage_version": "1.0",
        "analysis_protocol": "2.0",
        "catalog_version": catalog()["version"],
        "tool_version": __version__,
        "system_id": config["system_id"],
        "run_id": run_id,
        "started_at": started.isoformat(),
        "completed_at": None,
        "status": "pending",
        "config_hash": digest(canonical(config)),
        "config": config,
        "artifact": None,
        "limitations": [
            "File census only; not a semantic index, function inventory, or risk assessment.",
            "Best-effort reads of a live checkout; not an atomic repository snapshot.",
            "Git ignored and explicitly excluded paths are outside the enumerated eligible scope; external systems are not observed.",
        ],
    }
    dump(manifest_path, manifest)
    try:
        census = inventory(config)
        source_path = stage_dir / "source-index.json"
        dump(source_path, {
            "schema_version": "1.0",
            "kind": "file_census",
            "system_id": config["system_id"],
            "run_id": run_id,
            **census,
        })
        manifest["artifact"] = {
            "path": "source-index.json",
            "sha256": digest(source_path.read_bytes()),
        }
        manifest["limitations"].extend(census["limitations"])
        with Registry(output,config["system_id"]) as registry:
            structural=build_structural(census,config,registry,full=full)
            structural["source_fingerprint"]=source_fingerprint(census)
            structural_path=stage_dir/"structural-index.json"
            dump(structural_path,structural)
            manifest["structural_artifact"]={"path":"structural-index.json","sha256":digest(structural_path.read_bytes())}
            previous=None
            for prior in registry.runs():
                stage=registry.stage(prior["id"],"index")
                if stage and stage["artifacts"].get("source-index.json"):
                    ref=stage["artifacts"]["source-index.json"]
                    old_path=output/ref["path"]
                    if old_path.is_file() and not old_path.is_symlink() and digest(old_path.read_bytes())==ref["sha256"]:
                        from .contracts import read_json
                        previous=read_json(old_path); break
            prev_files={(v["source_id"],v["path"]):v["content_hash"] for v in previous["files"]} if previous else {}
            curr_files={(v["source_id"],v["path"]):v["content_hash"] for v in census["files"]}
            delta={"new":[list(k) for k in sorted(curr_files.keys()-prev_files.keys())],
                   "modified":[list(k) for k in sorted(curr_files.keys()&prev_files.keys()) if curr_files[k]!=prev_files[k]],
                   "not_indexed_now":[list(k) for k in sorted(prev_files.keys()-curr_files.keys())],
                   "unchanged":sum(curr_files[k]==prev_files[k] for k in curr_files.keys()&prev_files.keys()),
                   "previous_run":previous["run_id"] if previous else None}
            dump(stage_dir/"index-delta.json",delta)
            manifest["delta_artifact"]={"path":"index-delta.json","sha256":digest((stage_dir/"index-delta.json").read_bytes())}
            manifest["status"] = "complete" if not structural["errors"] and all(
                loc["complete"] for loc in census["repositories"] + census["additional_evidence"]
            ) else "incomplete"
            manifest["completed_at"] = utc_now().isoformat()
            manifest["limitations"].append("Structural parser results are candidates, not semantic or reachability proof.")
            dump(manifest_path, manifest)
            artifacts={p.name:{"path":str(p.relative_to(output)),"sha256":digest(p.read_bytes())} for p in
                       [source_path,structural_path,stage_dir/"index-delta.json",manifest_path]}
            with registry.transaction():
                registry.db.execute("INSERT INTO runs(id,config_hash,started,status) VALUES (?,?,?,?)",
                                    (run_id,manifest["config_hash"],manifest["started_at"],"open"))
                registry.record_stage(run_id,"index",manifest["status"],{},artifacts,manifest["started_at"],manifest["completed_at"])
    except Exception as exc:
        manifest["status"] = "incomplete"
        manifest["completed_at"] = utc_now().isoformat()
        manifest["limitations"].append("Index stage failed; no finalized artifact should be assumed.")
        dump(manifest_path, manifest)
        raise
    return {
        "system_id": config["system_id"],
        "run_id": run_id,
        "stage": "file_census",
        "analysis_protocol": manifest["analysis_protocol"],
        "status": manifest["status"],
        "source_index": str(source_path),
        "index_manifest": str(manifest_path),
        "indexed_files": len(census["files"]),
        "unindexed_eligible_paths": len(census["gaps"]),
        "structural_index": str(structural_path),
        "delta": str(stage_dir/"index-delta.json"),
        "structural_stats":structural["stats"],
    }
