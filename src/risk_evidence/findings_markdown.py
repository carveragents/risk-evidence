"""Compact human-readable projection; canonical findings and evidence stay in JSON."""
from collections import Counter
import json
import re
from urllib.parse import quote

from .function_findings import assessed_functions, catalog


from .dispositions import DISPOSITIONS as STATUSES, LABELS, CONTROL_LABELS, disposition, projection
from .evidence_requests import requests


def plain(value):
    """Escape untrusted inline text so it cannot introduce markup or table cells."""
    text = str(value).replace("\n", " ").replace("\r", " ")
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\|`*_[\]~])", r"\\\1", text)


def status_key(finding):
    return disposition(finding)


def source_location(source, repo_urls):
    path = source["path"]
    loc = f"{source['source_id']}:{path}"
    fragment = ""
    if "line_start" in source:
        loc += f":{source['line_start']}-{source['line_end']}"
        fragment = f"#L{source['line_start']}-L{source['line_end']}"
    elif "page" in source:
        loc += f" p.{source['page']}"
    elif "section" in source:
        loc += f" §{source['section']}"
    # Link only recognizable GitHub repositories at exact commits, not arbitrary
    # URLs read from analyzed source. Local or non-Git sources retain plain paths.
    url = repo_urls.get(source["source_id"], "")
    commit = source.get("commit") or ""
    match = re.fullmatch(r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?", url)
    if (match and re.fullmatch(r"[0-9a-fA-F]{40}", commit) and
            not path.startswith("/") and ".." not in path.split("/")):
        repo = match.group(1)
        return f"[{plain(loc)}](https://github.com/{repo}/blob/{commit}/{quote(path, safe='/')}{fragment})"
    return plain(loc)


def profile_key(finding):
    return json.dumps([finding["context"], finding["method"], finding["test"]],
                      sort_keys=True, ensure_ascii=False)


def render(report, inventory, records, *, snapshot_context=None, repositories=(), title=True):
    functions = assessed_functions(inventory)
    groups = catalog(report["catalog_version"])["groups"]
    idx = {(f["function_id"], f["signal_id"]): f for f in report["findings"]}
    ordered = [idx[fid, s["id"]] for fid in sorted(functions)
               for group in groups for s in group["signals"] if (fid,s["id"]) in idx]
    evidence = {r["id"]: r for r in records}
    evidence_ids = {eid: f"E{i:02d}" for i, eid in enumerate(sorted(evidence), 1)}
    profiles = {}
    for f in ordered:
        key = profile_key(f)
        if key not in profiles:
            profiles[key] = (f"R{len(profiles)+1:02d}", f)
    repo_urls = {r["id"]: r.get("url") or "" for r in repositories}

    lines = ["# Function-level insurer evidence review (internal only)", ""] if title else []
    lines += [f"**System:** {plain(report['system_id'])} · **Run:** {plain(report['run_id'])}",
              "",
              "Internal review only — not an approved disclosure. Evidence status is not a risk score, "
              "compliance decision, or demonstration of control effectiveness or production activation. This is a source scan; no tests are executed by the scanner. Test execution evidence, if available, is recorded separately.", ""]
    if report.get("analysis_mode")=="flow_first":
        lines += ["Flow-first relevance links only: no listed criterion independently assessed; unlisted criteria not assessed. Use assessment brief for material scenarios.", ""]
        from .flow_risk import MAPPING_UNAVAILABLE
        if MAPPING_UNAVAILABLE in report.get("flow_limitations",[]):lines += ["**"+MAPPING_UNAVAILABLE+"**",""]
    if snapshot_context:
        lines += [f"**Snapshot:** {plain(snapshot_context['status'])} · Started: {plain(snapshot_context['started'])} · Sealed: {plain(snapshot_context['sealed'])}",
                  "A provisional snapshot has accepted coverage gaps; neither snapshot state establishes factual accuracy or production effectiveness.", ""]
    lines += ["## Assessment at a glance", "",
              f"**{len(functions)}** business functions · **{len(ordered)}** questionnaire rows · **{len(records)}** evidence records", "",
              "| Business function | Observed | Documented | Not observed* | Pending evidence | Inconclusive | Not assessed | N/A |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    totals = Counter(status_key(f) for f in ordered)
    for fid, entity in sorted(functions.items()):
        counts = Counter(status_key(f) for f in ordered if f["function_id"] == fid)
        lines.append("| " + plain(entity["name"]) + " | " + " | ".join(str(counts[key]) for key, _, _ in STATUSES) + " |")
    lines += ["| **Total** | " + " | ".join(f"**{totals[key]}**" for key, _, _ in STATUSES) + " |", "",
              "[Evidence register](#evidence-register) · [Review contexts](#review-contexts)", "",
              "**How to read the evidence dispositions**", ""]
    lines += [f"- **{label}:** {description}" for _, label, description in STATUSES]
    if any(f.get("collection_issue") for f in ordered):
        lines += ["",f"**Scanner validation failures or omitted model rows:** {sum(bool(f.get('collection_issue')) for f in ordered)} (included under not assessed, not a request for company evidence)."]
    lines += ["", "Evidence labels (E01, E02, …) link to file/line references and source hashes. "
              "Review labels (R01, R02, …) link to shared inspection scope, method and test context. "
              "An observation may describe adverse or partial behavior; it is not a positive control result. *Not observed is limited to the inspected sources, not the deployed system. Not assessed means investigation is outstanding.", ""]

    for fid, entity in sorted(functions.items()):
        lines += [f"## {plain(entity['name'])}", "", f"Function ID: {plain(fid)}", ""]
        for group in groups:
            if not any((fid,signal["id"]) in idx for signal in group["signals"]):continue
            refs = ", ".join(group["insurer_reference_codes"]) or "None supplied"
            lines += [f"### {group['id']} — {plain(group['name'])}", "",
                      f"Insurer references: {plain(refs)}", "",
                      "| Signal | Evidence disposition | Control state | Finding | References |",
                      "|---|---|---|---|---|"]
            for signal in group["signals"]:
                if (fid,signal["id"]) not in idx:continue
                f = idx[fid, signal["id"]]
                status = LABELS[status_key(f)]
                if f.get("collection_issue"):status = "Scanner validation failed"
                if f["conflicting"]:
                    status += "; conflicting evidence"
                finding = f["finding"]
                # Legacy pilot boilerplate repeats the question verbatim.
                if finding == "No conclusive evidence collected for this signal during bounded static pilot: " + signal["question"]:
                    finding = "Not assessed in the bounded static pilot."
                detail = plain(finding)
                state = CONTROL_LABELS[projection(f)["control_state"]]
                if f["test"]["result"] != "not_observed":
                    detail += " (Test evidence: " + plain(f["test"]["result"]) + ")"
                proof = []
                for ref in f["proof"]:
                    label = evidence_ids[ref["evidence_id"]]
                    proof.append(f"[{label}](#{label.lower()}) ({plain(ref['role'])})")
                profile = profiles[profile_key(f)][0]
                proof.append(f"[{profile}](#{profile.lower()})")
                lines.append("| " + " | ".join([plain(signal["question"]), plain(status), plain(state), detail, " · ".join(proof)]) + " |")
            lines.append("")

    lines += ["## Follow-up evidence requests", "",
              "Grouped requests identify the nature of missing information and affected signals. Scanner recovery is not a company evidence request. Signal-specific gaps and suggested information are in the machine-readable evidence request register.", "",
              "| Request | Owner role | Findings | Candidate evidence |", "|---|---|---:|---|"]
    for item in requests(ordered):
        lines.append("| " + " | ".join(map(plain,(item["request_id"],item["suggested_owner_role"],len(item["affected_findings"]),"; ".join(item["candidate_artifacts"]))))+" |")
    lines.append("")
    lines += ["## Evidence register", "",
              "Each record is listed once, with the original stable evidence ID and source provenance. "
              "Hashes identify the cited source content; they do not establish runtime effectiveness.", ""]
    for eid, record in sorted(evidence.items()):
        label = evidence_ids[eid]
        lines += [f"### {label}", "", f"**Claim:** {plain(record['claim'])}", "",
                  f"**Evidence ID:** {plain(eid)} · Revision: {plain(record['revision'])}",
                  f"**Classification:** {plain(', '.join(record['classification']))}", "",
                  "**Sources:**", ""]
        for source in record["sources"]:
            lines += [f"- {source_location(source, repo_urls)} ({plain(source['source_type'])})",
                      f"  - Revision: {plain(source.get('commit') or 'no Git commit')}",
                      f"  - SHA-256: `{plain(source['content_hash'])}`"]
        if record.get("limitations"):
            lines += ["", "**Evidence limitations:**"] + [f"- {plain(x)}" for x in record["limitations"]]
        lines.append("")

    lines += ["## Review contexts", "",
              "Identical scope, review method and test metadata are recorded once and linked from each applicable signal. "
              "Different scope or test metadata receives a separate review label.", ""]
    for label, f in profiles.values():
        ctx, method, test = f["context"], f["method"], f["test"]
        lines += [f"### {label}", "", f"- **Review date:** {plain(ctx['review_date'])}",
                  f"- **Inspection scope complete:** {'Yes' if ctx['scope_complete'] else 'No'}",
                  f"- **Method:** {plain(method['found_by'])} ({plain(method['tool_or_person'])})",
                  f"- **Human review:** {plain(method['human_review'].replace('_', ' '))} · Reviewer: {plain(method['reviewer'] or 'none')} · Date: {plain(method['review_date'] or 'not recorded')}",
                  f"- **Test result:** {plain(test['result'].replace('_', ' '))} · Version: {plain(test['tested_version'] or 'unknown')} · Date: {plain(test['executed_on'] or 'unknown')} · Same version: {plain(test['same_version'].replace('_', ' '))}",
                  f"- **Test notes:** {plain(test['notes'])}", "",
                  "**Inspected scope:**", ""]
        for source in ctx["scope"]:
            lines += [f"- {plain(source['source_id'])} @ {plain(source['commit'] or 'no commit')} · Production: {plain(source['production_alignment'])}"]
            lines += [f"  - {plain(loc)}" for loc in source["locations"]]
            if source.get("production_evidence_ids"):
                refs = [f"[{evidence_ids[eid]}](#{evidence_ids[eid].lower()})" for eid in source["production_evidence_ids"]]
                lines.append("  - Production evidence: " + ", ".join(refs))
        if not ctx["scope"]:
            lines.append("- None recorded.")
        lines += ["", "**Out of scope:**", ""] + [f"- {plain(x)}" for x in (ctx["out_of_scope"] or ["None recorded."])]
        lines += ["", "**Limitations:**", ""] + [f"- {plain(x)}" for x in (ctx["limitations"] or ["None recorded."])]
        lines.append("")
    lines += ["The machine-readable JSON is the canonical detailed assessment, including every original signal disposition, "
              "evidence record, source reference and review context. This Markdown view does not grant disclosure approval.", ""]
    return "\n".join(lines)


def render_brief(bundle):
    """Private concise review: mechanically select scoped deficiencies, not risk scores."""
    findings=bundle["function_findings"]["findings"]
    functions=assessed_functions(bundle["system_inventory"])
    records={e["id"]:e for e in bundle["evidence"]}
    repo_urls={r["id"]:r.get("url","") for r in bundle["context"].get("repositories",[])}
    lines=["# Underwriting evidence brief (internal only)","",f"System: {plain(bundle['context']['system_id'])} · Run: {plain(bundle['context']['run_id'])}","", "Static source assessment; not human reviewed, production verified or approved for external disclosure. The complete signal matrix and proof are in report.json and report.md.","", "## Function-level observations", "", "| Function | Observed source evidence | Partial controls | Absent on inspected paths | Additional evidence | Scanner follow-up |", "|---|---:|---:|---:|---:|---:|"]
    for fid,entity in sorted(functions.items()):
        rows=[f for f in findings if f["function_id"]==fid];p=[projection(f) for f in rows]
        values=(entity["name"],sum(x["evidence_disposition"]=="observed" for x in p),sum(x["control_state"]=="partial" for x in p),sum(x["control_state"] in ("absent_on_inspected_path","adverse_behavior") for x in p),sum(x["needs_more_information"] and x["collection_state"]=="accepted" for x in p),sum(x["collection_state"]!="accepted" for x in p))
        lines.append("| "+" | ".join(map(plain,values))+" |")
    lines += ["", "## Source-scoped control gaps", "", "These rows describe locally observed absences or adverse behavior; they are not claims about every deployed path.", "", "| Function / signal | Observation | Proof (first source; full evidence in JSON) |", "|---|---|---|"]
    for f in findings:
        if f.get("mechanism_state") not in ("absent_on_inspected_path","adverse_behavior") or not f["proof"]:continue
        e=records[f["proof"][0]["evidence_id"]];source=source_location(e["sources"][0],repo_urls) if e["sources"] else "See JSON"
        lines.append("| "+plain(functions[f["function_id"]]["name"]+" / "+f["signal_id"])+" | "+plain(f["finding"])+" | "+source+" |")
    lines += ["", "## Consolidated evidence requests", "", "| Request | Suggested owner | Affected signals | Candidate artifacts |", "|---|---|---:|---|"]
    for request in bundle["evidence_requests"]:
        lines.append("| "+" | ".join(map(plain,(request["request_id"],request["suggested_owner_role"],len(request["affected_findings"]),"; ".join(request["candidate_artifacts"]))))+" |")
    lines += ["", "See evidence-requests.json for the exact missing facts, scope limitations and affected functions/signals. Counts are not scores.", ""]
    return "\n".join(lines)
