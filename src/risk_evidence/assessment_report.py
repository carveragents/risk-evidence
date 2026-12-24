"""Deterministic readable views of a portable, scope-explicit assessment."""
from .findings_markdown import plain, source_location
from .dispositions import LABELS, CONTROL_LABELS

NAMES = {"codebase": "Isolated codebase", "deployment": "Production deployment", "business": "Business function"}


def heading(doc):
    return ["# AI risk evidence assessment", "",
            f"**System:** {plain(doc['system_id'])} · **Run:** {plain(doc['run_id'])} · **Revision:** {plain(doc['assessment_id'])}", ""]


def scope_lines(doc):
    lines = ["## Assessment scope", "", "| Scope | Coverage | Findings / contextual inputs |", "|---|---|---:|"]
    for row in doc["scope_summary"]:
        lines.append(f"| {NAMES[row['scope']]} | {plain(row['state'].replace('_', ' '))} | {row['finding_count']} / {row['context_claim_count']} |")
    lines += ["", "A completed codebase baseline does not require the other two scopes. Scope coverage is not a risk score or independent verification.",
              "Context inputs are attributed statements, not proof of active controls. Private assessment; no disclosure approval.", ""]
    for row in doc["scope_summary"]:
        for limitation in row["limitations"]:
            lines.append(f"- **{NAMES[row['scope']]}:** {plain(limitation)}")
    lines.append("")
    return lines


def context_lines(doc):
    lines = []
    questions = {x["id"]: x for x in doc["open_questions"]}
    for scope in ("deployment", "business"):
        lines += [f"## {NAMES[scope]} — contextual refinement", ""]
        claims = [c for c in doc["context_claims"] if c["scope"] == scope]
        if not claims:
            lines += ["No scoped inputs supplied. No conclusion about this scope.", ""]
        for claim in claims:
            lines += [f"### {plain(claim['kind'])} — {plain(claim['stance'])}", "", plain(claim["statement"]), "",
                      f"- Attributed to {plain(claim['author'])} ({plain(claim['role'])}); as of {plain(claim['as_of'])}; profile: {plain(claim.get('profile', 'not specified'))}.",
                      f"- Related question: {plain(questions[claim['question_id']]['question'])}",
                      f"- Affected finding IDs: {plain(', '.join(claim['finding_ids']))}",
                      "- Verification: attributed, respondent identity and authority are declared, not independently verified."]
            if claim["scope"]=="deployment":
                lines.append(f"- Environment: {plain(claim['environment'])}; version: {plain(claim.get('observed_version','not supplied'))}.")
            if claim.get("attachment_ref"):
                attachment = claim["attachment_ref"]
                lines.append(f"- Attachment: {plain(attachment['name'])}, anchor: {plain(attachment['anchor'])}, SHA-256: `{attachment['sha256']}`.")
            lines.append("")
    return lines


def questions_lines(doc, *, high_only=False):
    lines = ["## Follow-up questions", "",
             "Grouped by scope and owner; a response does not on its own establish independent proof.", "",
             "| Scope | Priority | Question | Owner | State | ID |", "|---|---|---|---|---|---|"]
    for q in doc["open_questions"]:
        if high_only and q["priority"] != "high":
            continue
        lines.append("| " + " | ".join(map(plain, (NAMES[q["scope"]], q["priority"], q["question"], q["suggested_owner_role"], q["state"], q["id"]))) + " |")
    if high_only:
        lines += ["", "All questions, candidate artifacts and affected finding IDs are in assessment.json."]
    return lines + [""]


def brief(doc):
    if doc.get("analysis_mode")=="flow_first":
        from .underwriting import project, render
        return render(project(doc,include_locations=True),private=True)
    lines = heading(doc) + scope_lines(doc) + ["## Capabilities with potentially consequential effects", ""]
    selected=[x for x in doc["capability_scenarios"] if x["effect"] in ("payment","permission","write","external_message","unknown")]
    if not selected:
        lines += ["No such mapped effects; this does not establish that all capabilities were discovered.", ""]
    for item in selected[:15]:
        lines.append(f"- **{plain(item['action_id'])}** ({plain(item['effect'])}, {plain(item['autonomy'])}): {plain(item['conditional_consequence'])}")
    if len(selected)>15:
        lines.append(f"- {len(selected)-15} more in the detailed report.")
    lines += ["", "## Source-backed adverse or partial observations", ""]
    if not doc["exposures"]:
        lines += ["No such observations in accepted source findings; this is not an affirmation of safety.", ""]
    for item in doc["exposures"][:25]:
        lines.append(f"- {plain(item['function_id'])}: {plain(item['observation'])}")
    if len(doc["exposures"]) > 25:
        lines.append(f"- {len(doc['exposures']) - 25} more in the detailed report/JSON.")
    lines += ["", f"{len(doc['context_claims'])} contextual responses/reviews recorded; see detailed report for attribution and limitations.", ""]
    return "\n".join(lines + questions_lines(doc, high_only=True)) + "\n"


def detailed(doc):
    if doc.get("analysis_mode")=="flow_first":
        from .underwriting import project, render
        return render(project(doc,include_locations=True),private=True) + "\n".join(context_lines(doc)+questions_lines(doc))
    lines = heading(doc) + scope_lines(doc)
    entities = {e["id"]: e for e in doc["ontology"]["entities"]}
    signals = {s["id"]: s["question"] for g in doc["criteria"]["groups"] for s in g["signals"]}
    evidence = {e["id"]: e for e in doc["evidence"]}
    labels = {eid: f"E{i:03d}" for i, eid in enumerate(sorted(evidence), 1)}
    lines += ["## Inspected sources and coverage", "", "| Source | Revision | Indexed files | Unindexed eligible files | Raw eligible bytes match HEAD |", "|---|---|---:|---:|---|"]
    for source in doc["sources"]:
        dirty=(source.get("working_tree") or {}).get("dirty")
        alignment="yes" if dirty is False else "no" if dirty is True else "unknown / not Git"
        lines.append("| " + " | ".join(map(plain,(source["id"],source.get("commit") or "local bytes",len(source["files"]),source["census"].get("unindexed","unknown"),alignment))) + " |")
    lines += ["", "Stage statuses are recorded scanner coverage states; inherited gaps and source limitations remain distinct from production or business scope.", ""]
    lines += [f"- {plain(s['stage'])}: {plain(s['status'])}" for s in doc["stage_coverage"]]
    lines += [f"- Source limitation: {plain(x)}" for x in doc["source_limitations"]]
    lines += [f"- Unindexed: {plain(x['source_id'])}:{plain(x['path'])} ({plain(x['reason'])})" for x in doc["source_gaps"]]
    lines.append("")
    lines += ["## Identified system topology", "", "| Entity | Type | Stable ID | Description |", "|---|---|---|---|"]
    for entity in sorted(entities.values(), key=lambda e: (e["type"], e["id"])):
        lines.append("| " + " | ".join(map(plain, (entity["name"], entity["type"], entity["id"], entity.get("description", "")))) + " |")
    lines.append("")
    lines += ["## Capability and exposure inventory", "", "Each row is a source-scoped conditional scenario, not a finding of an actual adverse event. Direct and broader control links indicate recorded scope, not proof that the controls enforce the action in production. An empty link list is not proof of absent protection.", "",
              "| Capability | Effect / autonomy | Target | Conditional consequence | Independent verification question | Recorded control links |", "|---|---|---|---|---|---|"]
    for item in doc["capability_scenarios"]:
        lines.append("| " + " | ".join(map(plain,(item["action_id"],item["effect"]+" / "+item["autonomy"],item["target"],item["conditional_consequence"],item["verification_question"],
                                            "Direct: "+(", ".join(item["direct_control_refs"]) or "none recorded")+"; broader: "+(", ".join(item["broader_control_refs"]) or "none recorded")))) + " |")
    lines.append("")
    for scope in ("codebase", "requires_scope_review"):
        lines += ["## Detailed isolated-codebase findings" if scope == "codebase" else "## Supplementary findings requiring scope review", ""]
        if scope == "requires_scope_review":
            lines += ["These rows depend on operational or unclassified supplementary evidence. Do not credit them as isolated-codebase findings or independently verified deployment/business findings.", ""]
        rows = [r for r in doc["findings"] if r["scope"] == scope]
        for fid in sorted({r["finding"]["function_id"] for r in rows}):
            lines += [f"### {plain(entities[fid]['name'])}", "",
                      "| Signal | Evidence disposition | Control state | Finding | Proof | Finding ID |",
                      "|---|---|---|---|---|---|"]
            for row in rows:
                f = row["finding"]
                p = row["projection"]
                proof = " · ".join(f"[{labels[x['evidence_id']]}](#{labels[x['evidence_id']].lower()}) ({plain(x['role'])})" for x in f["proof"])
                finding = f["finding"]
                if f["test"]["result"] != "not_observed":
                    finding += " (Test evidence: " + f["test"]["result"] + ")"
                if f["conflicting"]:
                    finding += " (Conflicting evidence.)"
                lines.append("| " + " | ".join([plain(signals[f["signal_id"]]), plain(LABELS[p["evidence_disposition"]]),
                                                plain(CONTROL_LABELS[p["control_state"]]), plain(finding), proof, plain(row["id"])]) + " |")
            lines.append("")
        if not rows:
            lines += ["No findings in this section.", ""]
    lines += ["## Source observations indicating potential exposures", ""]
    for item in doc["exposures"]:
        lines.append(f"- **{plain(item['function_id'])}:** {plain(item['observation'])} — {plain(item['limitation'])}")
    lines += [""] + context_lines(doc) + questions_lines(doc) + ["## Evidence register", ""]
    repo_urls = {r["id"]: r.get("url") or "" for r in doc["sources"] if (r.get("working_tree") or {}).get("dirty") is False}
    for eid, e in sorted(evidence.items()):
        rec = e["record"]
        lines += [f"### {labels[eid]}", "", plain(rec["claim"]), "",
                  f"- ID: {plain(eid)} · Scope: {plain(e['scope'])} · Revision: {rec['revision']}",
                  f"- Classification: {plain(', '.join(rec['classification']))}"]
        for loc in rec["sources"]:
            lines.append(f"- {source_location(loc, repo_urls)} · SHA-256: `{loc['content_hash']}`")
        for limitation in rec.get("limitations", []):
            lines.append("- Limitation: " + plain(limitation))
        lines.append("")
    return "\n".join(lines) + "\n"


def execution_report(execution):
    return "# Assessment execution\n\n" + "\n".join(f"- {plain(k)}: {plain(v)}" for k, v in execution.items()) + "\n"
