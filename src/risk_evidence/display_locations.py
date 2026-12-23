"""Resolve display-only paths using registered references, not current working directory."""
import json
from pathlib import Path
from .workflow import FILENAMES, STAGES
from .contracts import read_json


def locations(w, config_path, result, stage):
    rid = result["run_id"]
    run = w.registry.run(rid)
    index = w.index(rid)
    sources = {r["id"]: r["path"] for r in index["repositories"] + index["additional_evidence"]}
    output = {}
    inputs = {}
    if stage == "seal":
        manifest_ref = json.loads(run["manifest"])
        manifest = read_json(w.artifact(manifest_ref))
        output = {**manifest["scope"]["snapshot_artifacts"], "run-manifest.json": manifest_ref}
        inputs = {name: w.get_stage(rid, name, True)["artifacts"] for name in w.pipeline_stages(rid)}
    else:
        record = w.registry.stage(rid, stage)
        inputs = record["inputs"]
        if record["status"] == "running":
            draft = w.draft_dir(rid, stage)
            # Required draft files plus the auxiliary files emitted by begin.
            names = list(FILENAMES[stage])
            names.extend(p.name for p in sorted(draft.iterdir()) if p.is_file() and not p.is_symlink()
                         and p.name not in names and p.name in ("reuse-candidates.json", "prior-snapshot-hint.json",
                                                                  "system-inventory.json", "run-manifest.json", "api-run.json", "api-response.json", "api-processed.json", "draft-manifest.json"))
            output = {name: {"path": str(draft / name)} for name in names}
        else:
            output = record["artifacts"]

    def absolute(refs):
        return {name: str(w.root / ref["path"]) for name, ref in refs.items()}

    return {"system_config": str(Path(config_path).expanduser().resolve()),
            "storage_root": str(w.root), "registry": str(w.registry.path),
            "run_directory": str(w.root / "runs" / rid),
            "source_roots": sources,
            "output_kind": "draft" if stage != "seal" and record["status"] == "running" else "committed",
            "output_files": absolute(output),
            "input_files": {name: absolute(refs) for name, refs in inputs.items()}}
