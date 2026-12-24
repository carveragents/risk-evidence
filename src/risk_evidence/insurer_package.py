"""Portable, selected insurer-facing package metadata, not the private scan bundle."""
import json
from urllib.parse import urlsplit
from .contracts import canonical, digest, schema, validate
from .findings_markdown import plain
from .security import reject_secrets
from .workflow import require

BASE_MEMBERS = ("brief.md", "assessment.json", "underwriting-brief.schema.json",
                "information-request.md", "information-request.json", "information-request.schema.json")
EXTRA_MEMBERS = ("README.md", "manifest.schema.json", "manifest.json")


def safe_repository_url(url):
    """Opt-in HTTPS repository references; never local paths or authenticated URLs."""
    if not url or any(c.isspace() or ord(c) < 32 for c in url):
        return None
    try:
        u = urlsplit(url)
        if u.scheme == "https" and u.hostname and not (u.username or u.password or u.query or u.fragment):
            return url
    except ValueError:
        pass
    return None


def readme(manifest):
    lines = ["# AI risk evidence — insurer review package", "",
             f"System: {plain(manifest['system_id'])}",
             f"Run: {plain(manifest['run_id'])}",
             f"Assessment: {plain(manifest['assessment_id'])}",
             f"Prepared for: {plain(manifest['recipient'])}",
             f"Assessment date (UTC): {plain(manifest['assessment_created_at'])}",
             f"Snapshot: {plain(manifest['snapshot_status'])}", "",
             "This is a machine-generated, source-scoped preliminary assessment. It is not an underwriting decision, a production audit, or a human-verified statement of control effectiveness.", "",
             "## Start here", "",
             "- [Underwriting brief](brief.md): business functions, workflows, capabilities, controls, selected observations, confidence and limitations.",
             "- [Information requests](information-request.md): targeted deployment and business-context questions for follow-up.",
             "- [Structured assessment](assessment.json) and [its JSON Schema](underwriting-brief.schema.json): selected machine-readable claims and relationships.",
             "- [Structured requests](information-request.json) and [their JSON Schema](information-request.schema.json): follow-up requests linked to functions and observations.",
             "- [Package manifest](manifest.json) and [its JSON Schema](manifest.schema.json): provenance, scan methods, revision/coverage information and SHA-256 checksums of accompanying files.", "",
             "## Source scope", ""]
    for row in manifest["repositories"]:
        source = plain(row["source_id"])
        if row["url"]:
            source += " — " + plain(row["url"])
        dirty = {True:"indexed worktree differs from commit", False:"indexed worktree matches commit", None:"worktree alignment unknown"}[row["working_tree_dirty"]]
        lines.append(f"- {source}: commit {plain(row['commit'] or 'unknown')}; {dirty}; {row['indexed_files']} indexed files.")
    lines += ["", "The source inventory is not evidence of production deployment. Only selected findings and information requests are included; missing findings do not establish absence of risk.",
              "No source excerpts, full repository index, credentials, private execution logs, prompts or raw contextual attachments are deliberately included. Repository URLs and relative source locations are included only when requested; free text may still contain sensitive information.",
              "", "## Integrity", "",
              "The manifest lists SHA-256 hashes of every accompanying file except itself. The export command prints the ZIP SHA-256 separately. These hashes detect changes relative to a trusted copy; they are not a digital signature or independent attestation.", ""]
    return "\n".join(lines).encode("utf-8")


def package_metadata(payload, doc, events, pid, created_at):
    sources = [{"source_id": s["id"], "commit": s["commit"], "indexed_files": len(s["files"]),
                "complete_census": s["complete"],
                "working_tree_dirty": (s.get("working_tree") or {}).get("dirty"),
                "url": safe_repository_url(s.get("url")) if payload["source_locations_included"] else None}
               for s in doc["sources"] if s["kind"] == "repository"]
    starts = {e["stage"]:e["metadata"] for e in events if e["event"]=="stage_started"}
    finishes = {e["stage"]:e["metadata"] for e in events if e["event"]=="stage_finished"}
    stages = []
    for s in payload["stage_coverage"]:
        name = "actions" if s["stage"] == "capabilities" else s["stage"]
        final, start = finishes.get(name, {}), starts.get(name, {})
        stages.append({"stage":s["stage"],"status":s["status"],
                       "method":"local_index" if name=="index" else ("api" if final.get("provider") else "harness_or_unknown"),
                       "provider":final.get("provider"),"requested_model":final.get("requested_model") or start.get("model"),
                       "actual_models":final.get("actual_models",[]),"prompt_version":final.get("prompt_version")})
    return {"schema_version":"1.0","package_type":"insurer_review","package_id":pid,
            "system_id":payload["system_id"],"run_id":payload["run_id"],"assessment_id":payload["assessment_id"],
            "recipient":payload["recipient"],"assessment_created_at":payload["created_at"],"packaged_at":created_at,
            "snapshot_status":payload["snapshot_status"],"analysis_mode":payload["mode"],"catalog_version":payload["catalog_version"],
            "brief_schema_version":payload["schema_version"],"tool_version":payload["tool_version"],
            "producer_code_sha256":payload["producer_code_sha256"],
            "source_locations_included":payload["source_locations_included"],"human_review":"not_checked",
            "repositories":sources,"stages":stages}


def extend_package(files, metadata):
    require(tuple(files) == BASE_MEMBERS, "Unexpected portable brief files")
    files = dict(files)
    files["README.md"] = readme(metadata)
    files["manifest.schema.json"] = canonical(schema("insurer-package-manifest"))+b"\n"
    manifest = {**metadata,"files":[{"name":k,"sha256":digest(v),"bytes":len(v)} for k,v in files.items()]}
    validate("insurer-package-manifest", manifest)
    reject_secrets(manifest)
    files["manifest.json"] = canonical(manifest)+b"\n"
    return files


def verify(z, payload, meta):
    manifest = validate("insurer-package-manifest",json.loads(z.read("manifest.json")))
    reject_secrets(manifest)
    require(z.namelist() == list(BASE_MEMBERS + EXTRA_MEMBERS), "Unexpected portable package members")
    require(json.loads(z.read("manifest.schema.json"))==schema("insurer-package-manifest"), "Package manifest schema differs")
    require(manifest["files"] == [{"name":n,"sha256":digest(z.read(n)),"bytes":len(z.read(n))} for n in BASE_MEMBERS + EXTRA_MEMBERS[:-1]],
            "Package file manifest mismatch")
    for k in ("system_id","run_id","assessment_id","recipient","snapshot_status","source_locations_included","catalog_version","tool_version","producer_code_sha256"):
        require(manifest[k] == payload[k], "Package metadata differs: "+k)
    require(manifest["package_id"] == meta["package_id"] and manifest["packaged_at"] == meta["created_at"], "Package identity mismatch")
    require(manifest["brief_schema_version"] == payload["schema_version"] and manifest["analysis_mode"] == payload["mode"] and
            manifest["assessment_created_at"] == payload["created_at"], "Package assessment metadata mismatch")
    require([(r["source_id"],r["commit"],r["indexed_files"],r["complete_census"]) for r in manifest["repositories"]] ==
            [(r["id"],r["commit"],r["indexed_files"],r["complete_census"]) for r in payload["sources"]], "Package repository scope mismatch")
    require([(r["stage"],r["status"]) for r in manifest["stages"]] == [(r["stage"],r["status"]) for r in payload["stage_coverage"]], "Package stage coverage mismatch")
    require(all(s["url"] is None or (manifest["source_locations_included"] and safe_repository_url(s["url"]) == s["url"]) for s in manifest["repositories"]), "Unsafe or unrequested repository URL")
    require(z.read("README.md") == readme(manifest), "Package README differs from manifest")
    return manifest
