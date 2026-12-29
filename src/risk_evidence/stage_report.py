"""Readable, non-authoritative Markdown projections of analysis stages."""
from collections import Counter
import json

from .index_report import cell, table, location_sections, glossary_above, status_text, validation_lines
from .output_explanations import STAGE_SECTIONS

from .glossary import SEMANTIC_STATES as STATUS_MEANINGS


def value_text(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True) if isinstance(value, (dict, list)) else value


def markdown_stage(result, stage, operation):
    display = "Capabilities" if stage=="actions" and result.get("analysis_protocol")=="2.0" else stage.capitalize()
    lines = [f"# {display} — {operation}", "", result["explanation"], "",
             f"Run: {cell(result['run_id'])}"]
    if "status" in result:
        lines.append(f"Status: {status_text(result)}")
    if result.get("coverage_gaps"):
        lines.extend(["", "**Why coverage is incomplete:**", ""]+["- "+cell(g["message"]) for g in result["coverage_gaps"]]+[""])
    if "output_kind" in result:
        lines.append(f"Output: {cell(result['output_kind'])}")
    if "analysis_protocol" in result:
        lines.append("Analysis protocol: " + cell(result["analysis_protocol"]))
    if "harness" in result:
        lines.append(f"Harness: {cell(result['harness'])}; model: {cell(result['model'])}")
    if result.get("api_status")=="not_accepted":
        lines.append("API status: not accepted. "+cell(result["api_message"]))
    lines.append("")
    if stage == "semantic" and "summary" in result:
        counts = result["summary"].get("semantic-index.json", {}).get("files", {}).get("status", {})
        if counts.get("not_inspected"):
            lines.extend([f"Semantic review pending: {counts['not_inspected']} file(s) are marked not_inspected. "
                          "This means the harness has not interpreted them yet; it is not a structural parser failure.", ""])
    if stage == "discover" and "summary" in result:
        groups = result["summary"].get("function-discovery.json", {})
        candidates = groups.get("candidates", {})
        unresolved = candidates.get("disposition", {}).get("unresolved", 0)
        if unresolved:
            lines.extend([f"Discovery review pending: {unresolved} of {candidates.get('count', 0)} candidates are unresolved. "
                          "A candidate marked Awaiting investigation is an initial review item, not a confirmed AI function or risk. "
                          "The harness must trace the sources and record a disposition.", ""])
    lines.extend(location_sections(result))
    if "artifact_versions" in result:
        lines.extend(["## Artifact versions", "", "Schema and writer versions recorded in the actual files (unknown for older artifacts).", ""])
        lines.extend(table(["Artifact","Schema","Tool version","Producer code SHA-256"],[(name,v.get("schema_version"),v.get("tool_version"),v.get("producer_code_sha256")) for name,v in result["artifact_versions"].items()]))
        lines.append("")
    if "api" in result:
        lines.extend(["## API execution", "", "Generated a draft; review before committing. Request and token counts are observed, not cost estimates.", ""])
        lines.extend(table(["Metric","Value"], [(k,value_text(v)) for k,v in result["api"].items()]))
        lines.append("")

    def heading(title, key):
        lines.extend(["## " + title, "", STAGE_SECTIONS[key], ""])

    def tabular(title, key, headers, rows, glossary_groups=(), observed=None):
        heading(title, key)
        lines.extend(glossary_above(result, *glossary_groups, observed=observed))
        lines.extend(table(headers, rows))
        lines.append("")

    def field_glossaries(field):
        if field == "status":
            return {"semantic": ("Semantic file status",), "discover": ("Perspective status",),
                    "actions": ("Function action coverage",), "controls": ("Control coverage",), "evidence": ("Finding status",),
                    "seal": ("Finding status",)}.get(stage, ())
        if field == "disposition":
            return ("Candidate disposition",) if stage == "discover" else ("Action sink disposition",)
        return {"enforcement": ("Enforcement",), "implementation_state": ("Implementation state",), "autonomy": ("Autonomy",), "effect": ("Effect",),
                "mechanism_state": ("Mechanism state",), "inspection_state": ("Inspection state",)}.get(field, ())

    if "draft" in result:
        heading("Draft directory", "draft")
        lines.extend([cell(result["draft"]), ""])
        tabular("Required files", "required_files", ["File"], [(x,) for x in result["required_files"]])
        heading("Harness instructions", "instruction")
        lines.extend([cell(result["instruction"]), "Preferred model: " + cell(result["preferred_model"]), ""])
    if "summary" in result:
        summary = result["summary"]
        if stage == "seal":
            rows = [(k, value_text(v)) for k, v in summary.items()]
            tabular("Snapshot summary", "summary", ["Metric", "Value"], rows, ("Finding status",))
        else:
            rows = [(filename, collection, values["count"]) for filename, groups in summary.items()
                    for collection, values in groups.items()]
            tabular("Summary", "summary", ["Document", "Collection", "Count"], rows)
            counts = [(filename, collection, field, label, count) for filename, groups in summary.items()
                      for collection, values in groups.items() for field, states in values.items() if field != "count"
                      for label, count in sorted(states.items())]
            if counts:
                groups = tuple(dict.fromkeys(group for _, _, field, _, _ in counts for group in field_glossaries(field)))
                tabular("Status breakdown", "summary", ["Document", "Collection", "Field", "Value", "Count"], counts, groups)
    if "validation" in result:
        v = result["validation"]
        heading("Validation", "validation")
        lines.extend(validation_lines(v))
    if stage == "semantic" and "documents" in result:
        doc = result["documents"]["semantic-index.json"]
        files = doc["files"]
        counts = Counter(f["status"] for f in files)
        tabular("Interpretation statuses", "semantic_files", ["Status", "Count"],
                [(label, counts[label]) for label in STATUS_MEANINGS], ("Semantic file status",))
        for source_id in dict.fromkeys(f["source"]["source_id"] for f in files):
            subset = [f for f in files if f["source"]["source_id"] == source_id]
            tabular("Files — " + cell(source_id), "semantic_files", ["Path", "Status", "Dependencies"],
                    [(f["source"]["path"], f["status"], len(f["dependencies"])) for f in subset],
                    ("Semantic file status",), {"Semantic file status": {f["status"] for f in subset}})
        heading("File interpretations", "semantic_files")
        def is_template(f):
            return (f["status"] == "not_inspected" and f["summary"] == "Awaiting harness review"
                    and not f["dependencies"] and f["limitations"] == ["Semantic review not performed"])
        pending = sum(is_template(f) for f in files)
        if pending:
            lines.extend([f"{pending} file(s) have only the initial template: Awaiting harness review. "
                          "No semantic review has been performed on those files.", ""])
        for f in files:
            if is_template(f):
                continue
            source = f["source"]
            lines.extend(["### " + cell(source["path"]), "", "Harness interpretation and recorded source context.", "",
                          "Source: " + cell(source["source_id"]), "Status: " + cell(f["status"]),
                          "Summary: " + cell(f["summary"]), ""])
            if f["dependencies"]:
                lines.extend([STAGE_SECTIONS["dependencies"], ""])
                lines.extend(table(["Source ID", "Path", "Start line", "End line"],
                                   [(d["source_id"], d["path"], d.get("line_start"), d.get("line_end")) for d in f["dependencies"]]))
                lines.append("")
            if f["limitations"]:
                lines.extend([STAGE_SECTIONS["limitations"], "", *["- " + cell(x) for x in f["limitations"]], ""])
        heading("Analysis limitations", "limitations")
        lines.extend(["- " + cell(x) for x in doc["limitations"]] or ["No stage-level limitations recorded."])
        lines.append("")
        if pending:
            lines.extend(["Next: ask the harness to perform the semantic review, then inspect and validate again.", ""])
    elif stage == "discover" and "documents" in result:
        doc = result["documents"]["function-discovery.json"]
        heading("Discovered business functions" if doc.get("schema_version")=="2.0" else "Discovered AI functions (legacy)", "documents")
        if not doc["functions"]:
            lines.extend(["None recorded yet. Ask the harness to complete function discovery.", ""])
        else:
            lines.extend(table(["Function ID", "Name"], [(f["id"], f["name"]) for f in doc["functions"]]))
            lines.append("")
            for f in doc["functions"]:
                lines.extend(["### " + cell(f["name"]), "", cell(f["description"]), "",
                              "Source references:", ""])
                lines.extend(["- " + cell(r["source_id"]) + " / " + cell(r["path"]) +
                              (f":{r['line_start']}-{r['line_end']}" if "line_start" in r else "") for r in f["sources"]])
                lines.append("")
        if doc.get("schema_version")=="2.0":
            tabular("Agents and applications", "documents", ["ID", "Name", "Kind", "Business functions"],
                    [(a["id"],a["name"],a["kind"],", ".join(a["function_ids"])) for a in doc["agents"]])
            tabular("Workflows", "documents", ["ID", "Name", "Agents / applications", "Business functions"],
                    [(w["id"],w["name"],", ".join(w["agent_ids"]),", ".join(w["function_ids"])) for w in doc["workflows"]])
        if doc.get("topology_review"):
            heading("Topology nomination review", "documents")
            lines.extend(["Reserved nodes nominated in the generic entity list are reconciled here. Aliases are not counted again; unresolved nominations require review; deferred controls/capabilities are considered in their respective stages.", ""])
            lines.extend(table(["Nomination", "Type", "Disposition", "Dedicated target", "Rationale"],[(r["nomination"]["name"],r["nomination"]["type"],r["disposition"],r["target_id"] or "-",r["rationale"]) for r in doc["topology_review"]]))
            lines.append("")
        tabular("Discovery perspectives", "documents", ["Perspective", "Status"],
                [(p["perspective"], p["status"]) for p in doc["perspectives"]], ("Perspective status",))
        for perspective in doc["perspectives"]:
            lines.extend(["- " + cell(perspective["perspective"]) + ": " + cell(perspective["rationale"])])
        lines.append("")
        # Group compact rows by source to avoid dumping verbose JSON and repeated content hashes.
        heading("Candidate reconciliation", "documents")
        lines.extend(["Each row accounts for one structural candidate. The reason code links to the rationale below; full source anchors remain in JSON.", ""])
        lines.extend(glossary_above(result, "Candidate disposition"))
        rationales = {}
        for c in doc["candidates"]:
            rationales.setdefault(c["rationale"], []).append(c)
        reason_ids = {reason: f"R{i}" for i, reason in enumerate(rationales, 1)}
        lines.extend(table(["Source ID", "Path", "Line", "Kind", "Disposition", "Functions", "Reason"], [
            (", ".join(dict.fromkeys(r["source_id"] for r in c["sources"])),
             ", ".join(dict.fromkeys(r["path"] for r in c["sources"])),
             ", ".join(str(r.get("line_start", "-")) for r in c["sources"]),
             c["kind"], c["disposition"], ", ".join(c["function_ids"]) or "-", reason_ids[c["rationale"]])
            for c in doc["candidates"]
        ]))
        lines.append("")
        heading("Candidate rationale", "documents")
        lines.extend(["Review why the harness assigned each disposition. Identical explanations share a reason code.", ""])
        for reason, items in rationales.items():
            lines.append("- " + reason_ids[reason] + ": " + cell(reason) + f" ({len(items)} candidate(s))")
        lines.append("")
        heading("Analysis limitations", "limitations")
        lines.extend(["- " + cell(x) for x in doc["limitations"]] or ["No stage-level limitations recorded."])
        lines.append("")
    elif "documents" in result:
        if stage=="actions" and result.get("analysis_protocol")=="2.0":
            a=result["documents"]["action-inventory.json"]["actions"]
            tabular("Capability inventory", "documents", ["Capability", "Agents", "Workflows", "Effect", "Autonomy"],
                    [(x["name"],", ".join(x["agent_ids"]),", ".join(x["workflow_ids"]),x["effect"],x["autonomy"]) for x in a],
                    ("Effect","Autonomy"))
        if stage=="controls":
            controls=result["documents"]["control-inventory.json"]["controls"]
            lines += ["Inventory scope records proposed targets. The flow-first evidence stage separately assesses applicability and enforcement for each risk. Unresolved targets require review.", ""]
            tabular("Control inventory", "documents", ["Control", "Business scope IDs", "Technical target IDs", "Unresolved targets", "Mechanism", "Implementation"],
                    [(x["name"],", ".join(x["target_ids"]),", ".join(x.get("technical_target_ids",[])),", ".join(t["target_id"] for t in x.get("unresolved_targets",[])),x["enforcement"],x["implementation_state"]) for x in controls],
                    ("Enforcement","Implementation state"))
        heading("Stage records", "documents")
        for filename, doc in result["documents"].items():
            lines.extend(["### " + cell(filename), "", "Recorded fields and values from this output document.", ""])
            groups = {"records": doc} if isinstance(doc, list) else doc
            for key, value in groups.items():
                if isinstance(value, list):
                    lines.extend(["**" + cell(key) + "**", "", f"{len(value)} recorded item(s).", ""])
                    observed = {}
                    for record in value:
                        if isinstance(record, dict):
                            for field, label in record.items():
                                if isinstance(label, str):
                                    for group in field_glossaries(field):
                                        observed.setdefault(group, set()).add(label)
                    lines.extend(glossary_above(result, *observed, observed=observed))
                    for record in value:
                        if isinstance(record, dict):
                            lines.extend(["- " + cell(k) + ": " + cell(value_text(v)) for k, v in record.items()])
                        else:
                            lines.append("- " + cell(value_text(record)))
                        lines.append("")
                else:
                    lines.append("- " + cell(key) + ": " + cell(value_text(value)))
            lines.append("")
    if "inputs" in result:
        tabular("Prerequisite artifacts", "inputs", ["Stage", "Artifact", "Path"],
                [(name, file, result.get("locations", {}).get("input_files", {}).get(name, {}).get(file, ref["path"])) for name, refs in result["inputs"].items() for file, ref in refs.items()])
    if "artifacts" in result:
        heading("Committed artifacts", "artifacts")
        if result["artifacts"]:
            lines.extend(table(["Artifact", "Path"], [(name, result.get("locations", {}).get("output_files", {}).get(name, ref["path"])) for name, ref in result["artifacts"].items()]))
        else:
            lines.append("None — draft only.")
        lines.append("")
    if "snapshot" in result:
        heading("Snapshot location", "snapshot")
        lines.extend([cell(result["snapshot"]), ""])
    if "manifest" in result:
        heading("Snapshot manifest", "manifest")
        m = result["manifest"]
        lines.extend(["- " + cell(k) + ": " + cell(m[k]) for k in
                      ("system_id", "run_id", "state", "started_at", "completed_at", "model", "harness") if k in m])
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
