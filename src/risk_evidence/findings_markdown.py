"""Compact human-readable projection; canonical findings and evidence stay in JSON."""
from collections import Counter
import json
import re
from urllib.parse import quote

from .function_findings import assessed_functions, catalog


STATUSES = (
    ("found_and_tested", "Found and tested", "A finding supported by recorded test evidence; the test may have failed."),
    ("found_but_not_tested", "Found but not tested", "Source evidence exists, but tests were not observed for the finding."),
    ("stated_by_company_only", "Stated by company only", "A statement without corroborating implementation evidence."),
    ("not_found", "Not found", "Not located within the inspected scope; not proof of universal absence."),
    ("could_not_be_determined", "Could not be determined", "Insufficient evidence or inspection to reach a conclusion."),
    ("not_applicable", "Not applicable", "Recorded as outside the signal's applicability."),
)
LABELS = {key: label for key, label, _ in STATUSES}


def plain(value):
    """Escape untrusted inline text so it cannot introduce markup or table cells."""
    text = str(value).replace("\n", " ").replace("\r", " ")
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\|`*_[\]~])", r"\\\1", text)


def status_key(finding):
    return finding["status"] or "not_applicable"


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
    groups = catalog()["groups"]
    idx = {(f["function_id"], f["signal_id"]): f for f in report["findings"]}
    ordered = [idx[fid, s["id"]] for fid in sorted(functions)
               for group in groups for s in group["signals"]]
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
              "compliance decision, or demonstration of control effectiveness or production activation.", ""]
    if snapshot_context:
        lines += [f"**Snapshot:** {plain(snapshot_context['status'])} · Started: {plain(snapshot_context['started'])} · Sealed: {plain(snapshot_context['sealed'])}",
                  "A provisional snapshot has accepted coverage gaps; neither snapshot state establishes factual accuracy or production effectiveness.", ""]
    lines += ["## Assessment at a glance", "",
              f"**{len(functions)}** business functions · **{len(ordered)}** signal assessments · **{len(records)}** evidence records", "",
              "| Business function | Tested | Found, not tested | Stated only | Not found | Undetermined | N/A |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    totals = Counter(status_key(f) for f in ordered)
    for fid, entity in sorted(functions.items()):
        counts = Counter(status_key(f) for f in ordered if f["function_id"] == fid)
        lines.append("| " + plain(entity["name"]) + " | " + " | ".join(str(counts[key]) for key, _, _ in STATUSES) + " |")
    lines += ["| **Total** | " + " | ".join(f"**{totals[key]}**" for key, _, _ in STATUSES) + " |", "",
              "[Evidence register](#evidence-register) · [Review contexts](#review-contexts)", "",
              "**How to read the statuses**", ""]
    lines += [f"- **{label}:** {description}" for _, label, description in STATUSES]
    lines += ["", "Evidence labels (E01, E02, …) link to file/line references and source hashes. "
              "Review labels (R01, R02, …) link to shared inspection scope, method and test context. "
              "A finding may cite adverse or partial behavior; a positive evidence status is not a positive control result.", ""]

    for fid, entity in sorted(functions.items()):
        lines += [f"## {plain(entity['name'])}", "", f"Function ID: {plain(fid)}", ""]
        for group in groups:
            refs = ", ".join(group["insurer_reference_codes"]) or "None supplied"
            lines += [f"### {group['id']} — {plain(group['name'])}", "",
                      f"Insurer references: {plain(refs)}", "",
                      "| Signal | Status | Finding | References |",
                      "|---|---|---|---|"]
            for signal in group["signals"]:
                f = idx[fid, signal["id"]]
                status = LABELS[status_key(f)]
                if f["conflicting"]:
                    status += "; conflicting evidence"
                finding = f["finding"]
                # Legacy pilot boilerplate repeats the question verbatim.
                if finding == "No conclusive evidence collected for this signal during bounded static pilot: " + signal["question"]:
                    finding = "No conclusive evidence collected during the bounded static pilot."
                detail = plain(finding)
                states = [f"{key}: {f[field].replace('_', ' ')}"
                          for key, field in (("Mechanism", "mechanism_state"), ("Inspection", "inspection_state"))
                          if f.get(field)]
                if states:
                    detail += " (" + plain("; ".join(states)) + ")"
                proof = []
                for ref in f["proof"]:
                    label = evidence_ids[ref["evidence_id"]]
                    proof.append(f"[{label}](#{label.lower()}) ({plain(ref['role'])})")
                profile = profiles[profile_key(f)][0]
                proof.append(f"[{profile}](#{profile.lower()})")
                lines.append("| " + " | ".join([plain(signal["question"]), plain(status), detail, " · ".join(proof)]) + " |")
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
