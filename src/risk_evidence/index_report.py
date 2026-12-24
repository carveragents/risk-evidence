"""Human-readable projections of index command results (no extra dependencies)."""
from html import escape
import unicodedata
from .output_explanations import INDEX_SECTIONS, STAGE_PURPOSE


def cell(value):
    """Keep untrusted paths and candidate names on one safe terminal line."""
    if value is None:
        return "-"
    if isinstance(value, bool):
        return "yes" if value else "no"
    value = "".join(
        c if unicodedata.category(c) not in ("Cc", "Cf", "Cs")
        else c.encode("unicode_escape").decode("ascii")
        for c in str(value)
    )
    value = escape(value, quote=False)
    for char in ("\\", "|", "`", "[", "]", "*"):
        value = value.replace(char, "\\" + char)
    return value


def table(headers, rows):
    rows = [[cell(v) for v in row] for row in rows]
    widths = [max(len(h), 3, *(len(row[i]) for row in rows)) for i, h in enumerate(headers)]

    def line(row):
        return "| " + " | ".join(v.ljust(w) for v, w in zip(row, widths)) + " |"

    return [line(headers), line(["-" * w for w in widths]), *(line(row) for row in rows)]


def location_sections(result):
    loc = result.get("locations")
    if not loc:
        return []
    lines = ["## File locations", "", "Absolute paths to the system registry and this run's original indexed sources and output files. Source paths describe the indexed checkout, not a preserved copy of its bytes.", ""]
    lines.extend(["- System config: " + cell(loc["system_config"]),
                  "- Registry: " + cell(loc["registry"]),
                  "- Run directory: " + cell(loc["run_directory"]), ""])
    lines.extend(["### Output files", "", "Open these files to examine the original " + cell(loc["output_kind"]) + " stage documents.", ""])
    lines.extend(["- " + cell(name) + ": " + cell(path) for name, path in loc["output_files"].items()])
    lines.extend(["", "### Original source roots", "", "Combine a directory source root with its repository-relative file path to locate original content. If a source root is a single file, use that path directly.", ""])
    lines.extend(["- " + cell(name) + ": " + cell(path) for name, path in loc["source_roots"].items()])
    lines.append("")
    return lines


def glossary_above(result, *groups, observed=None):
    """Explain the fields in the next table, not in a detached appendix."""
    lines = []
    for group in groups:
        definitions = result.get("glossary", {}).get(group, {})
        if observed is not None and group in observed:
            definitions = {k: v for k, v in definitions.items() if k in observed[group]}
        if definitions:
            lines.extend(["**Glossary — " + group + "**", "",
                          *["- " + cell(code) + ": " + cell(meaning) for code, meaning in definitions.items()], ""])
    return lines


def status_text(result):
    status = result["status"]
    meaning = result.get("glossary", {}).get("Run/stage status", {}).get(status)
    return cell(status) + (" — " + cell(meaning) if meaning else "")


def validation_lines(validation):
    """Describe the checks immediately above their results."""
    lines = [f"Valid: {cell(validation['valid'])} — The deterministic integrity and acceptance checks passed.",
             f"Complete: {cell(validation['complete'])} — " + ("The coverage rules are satisfied." if validation["complete"] else "Coverage rules are not yet satisfied."),
             "", "**What is checked**", ""]
    lines.extend(["- " + cell(x) for x in validation.get("stage_specific_checks", [])])
    lines.extend(["", "**Complete when:** " + cell(validation.get("complete_when", "")), "",
                  "**What is not checked:** " + cell(validation.get("not_checked", "")), "",
                  "**Check codes**", ""])
    lines.extend(["- " + cell(k) + ": " + cell(v) for k,v in validation.get("check_explanations", {}).items()])
    lines.extend(["", *table(["Check", "Result"], [(k, "passed") for k in validation["checks"]]), "",
                  "**Next:** " + cell(validation.get("next_step", "")), ""])
    return lines


def markdown_index(result):
    """Render a create, show or validate result without changing stored artifacts."""
    lines = ["# Index", "", result.get("explanation", STAGE_PURPOSE["index"]), "", f"Run: {cell(result['run_id'])}", f"Status: {status_text(result)}", ""]
    if result.get("coverage_gaps"):
        lines.extend(["**Why coverage is incomplete:**",""]+["- "+cell(g["message"]) for g in result["coverage_gaps"]]+[""])

    section_keys = {"Summary":"summary", "Artifacts":"artifacts", "Languages":"languages",
                    "Parser methods":"methods", "Structural statuses":"structural_statuses",
                    "Structural candidates":"candidate_counts", "Sources":"repositories",
                    "Changes":"delta", "Changed paths":"delta", "Indexing gaps":"gaps",
                    "Structural errors":"structural_errors"}

    def section(title, headers, rows):
        key = "files" if title.startswith("Files — ") else section_keys[title]
        lines.extend([f"## {title}", "", INDEX_SECTIONS[key], ""])
        groups = {"methods": ("Parser method",), "structural_statuses": ("Structural file status",),
                  "candidate_counts": ("Candidate kind",),
                  "files": ("Parser method", "Structural file status")}
        observed = None
        if key == "files":
            observed = {"Parser method": {row[3] for row in rows}, "Structural file status": {row[4] for row in rows}}
        lines.extend(glossary_above(result, *groups.get(key, ()), observed=observed))
        lines.extend(table(headers, rows))
        lines.append("")

    if "analysis_protocol" in result:
        lines.extend(["Analysis protocol: " + cell(result["analysis_protocol"]), ""])
    lines.extend(location_sections(result))
    if "artifact_versions" in result:
        lines.extend(["## Artifact versions", "", "Schema and writer versions recorded in the actual files (unknown for older artifacts).", ""])
        lines.extend(table(["Artifact","Schema","Tool version","Producer code SHA-256"],[(name,v.get("schema_version"),v.get("tool_version"),v.get("producer_code_sha256")) for name,v in result["artifact_versions"].items()]))
        lines.append("")
    summary = result.get("summary")
    if summary is None:
        # The normal index creation response intentionally has a smaller shape.
        stats = result["structural_stats"]
        section("Summary", ["Metric", "Count"], [
            ("Indexed files", result["indexed_files"]),
            ("Unindexed eligible paths", result["unindexed_eligible_paths"]),
            ("Parsed", stats["parsed"]), ("Reused", stats["reused"]), ("Failed", stats["failed"]),
        ])
        section("Artifacts", ["Artifact", "Path"], [
            (key, result[key]) for key in ("source_index", "structural_index", "index_manifest", "delta")
        ])
        lines.append("Use index show to inspect the indexed files.")
        return "\n".join(lines) + "\n"

    stats = summary["structural_stats"]
    section("Summary", ["Metric", "Count"], [
        ("Indexed files", summary["indexed_files"]), ("Gaps", summary["gaps"]),
        ("Parsed", stats["parsed"]), ("Reused", stats["reused"]), ("Failed", stats["failed"]),
    ])
    if "validation" in result:
        validation = result["validation"]
        lines.extend(["## Validation", "", INDEX_SECTIONS["validation"], ""])
        lines.extend(validation_lines(validation))
    for key, heading in (("languages", "Languages"), ("methods", "Parser methods"),
                         ("structural_statuses", "Structural statuses"), ("candidate_counts", "Structural candidates")):
        section(heading, ["Type", "Count"], sorted(summary[key].items()))

    origins = result["repositories"] + result["additional_evidence"]
    section("Sources", ["Source ID", "Branch", "Indexed", "Excluded", "Unindexed", "Complete"], [
        (r["id"], r.get("branch"), r["census"]["indexed"], r["census"]["excluded"],
         r["census"]["unindexed"], r["complete"]) for r in origins
    ])
    for r in origins:
        lines.extend(["- " + cell(r["id"]), "  - Path: " + cell(r["path"])])
        if r.get("url"):
            lines.append("  - URL: " + cell(r["url"]))
        if r.get("commit"):
            lines.append("  - Commit: " + cell(r["commit"]))
    lines.append("")
    delta = result["delta"]
    lines.extend([f"Previous run: {cell(delta['previous_run'])}", ""])
    section("Changes", ["Change", "Count"], [
        ("New", len(delta["new"])), ("Modified", len(delta["modified"])),
        ("Not indexed now", len(delta["not_indexed_now"])), ("Unchanged", delta["unchanged"])
    ])
    changes = [(kind, *entry) for kind in ("new", "modified", "not_indexed_now") for entry in delta[kind]]
    if changes:
        section("Changed paths", ["Change", "Source ID", "Path"], changes)

    if "files" in result:
        for origin in origins:
            rows = [f for f in result["files"] if f["source_id"] == origin["id"]]
            if not rows:
                continue
            section("Files — " + cell(origin["id"]), ["Path", "Language", "Bytes", "Method", "Status", "Cached", "Candidates"], [
                (f["path"], f["language"], f["bytes"], f["method"], f["structural_status"], f["cache_hit"],
                 sum(f["candidate_counts"].values())) for f in rows
            ])
            for f in rows:
                if "surfaces" not in f:
                    continue
                lines.extend(["### " + cell(f["path"]), "", INDEX_SECTIONS["surfaces"], "", "Original source root: " + cell(origin["path"]),
                              "Repository-relative path: " + cell(f["path"]),
                              "Content SHA-256: " + cell(f["content_hash"]), ""])
                if f["surfaces"]:
                    lines.extend(glossary_above(result, "Candidate kind", observed={"Candidate kind": {s["kind"] for s in f["surfaces"]}}))
                    lines.extend(table(["Kind", "Name", "Start line", "End line"], [
                        (s["kind"], s["name"], s["line_start"], s["line_end"]) for s in f["surfaces"]
                    ]))
                else:
                    lines.append("No structural candidates.")
                lines.extend(["", *["- " + cell(v) for v in f["limitations"]], ""])

    for key, heading in (("gaps", "Indexing gaps"), ("structural_errors", "Structural errors")):
        if result[key]:
            section(heading, ["Source ID", "Path", "Reason"], [
                (g.get("source_id"), g.get("path"), g.get("reason")) for g in result[key]
            ])
        else:
            lines.extend(["## " + heading, "", INDEX_SECTIONS[key], "", "None.", ""])
    lines.extend(["## Limitations", "", INDEX_SECTIONS["limitations"], "", *["- " + cell(v) for v in result["limitations"]], ""])
    section("Artifacts", ["Artifact", "Path"], [
        (name, result.get("locations", {}).get("output_files", {}).get(name, ref["path"])) for name, ref in sorted(result["artifacts"].items())
    ])
    return "\n".join(lines).rstrip() + "\n"
