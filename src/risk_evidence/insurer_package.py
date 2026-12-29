"""Portable, selected insurer-facing package metadata, not the private scan bundle."""
import json
from urllib.parse import urlsplit
from .contracts import canonical, digest, schema, validate
from .findings_markdown import plain
from .security import reject_secrets
from .workflow import require

BASE_MEMBERS = ("brief.md", "assessment.json", "underwriting-brief.schema.json",
                "information-request.md", "information-request.json", "information-request.schema.json")
ONTOLOGY_MEMBERS = ("ontology.json", "ontology.md", "ontology.schema.json")
EXTRA_MEMBERS = ("README.md", "manifest.schema.json", "manifest.json")
REVIEW_MEMBERS = ("review.json", "review.md", "index.html")
RECONCILIATION_MEMBERS = ("reconciled-assessment.json", "reconciled-assessment.schema.json")
OBJECTIVE_MEMBERS = ("test-objectives.json", "test-objectives.schema.json")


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


def readme(manifest, *, reviewed=False, reconciled=False, objectives=False, ontology=None):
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
    if reviewed:
        lines[lines.index("## Source scope")-1:lines.index("## Source scope")-1] = ["- [Offline HTML view](index.html): navigate the brief, automated review and information requests.", "- [Automated source review](review.md) and [structured review](review.json): preliminary findings and human review actions.", ""]
    if reconciled:
        lines[lines.index("## Source scope")-1:lines.index("## Source scope")-1] = ["- [Reconciled assessment](reconciled-assessment.json) and [schema](reconciled-assessment.schema.json): claim-level traceability; reconciliation is not yet reviewed.", ""]
    if objectives:
        lines[lines.index("## Source scope")-1:lines.index("## Source scope")-1] = ["- [Test objectives](test-objectives.json) and [schema](test-objectives.schema.json): review candidates for Testgap; not test results.", ""]
    if ontology is not None:
        from .ontology_package import overview
        pos = lines.index("## Source scope")
        lines[pos:pos] = ["## Domain ontology", "", *overview(ontology),
                          "[Definitions and review questions](ontology.md) · [Graph](ontology.json) · [Schema](ontology.schema.json)", ""]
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


def extend_package(files, metadata, review=None, ontology=None):
    require(tuple(files) == BASE_MEMBERS, "Unexpected portable brief files")
    files = dict(files)
    if review is not None:
        from .automated_review import markdown, html_view
        payload=json.loads(files["assessment.json"])
        review_md=markdown(review,payload)
        files["review.json"]=canonical(review)+b"\n"
        files["review.md"]=review_md.encode()
        files["index.html"]=html_view(files["brief.md"].decode(),review_md,files["information-request.md"].decode())
        if review.get("schema_version")=="1.1":
            from .reconciled_assessment import build
            files["reconciled-assessment.json"]=canonical(build(payload,review))+b"\n"
            files["reconciled-assessment.schema.json"]=canonical(schema("reconciled-assessment"))+b"\n"
    from .test_objectives import build as build_objectives
    files["test-objectives.json"] = canonical(build_objectives(json.loads(files["assessment.json"])))+b"\n"
    files["test-objectives.schema.json"] = canonical(schema("test-objectives"))+b"\n"
    if ontology is not None:
        from .ontology_package import artifacts
        files.update(artifacts(ontology, json.loads(files["assessment.json"]), metadata))
    files["README.md"] = readme(metadata,reviewed=review is not None,reconciled="reconciled-assessment.json" in files,objectives=True,ontology=ontology)
    files["manifest.schema.json"] = canonical(schema("insurer-package-manifest"))+b"\n"
    manifest = {**metadata,"files":[{"name":k,"sha256":digest(v),"bytes":len(v)} for k,v in files.items()]}
    validate("insurer-package-manifest", manifest)
    reject_secrets(manifest)
    files["manifest.json"] = canonical(manifest)+b"\n"
    return files


def verify(z, payload, meta):
    manifest = validate("insurer-package-manifest",json.loads(z.read("manifest.json")))
    reject_secrets(manifest)
    names = z.namelist()
    objectives = "test-objectives.json" in names
    has_graph = "ontology.json" in names
    stripped = [n for n in names if n not in OBJECTIVE_MEMBERS + ONTOLOGY_MEMBERS]
    reconciled = stripped == list(BASE_MEMBERS + REVIEW_MEMBERS + RECONCILIATION_MEMBERS + EXTRA_MEMBERS)
    reviewed = reconciled or stripped == list(BASE_MEMBERS + REVIEW_MEMBERS + EXTRA_MEMBERS)
    require(reviewed or stripped == list(BASE_MEMBERS + EXTRA_MEMBERS), "Unexpected portable package members")
    expected = BASE_MEMBERS + (REVIEW_MEMBERS if reviewed else ()) + (RECONCILIATION_MEMBERS if reconciled else ()) + (OBJECTIVE_MEMBERS if objectives else ()) + (ONTOLOGY_MEMBERS if has_graph else ()) + EXTRA_MEMBERS
    require(names == list(expected), "Unexpected portable package members")
    ontology = None
    if has_graph:
        from .ontology_package import artifacts
        ontology = json.loads(z.read("ontology.json"))
        for name,content in artifacts(ontology, payload, manifest).items():
            require(z.read(name) == content, "Ontology artifact differs")
    if objectives:
        from .test_objectives import build as build_objectives
        require(json.loads(z.read("test-objectives.schema.json")) == schema("test-objectives"), "Test objective schema differs")
        require(json.loads(z.read("test-objectives.json")) == build_objectives(payload), "Test objectives differ from assessment")
    if reviewed:
        from .automated_review import check, markdown, html_view
        review=check(json.loads(z.read("review.json")),payload)
        review_md=markdown(review,payload)
        require(z.read("review.md")==review_md.encode(), "Review Markdown differs")
        brief_text=z.read("brief.md").decode(); request_text=z.read("information-request.md").decode()
        require(z.read("index.html") in (html_view(brief_text,review_md,request_text), html_view(brief_text,review_md,request_text,_legacy=True), html_view(brief_text,review_md,request_text,_indexed=False)), "HTML view differs")
        if reconciled:
            from .reconciled_assessment import check as check_reconciled
            reconciled_doc=json.loads(z.read("reconciled-assessment.json"))
            version=reconciled_doc.get("schema_version")
            contract="reconciled-assessment-v"+version if version in ("1.0","1.1") else "reconciled-assessment"
            require(json.loads(z.read("reconciled-assessment.schema.json"))==schema(contract), "Reconciled assessment schema differs")
            check_reconciled(reconciled_doc,payload,review)
    require(json.loads(z.read("manifest.schema.json"))==schema("insurer-package-manifest"), "Package manifest schema differs")
    require(manifest["files"] == [{"name":n,"sha256":digest(z.read(n)),"bytes":len(z.read(n))} for n in expected[:-1]],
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
    require(z.read("README.md") == readme(manifest,reviewed=reviewed,reconciled=reconciled,objectives=objectives,ontology=ontology), "Package README differs from manifest")
    return manifest
